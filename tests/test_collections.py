"""tests/test_collections.py - tests for collection metadata and relationship"""

import json
import re
import unittest
from pathlib import Path
from typing import ClassVar, TypedDict

ROOT = Path(__file__).resolve().parents[1]
COLLECTIONS = ROOT / "app" / "collections.json"
EXHIBITS = ROOT / "app" / "exhibits.json"

SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class Collection(TypedDict):
    """describe collection data used by tests"""

    id: str
    slug: str
    title: str
    summary: str
    exhibits: list[str]


class ExhibitReference(TypedDict):
    """describe exhibit identifier"""

    id: str


class TestCollections(unittest.TestCase):
    """verify collection metadata and exhibit reference"""

    collections: ClassVar[list[Collection]]
    exhibits: ClassVar[list[ExhibitReference]]

    @classmethod
    def setUpClass(cls) -> None:
        cls.collections = json.loads(COLLECTIONS.read_text(encoding="utf-8"))
        cls.exhibits = json.loads(EXHIBITS.read_text(encoding="utf-8"))

    def test_collections_are_not_empty(self) -> None:
        self.assertIsInstance(self.collections, list)
        self.assertTrue(self.collections)

    def test_required_metadata(self) -> None:
        required = ("id", "slug", "title", "summary", "exhibits")

        for collection in self.collections:
            with self.subTest(collection=collection.get("id")):
                for field in required:
                    self.assertIn(field, collection)
                    self.assertTrue(dict(collection).get(field))

    def test_unique_ids_and_slugs(self) -> None:
        ids = [collection["id"] for collection in self.collections]
        slugs = [collection["slug"] for collection in self.collections]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_valid_slugs(self) -> None:
        for collection in self.collections:
            with self.subTest(collection=collection["id"]):
                self.assertIsNotNone(SLUG_PATTERN.fullmatch(collection["slug"]))

    def test_exhibits_exist(self) -> None:
        available_ids = {exhibit["id"] for exhibit in self.exhibits}

        for collection in self.collections:
            with self.subTest(collection=collection["id"]):
                for exhibit_id in collection["exhibits"]:
                    self.assertIn(
                        exhibit_id, available_ids, f"unknown exhibit: {exhibit_id}"
                    )

    def test_no_duplicate_exhibits(self) -> None:
        for collection in self.collections:
            with self.subTest(collection=collection["id"]):
                exhibit_ids = collection["exhibits"]

                self.assertEqual(len(exhibit_ids), len(set(exhibit_ids)))


if __name__ == "__main__":
    unittest.main()
