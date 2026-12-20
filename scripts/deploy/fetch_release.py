#!/usr/bin/env python3
"""download and validate a Signal & Form release w/ touching production"""

import hashlib
import json
import os
import re
import shutil
import tarfile
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any, cast
from urllib.request import Request, urlopen

REPOSITORY = "theradiotimes/signalandform"
API_URL = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
LAB = Path.home() / "signalandform-deploy-lab"
STAGING = LAB / "staged"
MAX_DOWNLOAD = 10 * 1024 * 1024
MAX_FILES = 200
MAX_UNPACKED = 30 * 1024 * 1024
REQUIRED = (
    "index.html",
    "collections/index.html",
    "collections/early-computing/index.html",
    "assets/style.css",
    "assets/reveal.js",
    "assets/kinetic.js",
    "assets/viewer.js",
    "assets/favicon.svg",
    "robots.txt",
)
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "signalandform-release-fetcher",
}


def download(url: str, limit: int = MAX_DOWNLOAD) -> bytes:
    """download data with strict size limit"""
    request = Request(url, headers=HEADERS)
    with urlopen(request, timeout=30) as response:
        data = cast(bytes, response.read(limit + 1))
    if len(data) > limit:
        raise ValueError(f"Download exceeded {limit} bytes")
    return data


def asset_by_name(
    release: dict[str, Any],
    name: str,
) -> dict[str, Any]:
    """find one asset with the requested name"""
    found = [a for a in release.get("assets", []) if a.get("name") == name]

    if len(found) != 1:
        raise ValueError(f"Expected exactly one release asset: {name}")

    return cast(dict[str, Any], found[0])


def verify_asset(asset: dict[str, Any], data: bytes) -> str:
    """verify the downloaded asset size and SHA-256 digest"""
    expected = asset.get("digest", "")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", expected):
        raise ValueError(f"Missing SHA-256 digest for {asset['name']}")
    if asset.get("size") != len(data):
        raise ValueError(f"Wrong downloaded size for {asset['name']}")
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected.split(":", 1)[1]:
        raise ValueError(f"SHA-256 mismatch for {asset['name']}")
    return actual


def safe_extract(archive: Path, destination: Path) -> None:
    """extract validate regular files and dirs"""
    seen: set[str] = set()
    total = 0
    files = 0
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar:
            if member.name in (".", "./"):
                continue
            name = member.name.removeprefix("./")
            parts = PurePosixPath(name).parts
            if (
                not name
                or name.startswith("/")
                or "\\" in name
                or any(part in ("..", ".") for part in parts)
                or not parts
            ):
                raise ValueError(f"Unsafe archive path: {member.name}")
            normalized = "/".join(parts)
            if normalized in seen:
                raise ValueError(f"Duplicate archive member: {normalized}")
            seen.add(normalized)
            output = destination.joinpath(*parts)
            if member.isdir():
                output.mkdir(parents=True, exist_ok=True)
                output.chmod(0o755)
            elif member.isfile():
                files += 1
                total += member.size
                if files > MAX_FILES or total > MAX_UNPACKED:
                    raise ValueError("Archive extraction limits exceeded")
                if output.exists():
                    raise ValueError(f"Archive path collision: {normalized}")
                output.parent.mkdir(parents=True, exist_ok=True)
                source = tar.extractfile(member)
                if source is None:
                    raise ValueError(f"Cannot read archive member: {normalized}")
                with source, output.open("xb") as target:
                    shutil.copyfileobj(source, target)
                output.chmod(0o644)
            else:
                raise ValueError(f"Unsupported archive member type: {member.name}")

    for required in REQUIRED:
        path = destination / required
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"Required build file missing or empty: {required}")


def verify_staged(existing: Path, expected: Path) -> None:
    """compare staged files against verified release contents"""
    if existing.is_symlink() or not existing.is_dir():
        raise ValueError("Staging target is not a regular directory")

    def snapshot(root: Path) -> dict[str, tuple[str, str]]:
        """Record file types and hashes without following symlinks."""
        result: dict[str, tuple[str, str]] = {}

        for path in root.rglob("*"):
            name = path.relative_to(root).as_posix()

            if path.is_symlink():
                raise ValueError(f"Unexpected symlink: {name}")

            if path.is_dir():
                result[name] = ("directory", "")
            elif path.is_file():
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                result[name] = ("file", digest)
            else:
                raise ValueError(f"Unexpected file type: {name}")

        return result

    if snapshot(existing) != snapshot(expected):
        raise ValueError("Existing staging differs from verified release")


def main() -> None:
    """download, verify and stage latest release"""
    release = json.loads(download(API_URL, 1024 * 1024))
    tag = release.get("tag_name", "")
    if not re.fullmatch(r"deploy-[0-9a-f]{40}", tag):
        raise ValueError(f"Unexpected release tag: {tag}")
    if release.get("draft") or release.get("prerelease"):
        raise ValueError("Refusing draft/prerelease")

    archive_asset = asset_by_name(release, "site.tar.gz")
    checksum_asset = asset_by_name(release, "site.tar.gz.sha256")
    archive_data = download(archive_asset["browser_download_url"])
    archive_hash = verify_asset(archive_asset, archive_data)
    checksum_data = download(checksum_asset["browser_download_url"], 4096)
    verify_asset(checksum_asset, checksum_data)
    checksum_text = checksum_data.decode("ascii").strip()
    if not re.fullmatch(r"[0-9a-f]{64}  site\.tar\.gz", checksum_text):
        raise ValueError("Unexpected checksum file format")
    if checksum_text.split()[0] != archive_hash:
        raise ValueError("Archive does not match checksum file")

    STAGING.mkdir(parents=True, exist_ok=True)
    target = STAGING / tag
    tmp = Path(tempfile.mkdtemp(prefix=".incoming-", dir=STAGING))
    try:
        archive = tmp / "site.tar.gz"
        archive.write_bytes(archive_data)
        content = tmp / "content"
        content.mkdir()
        safe_extract(archive, content)
        archive.unlink()
        if target.exists() or target.is_symlink():
            verify_staged(target, content)
            print(f"ALREADY STAGED: {tag}")
        else:
            os.replace(content, target)
            print(f"STAGED OK: {tag}")
    finally:
        shutil.rmtree(tmp)

    print(f"SHA-256: {archive_hash}")
    print(f"PATH: {target}")
    print("PRODUCTION UNCHANGED: no Caddy, systemd or /var/www operations")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, tarfile.TarError) as error:
        raise SystemExit(f"FETCH FAILED: {error}") from error
