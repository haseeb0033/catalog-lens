import base64
import io

from flask import Flask, render_template, request
from PIL import Image
from samples import demo
from vision import decode, scan

app = Flask(__name__)
app.config.update(MAX_CONTENT_LENGTH=24*1024*1024, MAX_FORM_PARTS=20)


def thumbnail(image):
    buf = io.BytesIO()
    im = Image.fromarray(image)
    im.thumbnail((420,420))
    im.save(buf, "JPEG", quality=89)
    return base64.b64encode(buf.getvalue()).decode()


@app.after_request
def private(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = "default-src 'none'; img-src data:; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'"
    return response


@app.route("/", methods=["GET", "POST"])
def index():
    files = request.files.getlist("photos") if request.method == "POST" else None
    if files is not None and not 2 <= len(files) <= 16:
        return "Select 2–16 photos.", 400
    batch = [(f.filename, f.read()) for f in files] if files else demo()
    try:
        images = [decode(data) for _, data in batch]
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        return "Use valid still JPG, PNG or WebP files, at least 80 px per side and up to 12 MP.", 400
    pairs = scan(images)
    order = ["Same preview", "Likely copy", "Variant check", "Low detail"]
    cards = sorted([p for p in pairs if p["kind"] in order], key=lambda p: order.index(p["kind"]))
    return render_template("index.html", demo=files is None, cards=cards, total=len(pairs),
                           copies=sum(p["kind"] in order[:2] for p in cards),
                           photos=[(name,thumbnail(im)) for (name,_),im in zip(batch,images)])


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=False)
