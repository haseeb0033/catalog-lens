"""Procedural packaging illustrations. No third-party photos."""
import io
import random
from PIL import Image, ImageDraw


def pack(seed, variant=False, label_only=False):
    rng = random.Random(seed)
    im = Image.new("RGB",(480,540),"#f4efe5")
    d = ImageDraw.Draw(im)
    dark, light = [("#174737","#cfeb95"),("#532844","#ffb49b"),("#233a66","#98d8fa")][seed%3]
    if variant:
        light = "#ffcc54"
    d.ellipse((52,440,435,505),fill="#dad6cc")
    d.rounded_rectangle((83,43,397,480),24,fill=dark)
    d.rounded_rectangle((94,95,386,425),14,fill=light)
    d.text((114,57),"BATCH    /    %04d"%seed,fill="white",font_size=19)
    d.text((118,115),["Juniper","Orchard","Meadow"][seed%3],fill=dark,font_size=56)
    for i in range(48):
        x,y,r = rng.randrange(128,350),rng.randrange(200,333),rng.randrange(4,19)
        d.ellipse((x-r,y-r,x+r,y+r),fill=rng.choice([dark,"white","#e77942"]),outline=dark,width=2)
    d.text((120,365),"TEA   /   "+("500" if variant or label_only else "250")+" g",fill=dark,font_size=30)
    d.text((117,439),"SAMPLE     •     PK",fill="white",font_size=22)
    return im


def encode(image,quality=85):
    out = io.BytesIO()
    image.save(out,"JPEG",quality=quality)
    return out.getvalue()


def demo():
    a = pack(12)
    return [("juniper.jpg",encode(a)),("supplier-42.jpg",encode(a.crop((36,28,450,515)),68)),
            ("juniper-500.jpg",encode(pack(12,True))),("orchard.jpg",encode(pack(13))),
            ("export-109.jpg",encode(pack(13).resize((320,360)),58))]
