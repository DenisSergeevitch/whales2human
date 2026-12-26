"""Read-only PR diff hygiene scanner enforcing AGENTS.md submission rules.

Standard library only (Python 3.11+). Scans only files added or modified on
<head> since merge-base(<base>, <head>) without modifying the working tree.

Checks:
1. Forbidden extensions: notebooks (.ipynb), pickled/model objects (.pkl, .pickle,
   .joblib, .pt, .pth, .onnx, .rds, .rda), raw audio/sensor/binary dumps (.wav,
   .flac, .mp3, .mat, .h5, .hdf5, .parquet, .feather).
2. File size ceiling (default 1 MiB) for newly added/modified non-ledger files.
3. Accidental redistribution of known external inputs listed in ANY .sha256
   manifest under experiments/ (read at both merge-base and head; 64-char hex
   checksums are matched anywhere on non-comment lines and lines without one
   are reported; only blobs already identical at merge-base at the same path
   are exempt).
4. Added text lines containing absolute local paths or common credential/token
   patterns.
5. Added lines in Markdown (.md) files containing broken relative links (resolved
   against the <head> git tree; ignores fenced code blocks, inline code spans,
   external URLs, pure #anchors, and placeholder paths).

Usage:
    python3 -I tools/check_pr_hygiene.py --base main --head HEAD
"""
from __future__ import annotations

import argparse
import hashlib
import posixpath
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

FORBIDDEN_EXTS = frozenset({
    ".ipynb", ".pkl", ".pickle", ".joblib", ".pt", ".pth", ".onnx",
    ".rds", ".rda", ".wav", ".flac", ".mp3", ".mat", ".h5", ".hdf5",
    ".parquet", ".feather",
})

LOCAL_PATH_RE = re.compile(
    r'''(?:(?<![A-Za-z0-9_])/(?:Users|home)/[A-Za-z0-9_][A-Za-z0-9._-]*(?=/|\b|['"\s,;:)]|$)|(?<![A-Za-z0-9_])[A-Za-z]:\\Users\\[A-Za-z0-9_][A-Za-z0-9._-]*(?=\\|\b|['"\s,;:)]|$))'''
)
SECRET_PATTERNS = [
    ("GitHub classic token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("AWS access key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
]

DEFAULT_MAX_BYTES = 1_048_576  # 1 MiB
SIZE_EXEMPT_LEDGERS = frozenset({
    "DISCOVERY_REVIEWS.md",
    "LOG.md",
    "SOURCES.md",
    "experiments/README.md",
    "theories/current/README.md",
    "theories/failed/README.md",
})
HEX64_RE = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{64}(?![0-9a-fA-F])")
HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"(`+)([^`]*?)\1")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")
MD_REF_DEF_RE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*(?:<([^>\s]+)>|([^\s]+))")
MD_REF_USE_RE = re.compile(r"!?\[([^\]]*)\]\[([^\]]*)\]")
MD_SHORTCUT_REF_RE = re.compile(r"!?\[([^\]]+)\](?![(\[:])")
URL_SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def run_git(root: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def run_git_bytes(root: Path, args: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        check=False,
    )


def list_manifests(root: Path, ref: str) -> tuple[list[str], str | None]:
    res = run_git(root, ["ls-tree", "-r", "--name-only", ref, "experiments"])
    if res.returncode != 0:
        return [], f"could not list experiments/ at {ref}: {res.stderr.strip()}"
    return sorted(ln.strip() for ln in res.stdout.splitlines() if ln.strip().endswith(".sha256")), None


def load_known_input_hashes(root: Path, merge_base: str, head: str) -> tuple[dict[str, tuple[str, str]], int, list[str]]:
    """Read every experiments/**/*.sha256 manifest at both merge_base and head.

    Returns (hash -> (manifest_path, entry_name), manifest_count, errors).
    Fails closed if no manifests exist, any manifest cannot be read, or any
    non-comment manifest line lacks a 64-character hexadecimal SHA-256 checksum.
    """
    hashes: dict[str, tuple[str, str]] = {}
    errors: list[str] = []
    manifest_paths: set[str] = set()
    reported_missing: set[tuple[str, int]] = set()

    for ref in (merge_base, head):
        paths, err = list_manifests(root, ref)
        if err:
            errors.append(err)
            continue
        for mpath in paths:
            manifest_paths.add(mpath)
            blob = run_git(root, ["show", f"{ref}:{mpath}"])
            if blob.returncode != 0:
                errors.append(f"could not read manifest {mpath} at {ref}: {blob.stderr.strip()}")
                continue
            for lineno, raw_line in enumerate(blob.stdout.splitlines(), 1):
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                matches = list(HEX64_RE.finditer(line))
                if not matches:
                    key = (mpath, lineno)
                    if key not in reported_missing:
                        reported_missing.add(key)
                        errors.append(f"{mpath}:{lineno}: non-comment manifest line has no 64-char SHA-256 checksum")
                    continue
                for m in matches:
                    digest = m.group(0).lower()
                    rest = " ".join((line[:m.start()] + " " + line[m.end():]).split()).lstrip("*").strip()
                    entry = rest or mpath
                    hashes.setdefault(digest, (mpath, entry))

    if not manifest_paths and not errors:
        errors.append("no experiments/**/*.sha256 manifests found at merge-base or head (cannot verify external inputs)")
    return hashes, len(manifest_paths), errors


def is_committed_project_file(root: Path, merge_base: str, rel_path: str, digest: str) -> bool:
    """Allow only blobs that were already tracked with the identical SHA-256 at merge_base."""
    base_blob = run_git_bytes(root, ["show", f"{merge_base}:{rel_path}"])
    if base_blob.returncode == 0 and hashlib.sha256(base_blob.stdout).hexdigest().lower() == digest:
        return True
    return False


def load_head_tree(root: Path, head: str) -> tuple[set[str], set[str], str | None]:
    """Return (tracked_files, tracked_dirs, error) at git ref `head`."""
    res = run_git(root, ["ls-tree", "-r", "--name-only", "-z", head])
    if res.returncode != 0:
        return set(), set(), f"could not list tree at {head}: {res.stderr.strip()}"
    files: set[str] = set()
    dirs: set[str] = {""}
    for entry in res.stdout.split("\0"):
        if not entry:
            continue
        files.add(entry)
        parent = posixpath.dirname(entry)
        while parent and parent not in dirs:
            dirs.add(parent)
            parent = posixpath.dirname(parent)
    return files, dirs, None


def added_line_numbers(patch_text: str) -> set[int]:
    """Extract 1-based new-file line numbers for '+' lines in a unified diff."""
    added: set[int] = set()
    cur = 0
    for line in patch_text.splitlines():
        m = HUNK_RE.match(line)
        if m:
            cur = int(m.group(1))
            continue
        if line.startswith("+++") or line.startswith("---"):
            continue
        if line.startswith("+"):
            added.add(cur)
            cur += 1
        elif line.startswith("-"):
            continue
        elif line.startswith(" "):
            cur += 1
    return added


def _validate_md_target(
    rel_path: str,
    lineno: int,
    raw_target: str,
    base_dir: str,
    head_files: set[str],
    head_dirs: set[str],
) -> str | None:
    raw_target = raw_target.strip()
    if not raw_target or raw_target.startswith("#"):
        return None
    if URL_SCHEME_RE.match(raw_target):
        return None
    target = raw_target.split("#", 1)[0].split("?", 1)[0]
    if not target or any(ch in target for ch in "<>{}*"):
        return None
    target = urllib.parse.unquote(target)
    if target.startswith("/"):
        norm = posixpath.normpath(target.lstrip("/"))
    else:
        norm = posixpath.normpath(posixpath.join(base_dir, target))
    if norm == ".":
        norm = ""
    if norm == ".." or norm.startswith("../"):
        return f"{rel_path}:{lineno}: broken relative link '{raw_target}' escapes repository root"
    if norm not in head_files and norm not in head_dirs:
        return f"{rel_path}:{lineno}: broken relative link '{raw_target}' (resolved '{norm}' not in head tree)"
    return None


def check_markdown_links(
    rel_path: str,
    text: str,
    added_lines: set[int],
    head_files: set[str],
    head_dirs: set[str],
) -> list[str]:
    """Validate inline and reference-style relative links on added Markdown lines."""
    findings: list[str] = []
    base_dir = posixpath.dirname(rel_path)

    # Pass 1: collect non-fenced lines and all reference-style definitions [label]: target
    non_fenced: list[tuple[int, str]] = []
    ref_defs: dict[str, str] = {}
    in_fence_char: str | None = None
    in_fence_len = 0

    for lineno, line in enumerate(text.splitlines(), 1):
        fm = FENCE_RE.match(line)
        if fm:
            marker = fm.group(1)
            if in_fence_char is None:
                in_fence_char = marker[0]
                in_fence_len = len(marker)
            elif marker[0] == in_fence_char and len(marker) >= in_fence_len and line.strip() == marker:
                in_fence_char = None
                in_fence_len = 0
            continue
        if in_fence_char is not None:
            continue
        non_fenced.append((lineno, line))
        dm = MD_REF_DEF_RE.match(line)
        if dm:
            label = " ".join(dm.group(1).split()).lower()
            target = dm.group(2) or dm.group(3)
            ref_defs.setdefault(label, target)

    # Pass 2: validate inline links, reference definitions, and reference uses on added lines
    for lineno, line in non_fenced:
        if lineno not in added_lines:
            continue
        dm = MD_REF_DEF_RE.match(line)
        if dm:
            target = dm.group(2) or dm.group(3)
            err = _validate_md_target(rel_path, lineno, target, base_dir, head_files, head_dirs)
            if err:
                findings.append(err)
            continue

        stripped = INLINE_CODE_RE.sub("", line)
        for m in MD_LINK_RE.finditer(stripped):
            err = _validate_md_target(rel_path, lineno, m.group(1), base_dir, head_files, head_dirs)
            if err:
                findings.append(err)
        for m in MD_REF_USE_RE.finditer(stripped):
            ref_key = " ".join((m.group(2) or m.group(1)).split()).lower()
            if ref_key in ref_defs:
                err = _validate_md_target(rel_path, lineno, ref_defs[ref_key], base_dir, head_files, head_dirs)
                if err:
                    findings.append(err)
        # Remove inline & full/collapsed ref links before checking shortcut [label] refs
        rem = MD_REF_USE_RE.sub("", MD_LINK_RE.sub("", stripped))
        for m in MD_SHORTCUT_REF_RE.finditer(rem):
            ref_key = " ".join(m.group(1).split()).lower()
            if ref_key in ref_defs:
                err = _validate_md_target(rel_path, lineno, ref_defs[ref_key], base_dir, head_files, head_dirs)
                if err:
                    findings.append(err)
    return findings


def scan_diff(root: Path, base: str, head: str, max_bytes: int) -> tuple[list[str], int, int]:
    mb = run_git(root, ["merge-base", base, head])
    if mb.returncode != 0:
        return [f"could not resolve merge-base({base}, {head}): {mb.stderr.strip()}"], 0, 0
    merge_base = mb.stdout.strip()

    raw = run_git(root, ["diff", "--name-status", "--no-renames", "-z", merge_base, head])
    if raw.returncode != 0:
        return [f"git diff failed: {raw.stderr.strip()}"], 0, 0

    tokens = raw.stdout.split("\0")
    changed: list[tuple[str, str]] = []
    i = 0
    while i + 1 < len(tokens):
        status, path = tokens[i], tokens[i + 1]
        i += 2
        if status and path and status != "D":
            changed.append((status, path))

    known_hashes, manifest_count, manifest_errors = load_known_input_hashes(root, merge_base, head)
    findings: list[str] = list(manifest_errors)

    has_md = any(Path(p).suffix.lower() == ".md" for _, p in changed)
    head_files: set[str] = set()
    head_dirs: set[str] = set()
    if has_md:
        head_files, head_dirs, tree_err = load_head_tree(root, head)
        if tree_err:
            findings.append(tree_err)

    for _status, rel_path in changed:
        suffix = Path(rel_path).suffix.lower()
        if suffix in FORBIDDEN_EXTS:
            findings.append(f"{rel_path}: forbidden file extension '{suffix}' (keep raw data, notebooks, and models outside git)")

        blob = run_git_bytes(root, ["show", f"{head}:{rel_path}"])
        if blob.returncode != 0:
            findings.append(f"{rel_path}: could not read blob at {head}")
            continue
        data = blob.stdout
        if rel_path not in SIZE_EXEMPT_LEDGERS and len(data) > max_bytes:
            findings.append(f"{rel_path}: file size {len(data):,} bytes exceeds {max_bytes:,}-byte limit")

        digest = hashlib.sha256(data).hexdigest().lower()
        if digest in known_hashes:
            mpath, entry = known_hashes[digest]
            if not is_committed_project_file(root, merge_base, rel_path, digest):
                findings.append(f"{rel_path}: SHA-256 matches external dataset '{entry}' in {mpath}")

        if b"\x00" in data[:8192]:
            continue
        patch = run_git(root, ["diff", "-U0", merge_base, head, "--", rel_path])
        if patch.returncode != 0:
            findings.append(f"{rel_path}: git diff failed ({patch.stderr.strip()}); could not scan added lines")
            continue
        for line in patch.stdout.splitlines():
            if not line.startswith("+") or line.startswith("+++"):
                continue
            added = line[1:]
            if LOCAL_PATH_RE.search(added):
                findings.append(f"{rel_path}: added line contains absolute local path: {added.strip()[:100]}")
            for label, pat in SECRET_PATTERNS:
                if pat.search(added):
                    findings.append(f"{rel_path}: added line matches {label} pattern")

        if suffix == ".md" and head_files:
            md_text = data.decode("utf-8", errors="replace")
            findings.extend(
                check_markdown_links(rel_path, md_text, added_line_numbers(patch.stdout), head_files, head_dirs)
            )

    return findings, manifest_count, len(known_hashes)


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only PR diff hygiene scanner for whales2human.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--base", default="main")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    args = parser.parse_args()

    findings, manifest_count, hash_count = scan_diff(args.root.resolve(), args.base, args.head, args.max_bytes)
    if findings:
        for item in findings:
            print(f"HYGIENE FAIL: {item}", file=sys.stderr)
        return 1
    print(
        f"HYGIENE PASS: {args.head} vs {args.base} passed extension, size, "
        f"manifest-SHA ({manifest_count} manifests, {hash_count} hashes), local-path, secret, and markdown-link checks."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
