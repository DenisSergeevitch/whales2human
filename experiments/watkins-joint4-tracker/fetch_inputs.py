#!/usr/bin/env python3
"""Download and SHA-256-verify pinned Watkins S63W 4-channel FLACs outside the checkout.

Usage:
    python3 -I fetch_inputs.py MANIFEST GROUPS OUT_DIR [--role ROLE] [--seed DIR ...] [--check-only]

Roles:
    development  14 development groups (2 dates: 02-Apr-1990, 14-Oct-1990)
    reused_s63w  23 reused S63W benchmark groups (6 dates: 1984, Oct 1990, 1995)
    fresh_1972    2 untouched 1972 groups (1 date: 06-Aug-1972, tape 72009)
    evaluation   reused_s63w + fresh_1972 (25 groups, 7 dates)
    all          all 39 groups (156 FLACs, 9 dates)
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import BinaryIO

VALID_ROLES = {"development", "reused_s63w", "fresh_1972", "evaluation", "all"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_manifest(path: Path) -> dict[str, tuple[str, str]]:
    out: dict[str, tuple[str, str]] = {}
    for line in path.read_text().splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        if len(parts) < 3:
            raise ValueError(f"Malformed manifest line: {line}")
        out[parts[1]] = (parts[0].lower(), parts[2])
    return out


def select_files(groups_path: Path, role: str) -> list[str]:
    want_roles = (
        {"reused_s63w", "fresh_1972"}
        if role == "evaluation"
        else ({"development", "reused_s63w", "fresh_1972"} if role == "all" else {role})
    )
    files: list[str] = []
    seen: set[str] = set()
    for line in groups_path.read_text().splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        if len(parts) < 8:
            raise ValueError(f"Malformed groups.txt line: {line}")
        g_role = parts[0]
        if g_role not in want_roles:
            continue
        for stem in parts[4:8]:
            fn = f"{stem}.flac"
            if fn not in seen:
                seen.add(fn)
                files.append(fn)
    return files


class ChecksumMismatch(ValueError):
    """The staged bytes do not match the manifest."""


def copy_verified(src: BinaryIO, dst: Path, expected_sha: str) -> None:
    tmp = tempfile.NamedTemporaryFile(dir=dst.parent, delete=False)
    try:
        with tmp:
            shutil.copyfileobj(src, tmp, length=1 << 18)
        got = sha256_file(Path(tmp.name))
        if got != expected_sha:
            raise ChecksumMismatch(f"SHA-256 mismatch for {dst.name}: expected {expected_sha}, got {got}")
        # A hard link publishes the complete file only if dst is still absent.
        os.link(tmp.name, dst)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def download_verified(url: str, dst: Path, expected_sha: str, retries: int = 4) -> None:
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "whales2human-watkins-joint4-tracker/1.0"})
            with urllib.request.urlopen(req, timeout=90) as resp:
                copy_verified(resp, dst, expected_sha)
            return
        except FileExistsError:
            raise
        except Exception as exc:
            if attempt == retries:
                raise RuntimeError(f"Failed downloading {url} after {retries} attempts: {exc}") from exc
            time.sleep(min(15, 2 * attempt))


def main() -> int:
    ap = argparse.ArgumentParser(description="Fetch and SHA-256-verify pinned Watkins 4-channel FLACs.")
    ap.add_argument("manifest", type=Path)
    ap.add_argument("groups", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--role", default="evaluation", choices=sorted(VALID_ROLES))
    ap.add_argument("--seed", type=Path, action="append", default=[])
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args()

    manifest = parse_manifest(args.manifest)
    files = select_files(args.groups, args.role)
    if not args.check_only:
        args.out_dir.mkdir(parents=True, exist_ok=True)

    kept = seeded = fetched = missing = bad = 0
    for fn in files:
        if fn not in manifest:
            raise KeyError(f"{fn} missing from {args.manifest}")
        exp_sha, url = manifest[fn]
        dst = args.out_dir / fn
        if dst.exists():
            if sha256_file(dst) == exp_sha:
                kept += 1
                continue
            bad += 1
            print(f"MISMATCH {fn}: SHA-256 differs, leaving existing file untouched", file=sys.stderr)
            continue

        if args.check_only:
            missing += 1
            print(f"MISSING {fn}", file=sys.stderr)
            continue

        try:
            for sdir in args.seed:
                cand = sdir / fn
                if not cand.is_file():
                    continue
                try:
                    with cand.open("rb") as src:
                        copy_verified(src, dst, exp_sha)
                except ChecksumMismatch:
                    continue
                seeded += 1
                break
            else:
                print(f"FETCH {fn} <- {url}", flush=True)
                download_verified(url, dst, exp_sha)
                fetched += 1
        except FileExistsError:
            bad += 1
            print(f"SKIP {fn}: destination appeared, leaving it untouched", file=sys.stderr)
        except (OSError, RuntimeError) as exc:
            bad += 1
            print(f"FAILED {fn}: {exc}", file=sys.stderr)

    if args.check_only:
        print(f"check-only role={args.role}: total={len(files)} ok={kept} missing={missing} bad={bad}")
        return 0 if (missing == 0 and bad == 0) else 1
    print(f"done role={args.role}: total={len(files)} kept={kept} seeded={seeded} fetched={fetched} bad={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
