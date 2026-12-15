import json
import unittest
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
EXHIBITS = ROOT / "app" / "exhibits.json"
STATIC = ROOT / "static"


class TextExhibits(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.exhibits = json.loads(EXHIBITS.read_text(encoding="utf-8"))

    def test_collections_is_not_empty(self):
        self.assertIsInstance(self.exhibits, list)
        self.assertTrue(self.exhibits)

    def test_unique_ids_and_slugs(self):
        ids = [item["id"] for item in self.exhibits]
        slugs = [item["slug"] for item in self.exhibits]

        self.assertEqual(len(ids), len(set(slugs)))
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_required_metadata(self):
        required = (
            "id", "slug", "title", "period",
            "summary", "story", "image", "alt",
            "credit", "source", "license",
            "license_url", "references",
        )

        for exhibit in self.exhibits:
            with self.subTest(exhibit=exhibit.get("id")):
                for field in required:
                    self.assertIn(field, exhibit)
                    self.assertTrue(exhibit[field])

    def test_images_exist(self):
        for exhibit in self.exhibits:
            with self.subTest(exhibit=exhibit.get("id")):
                image_url = exhibit["image"]

                self.assertTrue(image_url.startswith("/assets/images/"))
                image_path = STATIC / image_url.removeprefix("/assets/")
                self.assertTrue(image_path.is_file(), f"missing image: {image_path}")

    def test_source_links(self):
        for exhibit in self.exhibits:
            with self.subTest(exhibit=exhibit.get("id")):
                for field in ("source", "license_url"):
                    parsed = urlparse(exhibit[field])
                    self.assertEqual(parsed.scheme, "https")
                    self.assertTrue(parsed.netloc)

    def test_historical_story(self):
        for exhibit in self.exhibits:
            with self.subTest(exhibit=exhibit.get("id")):
                self.assertIsInstance(exhibit["story"], list)
                self.assertTrue(all(isinstance(text, str) and text.strip() for text in exhibit["story"]))


if __name__ == "__main__":
    unittest.main()