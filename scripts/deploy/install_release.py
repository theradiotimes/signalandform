#!/usr/bin/env python3
"""scripts/deploy/install_release.py - install a staged static site in an isolated release root

this version intentionally has no production mode
all writes are confined to explicitly supplied sandbox root resolved under /tmp or /var/tmp
"""

import argparse
import hashlib
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path

RELEASE_RE = re.compile(r"[0-9a-f]{7,40}\Z")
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


def validate_tree(source: Path) -> dict[str, str]:
    """reject unsafe file types and hash every regular file in staged site"""
    if source.is_symlink() or not source.is_dir():
        raise ValueError("Source must be a real directory")
    hashes: dict[str, str] = {}
    for node in source.rglob("*"):
        relative = node.relative_to(source).as_posix()
        mode = node.lstat().st_mode
        if stat.S_ISDIR(mode):
            continue
        if not stat.S_ISREG(mode) or node.is_symlink():
            raise ValueError(f"Unsafe source entry: {relative}")
        if node.stat().st_nlink != 1:
            raise ValueError(f"Hard-linked source file: {relative}")
        hashes[relative] = hashlib.sha256(node.read_bytes()).hexdigest()
    for relative in REQUIRED:
        if relative not in hashes or not (source / relative).stat().st_size:
            raise ValueError(f"Missing required file: {relative}")
    return hashes


def sandbox_path(root: Path) -> Path:
    """restrict the installation area to real sandbox directory under /tmp"""
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Sandbox root must already exist and not be a symlink")
    resolved = root.resolve(strict=True)
    if not any(
        resolved.is_relative_to(Path(base).resolve())
        and resolved != Path(base).resolve()
        for base in ("/tmp", "/var/tmp")
    ):
        raise ValueError("Sandbox root must be beneath /tmp or /var/tmp")
    if root.stat().st_uid != os.getuid():
        raise ValueError("Sandbox must be owned by the invoking user")
    return resolved


def install(source: Path, sha: str, root: Path, fail_after_switch: bool = False) -> str:
    """copy and verify release, atomically switch the sandbox symlink"""
    if not RELEASE_RE.fullmatch(sha):
        raise ValueError("Invalid release id")
    root = sandbox_path(root)
    source_hashes = validate_tree(source)
    releases = root / "releases"
    releases.mkdir(mode=0o755, exist_ok=True)
    if releases.is_symlink() or not releases.is_dir():
        raise ValueError("Unsafe releases directory")
    live = root / "live"
    if live.exists() and not live.is_symlink():
        raise ValueError("live must be a symlink")
    previous = os.readlink(live) if live.is_symlink() else None
    if previous is not None:
        previous_path = Path(previous)
        if previous_path.parent != releases or not RELEASE_RE.fullmatch(
            previous_path.name
        ):
            raise ValueError("Unsafe current symlink target")
        if not previous_path.is_dir() or previous_path.is_symlink():
            raise ValueError("Missing or unsafe current release")
    target = releases / sha
    if target.exists() or target.is_symlink():
        if (
            target.is_symlink()
            or not target.is_dir()
            or validate_tree(target) != source_hashes
        ):
            raise ValueError("Existing release does not match staged content")
    else:
        temp = Path(tempfile.mkdtemp(prefix=".incoming-", dir=releases))
        try:
            for path in source.rglob("*"):
                relative = path.relative_to(source)
                dest = temp / relative
                if path.is_dir():
                    dest.mkdir(parents=True, exist_ok=True)
                    dest.chmod(0o755)
                else:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("rb") as src, dest.open("xb") as dst:
                        shutil.copyfileobj(src, dst)
                    dest.chmod(0o644)
            if validate_tree(temp) != source_hashes:
                raise ValueError("Source changed during installation")
            os.rename(temp, target)
        finally:
            if temp.exists():
                shutil.rmtree(temp)
    if previous == str(target):
        return "ALREADY LIVE"
    with tempfile.TemporaryDirectory(prefix=".link-", dir=root) as link_dir:
        link = Path(link_dir) / "live"
        link.symlink_to(target)
        os.replace(link, live)
    try:
        if fail_after_switch:
            raise RuntimeError("Injected failure after switch")
        if live.resolve(strict=True) != target:
            raise RuntimeError("Live symlink verification failed")
    except Exception:
        if previous is not None:
            with tempfile.TemporaryDirectory(prefix=".rollback-", dir=root) as link_dir:
                link = Path(link_dir) / "live"
                link.symlink_to(previous)
                os.replace(link, live)
        else:
            live.unlink(missing_ok=True)
        raise
    return "DEPLOY OK"


def main() -> None:
    """run the installer against explicit temporary sandbox"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--sha", required=True)
    parser.add_argument("--sandbox-root", required=True, type=Path)
    args = parser.parse_args()
    print(install(args.source, args.sha, args.sandbox_root))
    print("PRODUCTION UNCHANGED")


if __name__ == "__main__":
    main()
