import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scanner import _image_stats, prepare_image


class ScannerImageTests(unittest.TestCase):
    def test_prepare_image_converts_to_rgb_and_keeps_dimensions(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.png"
            Image.new("RGB", (320, 180), (80, 120, 160)).save(path)
            image = prepare_image(path)
            self.assertEqual(image.size, (320, 180))
            self.assertEqual(image.mode, "RGB")

    def test_image_stats_return_bounded_values(self):
        image = Image.new("RGB", (100, 100), (100, 150, 200))
        brightness, saturation = _image_stats(image)
        self.assertGreaterEqual(brightness, 0)
        self.assertLessEqual(brightness, 255)
        self.assertGreaterEqual(saturation, 0)
        self.assertLessEqual(saturation, 255)


if __name__ == "__main__":
    unittest.main()
