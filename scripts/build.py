#!/usr/bin/env python3
"""scripts/build.py - build static Signal & Form website"""

import json
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
STYLES = ROOT / "styles"
STYLE_FILES = (
    "base.css",
    "home.css",
    "collections.css",
    "exhibits.css",
    "motion.css",
)
DATA = ROOT / "app" / "exhibits.json"
COLLECTIONS_DATA = ROOT / "app" / "collections.json"

MAX_BUILD_SIZE = 20 * 1024 * 1024


def render_page(
    env: Environment, template: str, destination: str, **context: object
) -> None:
    """render jinja2 template + write html result into file"""
    output = BUILD / destination
    output.parent.mkdir(parents=True, exist_ok=True)

    html = env.get_template(template).render(**context)
    output.write_text(html, encoding="utf-8")

    print(f"[OK] {destination}")


def build_styles() -> None:
    """combine CSS module into prod stylesheet"""
    css = []

    for filename in STYLE_FILES:
        path = STYLES / filename
        content = path.read_text(encoding="utf-8").strip()

        if content:
            css.append(content)

    output = BUILD / "assets" / "style.css"
    output.write_text("\n\n".join(css) + "\n", encoding="utf-8")

    print("[OK] assets/style.css")


def main() -> None:
    """build static exhibit + validate total size"""
    exhibits = json.loads(DATA.read_text(encoding="utf-8"))
    collections = json.loads(COLLECTIONS_DATA.read_text(encoding="utf-8"))
    exhibits_by_id = {exhibit["id"]: exhibit for exhibit in exhibits}
    collection_cards = []

    for collection in collections:
        first_exhibit_id = collection["exhibits"][0]

        collection_cards.append(
            {
                **collection,
                "cover": exhibits_by_id[first_exhibit_id],
            }
        )

    if not exhibits:
        raise ValueError("The collection is empty.")

    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=select_autoescape(["html", "xml"]),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )

    if BUILD.exists():
        shutil.rmtree(BUILD)

    BUILD.mkdir()

    shutil.copytree(
        STATIC,
        BUILD / "assets",
        ignore=shutil.ignore_patterns(
            ".DS_Store",
            "._*",
            "__pycache__",
            "*.pyc",
        ),
    )

    build_styles()

    exhibit = exhibits[0]

    render_page(
        env,
        "index.html",
        "index.html",
        title="Digital Heritage & Visual Culture",
        description="An independent archive of technology history.",
        exhibit=exhibit,
        active_page="index",
    )

    render_page(
        env,
        "collections.html",
        "collections/index.html",
        title="Collections",
        description="Photographs and stories from computing history.",
        collections=collection_cards,
        active_page="collections",
    )

    for collection in collections:
        collection_exhibits = [
            exhibits_by_id[exhibit_id] for exhibit_id in collection["exhibits"]
        ]

        render_page(
            env,
            "exhibit.html",
            f"collections/{collection['slug']}/index.html",
            title=collection["title"],
            description=collection["summary"],
            collection=collection,
            exhibits=collection_exhibits,
            active_page="collections",
        )

    (BUILD / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n",
        encoding="utf-8",
    )

    files = [p for p in BUILD.rglob("*") if p.is_file()]
    total_size = sum(p.stat().st_size for p in files)

    if total_size > MAX_BUILD_SIZE:
        raise RuntimeError("Build exceeds the 20 MiB size limit.")

    print()
    print("Signal & Form — build complete")
    print(f"Files: {len(files)}")
    print(f"Total size: {total_size / 1024:.2f} KiB")


if __name__ == "__main__":
    main()
