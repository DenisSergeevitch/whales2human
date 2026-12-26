"""Download pinned S63W 4-channel Dominica FLACs with SHA-256 verification.

Usage:
  python3 -I fetch_s63w.py <MANIFEST> <GROUPS_TXT> <OUT_DIR> [--role development|scoring|all] [--check-only] [--workers 4]

WHOI terms: personal and academic use only; keep <OUT_DIR> strictly outside any git repository
and never repost audio or associated metadata.
Standard library only (uses urllib, or curl -C - if available for resilient resume).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def select_files(manifest: Path, groups_txt: Path, role: str) -> list[tuple[str, str, str]]:
    want = set()
    for line in open(groups_txt, encoding="utf-8"):
        parts = line.split()
        if not parts:
            continue
        gid = parts[0]
        is_score = gid.startswith("s")
        is_dev = gid.startswith(("d", "o"))
        if role == "development" and not is_dev:
            continue
        if role == "scoring" and not is_score:
            continue
        want.update(f"{st}.flac" for st in parts[4:8])

    rows = []
    for line in open(manifest, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) == 3 and parts[1] in want:
            rows.append((parts[0], parts[1], parts[2]))
    if len(rows) != len(want):
        raise SystemExit(f"Manifest mismatch: expected {len(want)} files for role={role}, found {len(rows)}")
    return rows


def download_one(item: tuple[str, str, str], out_dir: Path, has_curl: bool) -> tuple[bool, str, int, float]:
    h, name, url = item
    dest = out_dir / name
    part = out_dir / (name + ".part")
    t0 = time.time()
    for attempt in range(12):
        try:
            if has_curl:
                cmd = [
                    "curl", "-4", "-L", "-sS", "-C", "-",
                    "-A", "whales2human-replay/1.0",
                    "--connect-timeout", "20",
                    "--speed-time", "25",
                    "--speed-limit", "1024",
                    "--max-time", "120",
                    "-o", str(part),
                    url,
                ]
                p = subprocess.run(cmd, capture_output=True, text=True)
                if p.returncode == 0 and part.exists() and part.stat().st_size > 0:
                    if sha256_file(part) == h:
                        os.replace(part, dest)
                        return True, name, dest.stat().st_size, round(time.time() - t0, 1)
                    part.unlink(missing_ok=True)
                elif "416" in p.stderr or "range" in p.stderr.lower():
                    part.unlink(missing_ok=True)
            else:
                req = urllib.request.Request(url, headers={"User-Agent": "whales2human-replay/1.0"})
                with urllib.request.urlopen(req, timeout=180) as r, open(part, "wb") as f:
                    shutil.copyfileobj(r, f, 1 << 20)
                if sha256_file(part) == h:
                    os.replace(part, dest)
                    return True, name, dest.stat().st_size, round(time.time() - t0, 1)
                part.unlink(missing_ok=True)
        except Exception:
            part.unlink(missing_ok=True)
        time.sleep(1 + min(attempt, 5))
    part.unlink(missing_ok=True)
    return False, name, 0, round(time.time() - t0, 1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest", type=Path)
    ap.add_argument("groups_txt", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--role", choices=["development", "scoring", "all"], default="all")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    rows = select_files(args.manifest, args.groups_txt, args.role)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    ok = bad = 0
    todo = []
    for h, name, url in rows:
        dest = args.out_dir / name
        if dest.exists() and sha256_file(dest) == h:
            ok += 1
        elif args.check_only:
            print("MISSING" if not dest.exists() else "DIFFERS", name)
            bad += 1
        else:
            todo.append((h, name, url))

    if args.check_only:
        print(f"checked {ok}/{len(rows)} OK, {bad} missing/different (role={args.role})")
        return 0 if bad == 0 else 1

    print(f"role={args.role}: {len(rows)} files ({ok} verified, {len(todo)} to download)", flush=True)
    if not todo:
        return 0

    has_curl = shutil.which("curl") is not None
    t0 = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(download_one, item, args.out_dir, has_curl) for item in todo]
        for fut in concurrent.futures.as_completed(futs):
            success, name, sz, dt = fut.result()
            if success:
                ok += 1
                print(f"  [{ok:3d}/{len(rows)}] {name} {sz/1e6:5.2f} MB in {dt:5.1f}s (elapsed {time.time()-t0:.0f}s)", flush=True)
            else:
                bad += 1
                print(f"  FAILED {name}", flush=True)

    print(f"verified {ok}/{len(rows)} (failed {bad}, total {time.time()-t0:.1f}s)", flush=True)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
