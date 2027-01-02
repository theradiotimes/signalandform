#!/usr/bin/env python3
"""scripts/deploy/production_install.py - install a staged SIGNAL & FORM release using fixed production paths

this module doesn't edit or reload Caddy, systemd, or any configuration
use --dry-run before --apply; --apply must run under a tightly sandboxed
privileged service, not an unrestricted recurring root shell
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

LIVE = Path("/var/www/signalandform")
RELEASES = Path("/var/www/signalandform-releases")
STAGING = Path("/home/theradiotimes/signalandform-deploy-lab/staged")
RELEASE_ID = re.compile(r"deploy-([0-9a-f]{40})\Z")
CURRENT_ID = re.compile(r"[0-9a-f]{7,40}\Z")
REQUIRED = (
    "index.html",
    "collections/index.html",
    "collections/early-computing/index.html",
    "assets/style.css",
    "assets/reveal.js",
    "assets/kinetic.js",
    "assets/viewer.js",
    "assets/favicon.svg",
)


def require_trusted_directory(path: Path) -> None:
    """require real root-owned directory at specified path"""
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0:
        raise ValueError(f"Unexpected directory type/owner: {path}")
    if info.st_mode & 0o022:
        raise ValueError(f"Directory is writable by group/others: {path}")


def source_hashes(source: Path) -> dict[str, str]:
    """hash regular source files and reject links, special files, and hard links"""
    if source.is_symlink() or not source.is_dir():
        raise ValueError("Staged source must be a regular directory")
    result: dict[str, str] = {}
    for node in source.rglob("*"):
        relative = node.relative_to(source).as_posix()
        info = node.lstat()
        if stat.S_ISDIR(info.st_mode):
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(f"Unsafe staged entry: {relative}")
        result[relative] = hashlib.sha256(node.read_bytes()).hexdigest()
    for relative in REQUIRED:
        if relative not in result or (source / relative).stat().st_size == 0:
            raise ValueError(f"Missing/empty required new-release file: {relative}")
    return result


def current_target() -> Path:
    """check that the live link points directly into trusted releases"""
    if not LIVE.is_symlink():
        raise ValueError("Live path must be a symbolic link")
    raw = os.readlink(LIVE)
    target = Path(raw)
    if (
        not target.is_absolute()
        or target.parent != RELEASES
        or not CURRENT_ID.fullmatch(target.name)
        or target.is_symlink()
        or not target.is_dir()
    ):
        raise ValueError(f"Unsafe current live target: {raw}")
    require_trusted_directory(target)
    return target


def inspect(tag: str) -> tuple[Path, Path, Path, dict[str, str]]:
    """validate fixed locations, existing link, and candidate content"""
    match = RELEASE_ID.fullmatch(tag)
    if match is None:
        raise ValueError("Expected deploy- followed by the full 40-char commit SHA")
    require_trusted_directory(Path("/var/www"))
    require_trusted_directory(RELEASES)
    previous = current_target()
    source = STAGING / tag
    hashes = source_hashes(source)
    target = RELEASES / match.group(1)
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise ValueError("Existing release target is not a real directory")
    if target.exists():
        require_trusted_directory(target)
        if source_hashes(target) != hashes:
            raise ValueError("Existing release differs from staged candidate")
    return previous, source, target, hashes


def atomic_link(target: Path) -> None:
    """replace only the live symlink using same-directory atomic rename"""
    fd, temporary = tempfile.mkstemp(prefix=".signalandform-link-", dir=LIVE.parent)
    os.close(fd)
    temporary_path = Path(temporary)
    temporary_path.unlink()
    try:
        temporary_path.symlink_to(target)
        os.replace(temporary_path, LIVE)
    finally:
        temporary_path.unlink(missing_ok=True)


def apply(tag: str, *, dry_run: bool) -> str:
    """prepare immutable root-owned release and atomically update one link"""
    previous, source, target, hashes = inspect(tag)
    if dry_run:
        return f"DRY RUN OK: {previous} -> {target}; no changes performed"
    if os.geteuid() != 0:
        raise PermissionError("--apply must run under a restricted privileged service")
    if not target.exists():
        temporary = Path(
            tempfile.mkdtemp(prefix=".signalandform-incoming-", dir=RELEASES)
        )
        try:
            for node in source.rglob("*"):
                relative = node.relative_to(source)
                dest = temporary / relative
                if node.is_dir() and not node.is_symlink():
                    dest.mkdir(parents=True, exist_ok=True)
                    dest.chmod(0o755)
                elif node.is_file() and not node.is_symlink():
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with node.open("rb") as src, dest.open("xb") as out:
                        shutil.copyfileobj(src, out)
                    dest.chmod(0o644)
                else:
                    raise ValueError(f"Staged source changed: {relative}")
            if source_hashes(temporary) != hashes:
                raise ValueError("Staged source changed during copy")
            temporary.chmod(0o755)
            os.rename(temporary, target)
        finally:
            if temporary.exists():
                shutil.rmtree(temporary)
    if previous == target:
        return "ALREADY LIVE"
    if current_target() != previous:
        raise RuntimeError("Live release changed during installation")
    atomic_link(target)
    try:
        if current_target() != target:
            raise RuntimeError("Live symlink verification failed")
    except Exception:
        if LIVE.is_symlink() and os.readlink(LIVE) == str(target):
            atomic_link(previous)
        raise
    return f"DEPLOY OK: {previous.name} -> {target.name}"


def latest_tag() -> str:
    """get latest published release tag from github"""
    url = "https://api.github.com/repos/theradiotimes/signalandform/releases/latest"
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "signalandform-deploy",
        },
    )

    with urlopen(request, timeout=15) as response:
        release = json.load(response)

    if not isinstance(release, dict):
        raise ValueError("Invalid GitHub release response")

    tag = release.get("tag_name")
    if not isinstance(tag, str) or not RELEASE_ID.fullmatch(tag):
        raise ValueError("Unexpected GitHub release tag")

    return tag


def main() -> None:
    """validate and install explicitly selected or latest release"""
    parser = argparse.ArgumentParser(description=__doc__)

    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--tag")
    source.add_argument("--latest", action="store_true")

    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")

    args = parser.parse_args()
    tag = latest_tag() if args.latest else args.tag

    print(apply(tag, dry_run=args.dry_run))


if __name__ == "__main__":
    main()
