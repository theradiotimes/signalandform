"""tests/test_install_release.py - test the deployment switcher in temporary sandbox only"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/deploy/install_release.py"
SPEC = importlib.util.spec_from_file_location("install_release", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)


class TestInstaller(unittest.TestCase):
    """validate basic atomic-deployment behavior and unsafe input handling"""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(
            prefix="signalandform-test-", dir="/tmp"
        )
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "sandbox"
        self.root.mkdir()
        self.source = self.base / "source"
        for name in installer.REQUIRED:
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"content: {name}")

    def test_install_and_repeat(self) -> None:
        self.assertEqual(
            installer.install(self.source, "abcdef1", self.root), "DEPLOY OK"
        )
        self.assertEqual(
            installer.install(self.source, "abcdef1", self.root), "ALREADY LIVE"
        )
        self.assertEqual((self.root / "live").resolve().name, "abcdef1")

    def test_rollback_after_switch(self) -> None:
        installer.install(self.source, "abcdef1", self.root)
        with self.assertRaises(RuntimeError):
            installer.install(self.source, "abcdef2", self.root, fail_after_switch=True)
        self.assertEqual((self.root / "live").resolve().name, "abcdef1")

    def test_reject_modified_existing_release(self) -> None:
        installer.install(self.source, "abcdef1", self.root)
        (self.root / "releases/abcdef1/index.html").write_text("tampered")
        with self.assertRaises(ValueError):
            installer.install(self.source, "abcdef1", self.root)

    def test_reject_symlink_in_source(self) -> None:
        (self.source / "trap").symlink_to("/etc/passwd")
        with self.assertRaises(ValueError):
            installer.install(self.source, "abcdef1", self.root)

    def test_reject_out_of_sandbox(self) -> None:
        with self.assertRaises(ValueError):
            installer.install(self.source, "abcdef1", Path("/var/www"))

    def test_reject_unexpected_live(self) -> None:
        (self.root / "live").write_text("not a link")
        with self.assertRaises(ValueError):
            installer.install(self.source, "abcdef1", self.root)


if __name__ == "__main__":
    unittest.main()
