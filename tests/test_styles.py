
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import build


class TestStyles(unittest.TestCase):
    def test_styles_are_combined_in_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            styles = root / "styles"
            output = root / "build"
            styles.mkdir()
            (output / "assets").mkdir(parents=True)

            expected_parts = []

            for filename in build.STYLE_FILES:
                content = f"/* {filename} */"
                (styles / filename).write_text(
                    content, encoding="utf-8"
                )
                expected_parts.append(content)

            with (
                patch.object(build, "STYLES", styles),
                patch.object(build, "BUILD", output),
            ):
                build.build_styles()

            result = (
                output / "assets" / "style.css"
            ).read_text(encoding="utf-8")

            expected = "\n\n".join(expected_parts) + "\n"
            self.assertEqual(result, expected)

    def test_empty_styles_are_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            styles = root / "styles"
            output = root / "build"
            styles.mkdir()
            (output / "assets").mkdir(parents=True)

            for filename in build.STYLE_FILES:
                (styles / filename).write_text(
                    "", encoding="utf-8"
                )

            (styles / "base.css").write_text(
                "body { margin: 0; }",
                encoding="utf-8",
            )

            with (
                patch.object(build, "STYLES", styles),
                patch.object(build, "BUILD", output),
            ):
                build.build_styles()

            result = (
                output / "assets" / "style.css"
            ).read_text(encoding="utf-8")

            self.assertEqual(result, "body { margin: 0; }\n")


if __name__ == "__main__":
    unittest.main()
