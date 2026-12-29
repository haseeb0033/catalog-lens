import io
import unittest
import numpy as np
from app import app
from samples import demo
from vision import compare, decode, features


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.batch = demo()
        cls.a, cls.crop, cls.variant, cls.b, cls.resize = [
            features(decode(data)) for _, data in cls.batch]

    def test_crop(self):
        self.assertEqual(compare(self.a, self.crop)["kind"], "Likely copy")

    def test_reversed_crop(self):
        self.assertEqual(compare(self.crop, self.a)["kind"], "Likely copy")

    def test_resize(self):
        self.assertEqual(compare(self.b, self.resize)["kind"], "Likely copy")

    def test_changed_color(self):
        self.assertEqual(compare(self.a, self.variant)["kind"], "Variant check")

    def test_identical_preview(self):
        self.assertEqual(compare(self.a, self.a)["kind"], "Same preview")

    def test_label_only(self):
        from samples import pack, encode
        edited = features(decode(encode(pack(12, label_only=True))))
        self.assertEqual(compare(self.a, edited)["kind"], "Variant check")

    def test_blank(self):
        white = features(np.full((200, 200, 3), 255, np.uint8))
        self.assertEqual(compare(white, self.a)["kind"], "Low detail")

    def test_malformed(self):
        data = {"photos": [(io.BytesIO(b"broken"),"bad.jpg") for _ in range(2)]}
        self.assertEqual(app.test_client().post("/", data=data).status_code, 400)

    def test_count(self):
        self.assertEqual(app.test_client().post("/").status_code, 400)

    def test_upload(self):
        data = {"photos": [(io.BytesIO(b), "<x>.jpg") for _, b in self.batch[:2]]}
        response = app.test_client().post("/", data=data)
        self.assertIn(b"Likely copy", response.data)
        self.assertNotIn(b"<x>", response.data)
        self.assertEqual(response.headers["Cache-Control"], "no-store")
