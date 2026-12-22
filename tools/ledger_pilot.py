"""Pilot per-PR ledger fragments and read-only merge-conflict preflight (#434).

Standard library only (Python 3.11+). Designed to eliminate repeated append-only
merge conflicts in DISCOVERY_REVIEWS.md, LOG.md and SOURCES.md while preserving
a single readable combined history (same generated-block pattern as
assets/progress_bar.py).

Subcommands:
    validate  Validate per-PR fragments under records/{reviews,log,sources}/<PR>.md
    build     Deterministically compile fragments into marked ledger blocks (--check for CI)
    preflight Read-only merge simulation against base ref + conflict classification
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

PR_FILE_RE = re.compile(r"^(\d+)\.md$")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
OWNER_RE = re.compile(r"@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?")

SHARED_LEDGERS = frozenset({
    "DISCOVERY_REVIEWS.md",
    "LOG.md",
    "SOURCES.md",
    "experiments/README.md",
    "theories/current/README.md",
    "theories/failed/README.md",
})

TABLE_SPECS = {
    "log": {
        "target": "LOG.md",
        "start": "<!-- ledger-pilot:log:start -->",
        "end": "<!-- ledger-pilot:log:end -->",
        "columns": 8,
        "heading": "### Compiled contribution entries",
        "header": "| Date | ID | Owner | PR | Prediction or change | Evidence and comparison | Decision and next step | Sources |\n| --- | --- | --- | --- | --- | --- | --- | --- |",
        "insert_before_markers": (),
    },
    "sources": {
        "target": "SOURCES.md",
        "start": "<!-- ledger-pilot:sources:start -->",
        "end": "<!-- ledger-pilot:sources:end -->",
        "columns": 4,
        "heading": "### Compiled source-use entries",
        "header": "| Date | Owner and PR | Work | Sources and use |\n| --- | --- | --- | --- |",
        "insert_before_markers": ("For a new entry use the date,", "## Which recordings overlap"),
    },
    "reviews": {
        "target": "DISCOVERY_REVIEWS.md",
        "start": "<!-- ledger-pilot:reviews:start -->",
        "end": "<!-- ledger-pilot:reviews:end -->",
        "columns": None,
        "heading": None,
        "header": None,
        "insert_before_markers": (),
    },
}


def split_markdown_row(line: str) -> list[str]:
    """Split a single Markdown table row into cells, respecting escaped pipes."""
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        return []
    inner = stripped[1:-1]
    cells: list[str] = []
    buf: list[str] = []
    escaped = False
    for ch in inner:
        if escaped:
            buf.append(ch)
            escaped = False
        elif ch == "\\":
            buf.append(ch)
            escaped = True
        elif ch == "|":
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


def discover_fragments(records_dir: Path, kind: str) -> list[tuple[int, Path]]:
    subdir = records_dir / kind
    if not subdir.exists():
        return []
    found: list[tuple[int, Path]] = []
    for path in sorted(subdir.iterdir()):
        if path.name.startswith(".") or path.name == "README.md":
            continue
        m = PR_FILE_RE.match(path.name)
        if not m:
            raise ValueError(f"Invalid fragment filename (expected <PR_NUMBER>.md): {path}")
        found.append((int(m.group(1)), path))
    found.sort(key=lambda item: item[0])
    return found


def validate_fragment(kind: str, pr_num: int, path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return [f"{path}: empty fragment"]
    if not DATE_RE.search(text):
        errors.append(f"{path}: missing YYYY-MM-DD date")
    pr_url_token = f"/pull/{pr_num}"
    pr_short_token = f"#{pr_num}"
    if pr_url_token not in text and pr_short_token not in text:
        errors.append(f"{path}: missing PR reference (#{pr_num} or /pull/{pr_num})")
    if kind in ("log", "sources") and not OWNER_RE.search(text):
        errors.append(f"{path}: missing @owner handle")

    expected_cols = TABLE_SPECS[kind]["columns"]
    if expected_cols is not None:
        lines = [ln for ln in text.splitlines() if ln.strip()]
        if len(lines) != 1 or not (lines[0].strip().startswith("|") and lines[0].strip().endswith("|")):
            errors.append(f"{path}: expected single Markdown table row starting and ending with '|'")
        else:
            cells = split_markdown_row(lines[0])
            if len(cells) != expected_cols:
                errors.append(
                    f"{path}: expected {expected_cols} columns for {kind} table, got {len(cells)}"
                )
    return errors


def cmd_validate(root: Path, records_dir: Path) -> int:
    all_errors: list[str] = []
    total = 0
    for kind in ("reviews", "log", "sources"):
        try:
            frags = discover_fragments(records_dir, kind)
        except ValueError as exc:
            all_errors.append(str(exc))
            continue
        for pr_num, path in frags:
            total += 1
            all_errors.extend(validate_fragment(kind, pr_num, path))
    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"Validated {total} ledger fragment(s): OK")
    return 0


def compile_block(kind: str, fragments: list[tuple[int, Path]]) -> str:
    spec = TABLE_SPECS[kind]
    start_marker = spec["start"]
    end_marker = spec["end"]
    body_parts = [path.read_text(encoding="utf-8").strip() for _, path in fragments]
    if kind == "reviews":
        body = "\n\n".join(body_parts)
        return f"{start_marker}\n{body}\n{end_marker}" if body else f"{start_marker}\n{end_marker}"
    rows = "\n".join(body_parts)
    heading = spec["heading"]
    header = spec["header"]
    return f"{start_marker}\n{heading}\n\n{header}\n{rows}\n{end_marker}"


def update_marked_file(target: Path, kind: str, block: str, check_only: bool) -> bool:
    spec = TABLE_SPECS[kind]
    start_marker = spec["start"]
    end_marker = spec["end"]
    original = target.read_text(encoding="utf-8")

    if start_marker in original and end_marker in original:
        pre, rest = original.split(start_marker, 1)
        _, post = rest.split(end_marker, 1)
        updated = f"{pre}{block}{post}"
    else:
        inserted = False
        for marker in spec["insert_before_markers"]:
            idx = original.find(marker)
            if idx != -1:
                prefix = original[:idx].rstrip("\n")
                suffix = original[idx:]
                updated = f"{prefix}\n\n{block}\n\n{suffix}"
                inserted = True
                break
        if not inserted:
            prefix = original.rstrip("\n")
            updated = f"{prefix}\n\n{block}\n"

    if updated == original:
        return False
    if not check_only:
        target.write_text(updated, encoding="utf-8")
    return True


def cmd_build(root: Path, records_dir: Path, check_only: bool) -> int:
    if cmd_validate(root, records_dir) != 0:
        return 1
    changed: list[str] = []
    for kind in ("reviews", "log", "sources"):
        frags = discover_fragments(records_dir, kind)
        if not frags:
            continue
        rel_target = TABLE_SPECS[kind]["target"]
        target = root / rel_target
        if not target.exists():
            print(f"ERROR: target ledger missing: {target}", file=sys.stderr)
            return 1
        block = compile_block(kind, frags)
        if update_marked_file(target, kind, block, check_only=check_only):
            changed.append(rel_target)
    if check_only:
        if changed:
            print(f"OUT OF SYNC: {', '.join(changed)}", file=sys.stderr)
            return 1
        print("Compiled ledgers are up to date.")
        return 0
    if changed:
        print(f"Updated: {', '.join(changed)}")
    else:
        print("No ledger changes needed.")
    return 0


def run_git(root: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def branch_non_ledger_blobs(root: Path, base: str, tip: str) -> dict[str, str]:
    """Return {path: tip_blob_oid_or_DELETED} for non-ledger files changed on tip since merge-base(base, tip)."""
    mb = run_git(root, ["merge-base", base, tip])
    if mb.returncode != 0:
        raise RuntimeError(f"git merge-base {base} {tip} failed: {mb.stderr.strip()}")
    merge_base = mb.stdout.strip()
    diff = run_git(root, ["diff", "--raw", "--no-renames", "-z", merge_base, tip])
    if diff.returncode != 0:
        raise RuntimeError(f"git diff failed: {diff.stderr.strip()}")
    tokens = diff.stdout.split("\0")
    result: dict[str, str] = {}
    i = 0
    while i + 1 < len(tokens):
        meta = tokens[i]
        path = tokens[i + 1]
        i += 2
        if not meta or not path or path in SHARED_LEDGERS:
            continue
        # meta format: ":oldmode newmode oldsha newsha status"
        parts = meta.lstrip(":").split()
        new_sha = parts[3]
        status = parts[4]
        result[path] = "DELETED" if status == "D" else new_sha
    return result


def cmd_preflight(root: Path, base: str, head: str, prior_head: str | None) -> int:
    """Read-only merge simulation using git merge-tree --write-tree."""
    res = run_git(root, ["merge-tree", "--write-tree", "--name-only", base, head])
    if res.returncode == 0:
        print(f"CLEAN MERGE: {head} merges cleanly into {base} (zero conflicts).")
        conflicts: list[str] = []
    elif res.returncode == 1:
        lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
        conflicts = []
        for ln in lines[1:]:
            if ln.startswith("CONFLICT ") or ln.startswith("Auto-merging "):
                continue
            if "\t" in ln or " " in ln:
                continue
            conflicts.append(ln)
        ledger_conflicts = [p for p in conflicts if p in SHARED_LEDGERS]
        research_conflicts = [p for p in conflicts if p not in SHARED_LEDGERS]
        print(f"CONFLICTS DETECTED ({len(conflicts)} total):")
        print(f"  Shared ledgers ({len(ledger_conflicts)}): {', '.join(ledger_conflicts) or 'none'}")
        print(f"  Research/other ({len(research_conflicts)}): {', '.join(research_conflicts) or 'none'}")
        if ledger_conflicts and not research_conflicts:
            print("  Classification: LEDGER-ONLY CONFLICT (research files unaffected).")
    else:
        print(f"ERROR running git merge-tree: {res.stderr.strip()}", file=sys.stderr)
        return 2

    if prior_head:
        try:
            prior_blobs = branch_non_ledger_blobs(root, base, prior_head)
            head_blobs = branch_non_ledger_blobs(root, base, head)
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        drifted = sorted(
            p for p in (set(prior_blobs) | set(head_blobs))
            if prior_blobs.get(p) != head_blobs.get(p)
        )
        if drifted:
            print(f"RECONCILIATION DRIFT: branch non-ledger files changed since {prior_head}: {', '.join(drifted)}")
            return 1
        print(
            f"RECONCILIATION VERIFIED: all {len(head_blobs)} branch non-ledger file(s) "
            f"byte-identical to {prior_head} (unrelated {base} changes ignored)."
        )

    return 1 if conflicts else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Per-PR ledger fragment pilot and read-only conflict preflight.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--records-dir", type=Path, default=None)
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="Validate per-PR ledger fragments.")

    p_build = sub.add_parser("build", help="Compile per-PR fragments into combined ledgers.")
    p_build.add_argument("--check", action="store_true", help="Exit nonzero if ledgers are out of sync.")

    p_pre = sub.add_parser("preflight", help="Simulate merging base into head without touching working tree.")
    p_pre.add_argument("--base", default="main")
    p_pre.add_argument("--head", default="HEAD")
    p_pre.add_argument("--prior-head", default=None, help="Verify branch non-ledger files are byte-identical to this ref.")

    args = parser.parse_args()
    root = args.root.resolve()
    records_dir = (args.records_dir or (root / "records")).resolve()

    if args.cmd == "validate":
        return cmd_validate(root, records_dir)
    if args.cmd == "build":
        return cmd_build(root, records_dir, check_only=args.check)
    if args.cmd == "preflight":
        return cmd_preflight(root, args.base, args.head, args.prior_head)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
