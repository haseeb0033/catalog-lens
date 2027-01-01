# Catalog Lens

**Review duplicate product photos before a catalog import.** A local computer vision workbench for small online stores and agencies managing supplier images. Compare cropped and compressed photos while keeping packaging changes visible for inspection.

![Actual Catalog Lens browser screen showing a batch of generated product images and ranked comparison cards](docs/dashboard.png)

[Reported WooCommerce import problem](https://github.com/woocommerce/woocommerce/issues/24527) · [Mobile view](docs/variant.png) · [Measured synthetic checks](results.json)

## Live browser demo

[Open Catalog Lens](https://haseeb0033.github.io/catalog-lens/?v=2ba206e). The original Python SIFT/RANSAC + pixel-change pipeline runs client-side using pinned Pyodide 0.28.3, with no cloud image upload. The five-photo synthetic batch was independently verified in a live browser (10 comparisons, 2 likely copies, 2 variant checks, 6 no matches). Browser OpenCV differs from desktop. Local image input is available but browser upload handling has not yet been independently exercised. First load downloads Python/OpenCV and may take time on slower phones.

## Try the demo

Use Python 3.12 and a browser. From the project directory run these commands on Linux or macOS. On Windows activate the environment with `.venv\Scripts\activate`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

1. Visit **http://127.0.0.1:5050**. Five synthetic images produce ten pair comparisons. Look for two copy candidates and two variant checks.
2. Compare the cropped Juniper photo with its original. Then inspect the similar 500 g pack. A different weight can mean a different SKU.
3. Choose 2–16 local JPEG, PNG or WebP images and click **Compare photos**. Review the originals before acting. Reset demo restores the sample batch.

The server binds to loopback. Processing runs locally, with no account, cloud API or inventory access. Uploaded files may be buffered temporarily by the web framework. No deletion, automatic merges or persistent gallery. Use only trusted files on your own computer. Keep the development server private.

## Inside the review queue

- Apply EXIF orientation, flatten transparency and scale each image to at most 640 pixels on its longest side. Identical decoded previews are flagged separately.
- Extract SIFT keypoints once per photo. Compare every pair with a nearest-neighbor ratio filter. Use RANSAC to align the images and require spatially distributed inliers, sufficient support and at least 52% overlap on the right image.
- Compare smoothed RGB values inside the overlap. More than 32 levels of change in any channel counts as a changed pixel. A copy candidate needs under 2.5% global change and under 8% peak change within a 32 × 32 window. This second check catches small edits that a global average can hide.
- Larger differences up to 42% go to variant review. Sparse features trigger a low-detail warning. Other pairs are unflagged. The numbers describe geometry and pixel differences, not probabilities.

<img src="docs/variant.png" width="330" alt="Actual mobile browser test of two synthetic packs with different weights routed to variant review">

## Reproduce the evaluation

```sh
python -m unittest -v
python evaluate.py
```

Ten tests cover crops in both directions, resizing, changed colors, label edits, low detail, same previews and HTTP input handling. The evaluation uses 20 generated anchors, each paired with seven transformations or related designs. A positive flag means a copy candidate. A variant warning is counted separately.

| Method | Copies flagged / 60 | Incorrect copy flags / 80 |
| --- | ---: | ---: |
| 64-bit DCT hash, Hamming distance ≤ 8 | 40 | 41 |
| Alignment and local change checks | 60 | 0 |

**Review cost matters.** The second method also referred 60 pairs for closer review, so 120 of 140 pairs still needed attention. The goal is to separate possible copies from uncertain variants. This experiment does not establish labor savings.

All images are synthetic. The first development run missed weight-only edits. After adding the local check, evaluation used new seeds 300–319 with the same layouts and transformations. This is a controlled regression suite, not a field accuracy estimate. Low texture, unseen crops, lighting changes, shared templates and tiny label differences can cause errors. Pair order can affect alignment. Time grows quadratically with batch size. No OCR or SKU identity inference is performed.

## Pilot and provenance

A practical pilot would compare review time and costly false merges against manual inspection on permissioned supplier batches, grouped by store. A possible paid extension is a read-only pre-import report integrated with a merchant's existing catalog software. No commercial deployment or sales are claimed.

Original code and procedural packaging fixtures developed with OpenAI Codex assistance. Screenshots show the working local app with generated samples. No merchant data or external image dataset is bundled. MIT license for project files. Dependencies retain their own licenses.
