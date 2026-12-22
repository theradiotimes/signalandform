"""tests/test_production_install.py - exercise the fixed-path production switch in temporary sandbox only"""

import importlib.util
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

MODULE_PATH = (
    Path(__file__).resolve().parents[1] / "scripts/deploy/production_install.py"
)
SPEC = importlib.util.spec_from_file_location("production_install", MODULE_PATH)
assert SPEC and SPEC.loader
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)
TAG = "deploy-" + "a" * 40


class TestProductionInstall(unittest.TestCase):
    """keep every test operation inside disposable temporary directory"""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.web = base / "www"
        self.web.mkdir()
        self.releases = self.web / "releases"
        self.releases.mkdir()
        self.live = self.web / "live"
        old = self.releases / "525cf6b"
        old.mkdir()
        self.live.symlink_to(old)
        self.staging = base / "staging"
        source = self.staging / TAG
        source.mkdir(parents=True)
        for name in installer.REQUIRED:
            file = source / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("fixture:" + name)
        for name, value in (
            ("LIVE", self.live),
            ("RELEASES", self.releases),
            ("STAGING", self.staging),
        ):
            p = patch.object(installer, name, value)
            p.start()
            self.addCleanup(p.stop)
        # production owner/path checks covered on real host in dry-run
        patch_check = patch.object(
            installer, "require_trusted_directory", return_value=None
        )
        patch_check.start()
        self.addCleanup(patch_check.stop)
        patch_euid = patch.object(installer.os, "geteuid", return_value=0)
        patch_euid.start()
        self.addCleanup(patch_euid.stop)

    def test_dry_run_does_not_create_release(self) -> None:
        self.assertIn("DRY RUN OK", installer.apply(TAG, dry_run=True))
        self.assertEqual(self.live.resolve().name, "525cf6b")
        self.assertFalse((self.releases / ("a" * 40)).exists())

    def test_install_and_repeat(self) -> None:
        """install a release with readable permissions and verify idempotency"""
        self.assertIn("DEPLOY OK", installer.apply(TAG, dry_run=False))

        target = self.releases / ("a" * 40)

        self.assertEqual(self.live.resolve(), target.resolve())
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o755)
        self.assertEqual(
            stat.S_IMODE((target / "index.html").stat().st_mode),
            0o644,
        )
        self.assertEqual(
            stat.S_IMODE((target / "assets").stat().st_mode),
            0o755,
        )
        self.assertEqual(
            stat.S_IMODE((target / "assets" / "style.css").stat().st_mode),
            0o644,
        )

        self.assertEqual(installer.apply(TAG, dry_run=False), "ALREADY LIVE")

    def test_modified_staged_content_is_rejected(self) -> None:
        (self.staging / TAG / "assets" / "style.css").unlink()
        with self.assertRaises(ValueError):
            installer.apply(TAG, dry_run=False)
        self.assertEqual(self.live.resolve().name, "525cf6b")

    def test_reject_unsafe_live_target(self) -> None:
        self.live.unlink()
        self.live.symlink_to("/etc/caddy")
        with self.assertRaises(ValueError):
            installer.apply(TAG, dry_run=False)

    def test_reject_symlink_in_staging(self) -> None:
        (self.staging / TAG / "extra-link").symlink_to("/etc/passwd")
        with self.assertRaises(ValueError):
            installer.apply(TAG, dry_run=False)

    def test_reject_different_existing_release(self) -> None:
        target = self.releases / ("a" * 40)
        target.mkdir()
        (target / "index.html").write_text("different")
        with self.assertRaises(ValueError):
            installer.apply(TAG, dry_run=False)
        self.assertEqual(self.live.resolve().name, "525cf6b")


if __name__ == "__main__":
    unittest.main()
