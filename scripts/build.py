#!/usr/bin/env python3

import json
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from jinja2 import StrictUndefined, select_autoescape


ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
DATA = ROOT / "app" / "exhibits.json"

MAX_BUILD_SIZE = 20 * 1024 * 1024


def render_page(env, template, destination, **context):
    output = BUILD / destination
    output.parent.mkdir(parents=True, exist_ok=True)

    html = env.get_template(template).render(**context)
    output.write_text(html, encoding="utf-8")

    print(f"[OK] {destination}")


def main():
    exhibits = json.loads(DATA.read_text(encoding="utf-8"))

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

    shutil.copytree(STATIC, BUILD / "assets")

    exhibit = exhibits[0]

    render_page(
        env,
        "index.html",
        "index.html",
        title="Digital Heritage & Visual Culture",
        description="An independent archive of technology history.",
        exhibit=exhibit,
    )

    render_page(
        env,
        "collections.html",
        "collections/index.html",
        title="Collections",
        description="Photographs and stories from computing history.",
        exhibit=exhibit,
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
