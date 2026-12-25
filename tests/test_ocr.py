"""OCR of scans and photos (ocr-v1): page images, line rebuilding, confidence, and a real run when Tesseract is here."""

import io
from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

try:
    from PIL import Image, ImageDraw, ImageFont
    from legal_ai.ingestion import ocr
except ImportError:  # The ocr extra is optional.
    ocr = None

FONTS = (Path(r"C:\Windows\Fonts\arial.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
         Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"))
FONT = next((path for path in FONTS if path.is_file()), None)  # Pillow's own font has no Vietnamese letters.
LINES = ["Điều 1. Thử việc", "Người lao động được hưởng lương thử việc.", "Thời gian thử việc không quá 60 ngày."]


def page_image(lines=LINES):
    font = ImageFont.truetype(str(FONT), 40) if FONT else ImageFont.load_default(size=40)
    image = Image.new("RGB", (1400, 120 + 70 * len(lines)), "white")
    draw = ImageDraw.Draw(image)
    for i, line in enumerate(lines):
        draw.text((60, 60 + 70 * i), line, fill="black", font=font)
    return image


def encoded(image, kind):
    buffer = io.BytesIO()
    image.save(buffer, kind)
    return buffer.getvalue()


class FakeTesseract:
    """Two lines of words with confidences, the shape `image_to_data(..., Output.DICT)` returns."""

    class Output:
        DICT = "dict"

    def __init__(self):
        self.calls = 0

    def image_to_data(self, image, lang, output_type):
        self.calls += 1
        return {"text": ["Điều", "1.", "", "Thử", "việc"], "conf": ["96", "91", "-1", "60", "70"],
                "block_num": [1, 1, 1, 1, 1], "par_num": [1, 1, 1, 1, 1], "line_num": [1, 1, 1, 2, 2]}


@unittest.skipIf(ocr is None, "pytesseract and Pillow (ocr extra) needed")
class OcrTests(unittest.TestCase):
    def test_a_scanned_pdf_gives_one_image_per_page_and_photos_are_read_directly(self):
        pdf = io.BytesIO()
        page_image().save(pdf, "PDF", save_all=True, append_images=[page_image(LINES[:1])])
        self.assertEqual(len(ocr._images("scan.pdf", pdf.getvalue())), 2)
        self.assertEqual(len(ocr._images("anh.PNG", encoded(page_image(), "PNG"))), 1)
        for name, data in (("scan.docx", b"x"), ("anh.png", b"not an image")):
            with self.assertRaises(ValueError):
                ocr._images(name, data)

    def test_lines_are_rebuilt_in_reading_order_with_a_page_confidence(self):
        fake = FakeTesseract()
        with mock.patch.object(ocr, "engine", return_value="Tesseract 5 (vie)"), mock.patch.object(ocr, "_tesseract", return_value=fake):
            result = ocr.ocr("anh.png", encoded(page_image(), "PNG"))
        self.assertEqual((result["text"], fake.calls), ("Điều 1.\nThử việc\n", 1))
        page = result["pages"][0]
        self.assertEqual({k: page[k] for k in ("page", "text", "confidence", "low")}, {"page": 1, "text": "Điều 1.\nThử việc\n", "confidence": 79.2, "low": True})
        self.assertTrue(page["preview"].startswith("data:image/jpeg;base64,"))

    def test_without_an_engine_nothing_is_read(self):
        with mock.patch.object(ocr, "engine", return_value=None), self.assertRaises(RuntimeError):
            ocr.ocr("anh.png", encoded(page_image(), "PNG"))

    @unittest.skipUnless(FONT and ocr is not None and ocr.engine(), "local Tesseract with vie data and a Vietnamese font needed")
    def test_real_tesseract_reads_a_clean_vietnamese_page(self):
        result = ocr.ocr("trang.png", encoded(page_image(), "PNG"))
        self.assertIn("Điều 1", result["text"])
        self.assertIn("thử việc", result["text"].lower())
        self.assertGreater(result["pages"][0]["confidence"], 70)


if __name__ == "__main__":
    unittest.main()
