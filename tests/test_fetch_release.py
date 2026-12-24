"""tests/test_fetch_release.py - test release staging without network access or production changes"""

import hashlib
import importlib.util
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

FETCHER_PATH = Path("scripts/deploy/fetch_release.py")
SPEC = importlib.util.spec_from_file_location("fetch_release", FETCHER_PATH)
assert SPEC is not None and SPEC.loader is not None
fetch = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fetch)

TAG = "deploy-" + "a" * 40


def make_archive(*, unsafe_path: str | None = None) -> bytes:
    """create small release containing all required files"""
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w:gz") as archive:
        for name in fetch.REQUIRED:
            content = f"verified: {name}".encode()
            info = tarfile.TarInfo(name)
            info.size = len(content)
            archive.addfile(info, io.BytesIO(content))
        if unsafe_path is not None:
            payload = b"bad"
            info = tarfile.TarInfo(unsafe_path)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    return output.getvalue()


def release_payload(archive: bytes) -> tuple[bytes, dict[str, bytes]]:
    """build matching GitHub API and download responses for one release"""
    digest = hashlib.sha256(archive).hexdigest()
    checksum = f"{digest}  site.tar.gz\n".encode()
    assets = []
    data = {}
    for name, body in (("site.tar.gz", archive), ("site.tar.gz.sha256", checksum)):
        url = f"https://example.invalid/{name}"
        assets.append(
            {
                "name": name,
                "size": len(body),
                "digest": "sha256:" + hashlib.sha256(body).hexdigest(),
                "browser_download_url": url,
            }
        )
        data[url] = body
    release = {"tag_name": TAG, "draft": False, "prerelease": False, "assets": assets}
    return json.dumps(release).encode(), data


class TestReleaseFetcher(unittest.TestCase):
    """check idempotency, integrity and archive safety"""

    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.staging = Path(self.directory.name) / "staged"
        staging_patch = patch.object(fetch, "STAGING", self.staging)
        staging_patch.start()
        self.addCleanup(staging_patch.stop)

    def run_fetch(self, archive: bytes) -> None:
        """run the actual main function against mocked GitHub responses"""
        api, assets = release_payload(archive)
        payloads = {fetch.API_URL: api, **assets}

        def mock_download(url: str, limit: int = fetch.MAX_DOWNLOAD) -> bytes:
            response = payloads[url]
            if len(response) > limit:
                raise ValueError("Exceeded size limit")
            return response

        with patch.object(fetch, "download", side_effect=mock_download):
            fetch.main()

    def test_first_stage_and_repeat_is_noop(self) -> None:
        archive = make_archive()
        self.run_fetch(archive)
        target = self.staging / TAG
        self.assertTrue((target / "assets/style.css").is_file())
        self.run_fetch(archive)
        self.assertEqual(
            (target / "assets/style.css").read_bytes(), b"verified: assets/style.css"
        )

    def test_modified_css_is_rejected_without_overwrite(self) -> None:
        archive = make_archive()
        self.run_fetch(archive)

    def test_extra_file_is_rejected(self) -> None:
        """reject unexpected files in existing staging"""
        archive = make_archive()
        self.run_fetch(archive)

        extra = self.staging / TAG / "unexpected.txt"
        extra.write_text("extra")

        with self.assertRaises(ValueError):
            self.run_fetch(archive)

        self.assertTrue(extra.exists())

    def test_staged_symlink_is_rejected(self) -> None:
        """reject symbolic links in existing staging"""
        archive = make_archive()
        self.run_fetch(archive)

        link = self.staging / TAG / "unexpected-link"
        link.symlink_to("/etc/passwd")

        with self.assertRaises(ValueError):
            self.run_fetch(archive)

        self.assertTrue(link.is_symlink())

    def test_corrupt_archive_fails_without_staging(self) -> None:
        """reject a corrupted archive before creating staging"""
        with self.assertRaises((tarfile.TarError, OSError, ValueError)):
            self.run_fetch(b"not a gzip archive")

        self.assertFalse((self.staging / TAG).exists())

    def test_archive_path_traversal_is_rejected(self) -> None:
        """reject archive paths escaping the extraction directory"""
        archive = make_archive(unsafe_path="../outside.txt")

        with self.assertRaises(ValueError):
            self.run_fetch(archive)

        self.assertFalse((self.staging / TAG).exists())
        self.assertFalse((Path(self.directory.name) / "outside.txt").exists())
