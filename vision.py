"""Read-only candidate detection. Input images are never modified."""
import io
import itertools

import cv2 as cv
import numpy as np
from PIL import Image, ImageOps

cv.setNumThreads(1)


def decode(data):
    with Image.open(io.BytesIO(data), formats=["JPEG", "PNG", "WEBP"]) as image:
        w, h = image.size
        if w*h > 12_000_000 or min(w,h) < 80 or getattr(image, "is_animated", False):
            raise ValueError("Use still photos at least 80 px per side and up to 12 MP")
        image = ImageOps.exif_transpose(image).convert("RGBA")
        image.thumbnail((640, 640))
        paper = Image.new("RGB", image.size, "white")
        paper.paste(image, mask=image.getchannel("A"))
        return np.array(paper)


def features(rgb):
    gray = cv.cvtColor(rgb, cv.COLOR_RGB2GRAY)
    low = cv.dct(cv.resize(gray, (32, 32), interpolation=cv.INTER_AREA).astype("float32"))[:8,:8]
    key, desc = cv.SIFT_create(nfeatures=450).detectAndCompute(gray, None)
    return rgb, low > np.median(low), np.float32([k.pt for k in key]), desc


def compare(a, b):
    x, hx, px, dx = a
    y, hy, py, dy = b
    result = dict(distance=int(np.count_nonzero(hx != hy)), inliers=0, overlap=0, change=None)
    if np.array_equal(x, y):
        return dict(result, kind="Same preview", overlap=100, change=0)
    if min(len(px), len(py)) < 8:
        return dict(result, kind="Low detail")
    matches = cv.BFMatcher().knnMatch(dx, dy, k=2)
    good = [m for m,n in matches if m.distance < .73*n.distance]
    reject = dict(result, kind="No match")
    if len(good) < 8:
        return reject
    src = np.float32([px[m.queryIdx] for m in good])
    dst = np.float32([py[m.trainIdx] for m in good])
    transform, mask = cv.estimateAffinePartial2D(src, dst, ransacReprojThreshold=3)
    if transform is None or mask.sum() < max(8, .45*len(good)):
        return reject
    h,w = y.shape[:2]
    area = cv.contourArea(cv.convexHull(dst[mask.ravel().astype(bool)]))
    if area < .035*w*h:
        return reject
    warped = cv.warpAffine(x, transform, (w,h))
    valid = cv.warpAffine(np.ones(x.shape[:2], np.uint8), transform, (w,h)) > 0
    if valid.mean() < .52:
        return reject
    error = cv.absdiff(cv.GaussianBlur(warped,(5,5),0), cv.GaussianBlur(y,(5,5),0))
    differences = (error.max(axis=2) > 32) & valid
    changed = differences.sum() / valid.sum()
    # Local changes can be lost when averaged over the entire package.
    interior = cv.erode(valid.astype("uint8"), np.ones((9,9), np.uint8))
    peak = cv.blur((differences * interior).astype("float32"), (32,32)).max()
    if changed > .42:
        return reject
    return dict(result, kind="Likely copy" if changed < .025 and peak < .08 else "Variant check",
                inliers=int(mask.sum()), overlap=round(100*valid.mean(),1),
                peak=round(float(100*peak),1), change=round(100*changed,2))


def scan(images):
    ready = [features(image) for image in images]
    return [dict(i=i,j=j, **compare(ready[i],ready[j]))
            for i,j in itertools.combinations(range(len(ready)),2)]
