import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import build


ROOT = Path(__file__).resolve().parents[1]


class TestBuild(unittest.TestCase):

    def test_collection_pages_contain_all_exhibits(self):
        collections = json.loads(
            (ROOT / "app" / "collections.json").read_text(
                encoding="utf-8"
            )
        )
        exhibits = json.loads(
            (ROOT / "app" / "exhibits.json").read_text(
                encoding="utf-8"
            )
        )

        exhibits_by_id = {
            exhibit["id"]: exhibit for exhibit in exhibits
        }

        with tempfile.TemporaryDirectory() as directory:
            with patch.object(build, "BUILD", Path(directory)):
                build.main()

                for collection in collections:
                    with self.subTest(collection=collection["slug"]):
                        page = (
                            Path(directory)
                            / "collections"
                            / collection["slug"]
                            / "index.html"
                        )

                        self.assertTrue(page.is_file())
                        html = page.read_text(encoding="utf-8")

                        for exhibit_id in collection["exhibits"]:
                            exhibit = exhibits_by_id[exhibit_id]

                            self.assertIn(exhibit["title"], html)
                            self.assertIn(exhibit["image"], html)
                            self.assertIn(exhibit["source"], html)

    def test_main_pages_are_generated(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(build, "BUILD", Path(directory)):
                build.main()

                self.assertTrue(
                    (Path(directory) / "index.html").is_file()
                )
                self.assertTrue(
                    (Path(directory) / "collections/index.html").is_file()
                )

    def test_build_excludes_system_files(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(build, "BUILD", Path(directory)):
                build.main()

                unwanted = [
                    path
                    for path in Path(directory).rglob("*")
                    if path.is_file()
                    and (
                        path.name == ".DS_Store"
                        or path.name.startswith("._")
                        or path.suffix == ".pyc"
                    )
                ]

                self.assertEqual(unwanted, [])


if __name__ == "__main__":
    unittest.main()
