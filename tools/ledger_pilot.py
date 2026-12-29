"""Pilot per-PR ledger fragments, PR hygiene audit, conflict preflight and conflict resolver (#434).

Standard library only (Python 3.11+). Designed to eliminate repeated append-only
merge conflicts in DISCOVERY_REVIEWS.md, LOG.md, SOURCES.md,
theories/failed/README.md, and experiments/README.md while preserving a single
readable combined history (same generated-block pattern as
assets/progress_bar.py).

Subcommands:
    validate  Validate per-PR fragments under records/{reviews,log,sources,failed,experiments}/<PR>.md
    build     Deterministically compile fragments into marked ledger/index blocks (--check for CI)
    preflight Read-only merge simulation against base ref + branch-only drift check
    audit     Read-only PR hygiene check (required ledger rows, column counts, placement, local links)
    resolve   Combine both sides' added lines in shared ledgers during a conflicted merge; --edits is for a PR's author
"""
from __future__ import annotations

import argparse
import itertools
import re
import subprocess
import sys
import tempfile
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

PR_FILE_RE = re.compile(r"^(\d+)\.md$")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
OWNER_RE = re.compile(r"@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?")
INLINE_LINK_RE = re.compile(r"\]\(([^)]+)\)")
REF_DEF_RE = re.compile(r"^\s*\[[^\]]+\]:\s*(\S+)", re.MULTILINE)


def extract_markdown_targets(text: str) -> list[str]:
    """Extract link destinations from inline links (stripping titles/anchors) and ref definitions."""
    cleaned = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    cleaned = re.sub(r"`[^`]*`", "", cleaned)
    targets: list[str] = []
    for raw in INLINE_LINK_RE.findall(cleaned):
        dest = raw.strip()
        if dest.startswith("<"):
            end = dest.find(">")
            dest = dest[1:end] if end != -1 else dest[1:]
        else:
            dest = dest.split()[0] if dest.split() else ""
        dest = dest.split("#", 1)[0].strip()
        if dest:
            targets.append(dest)
    for raw in REF_DEF_RE.findall(cleaned):
        dest = raw.strip().strip("<>").split("#", 1)[0].strip()
        if dest:
            targets.append(dest)
    return targets

SHARED_LEDGERS = frozenset({
    "DISCOVERY_REVIEWS.md",
    "LOG.md",
    "SOURCES.md",
    "experiments/README.md",
    "theories/current/README.md",
    "theories/failed/README.md",
})

FOLD = "\x1f"  # Stands for a line break inside a block that a merge must not split.
LIST_ITEM = re.compile(r"\s*([-*+]|\d+[.)])\s")

FRAGMENT_KINDS = ("reviews", "log", "sources", "failed", "experiments")

TABLE_SPECS = {
    "log": {
        "target": "LOG.md",
        "start": "<!-- ledger-pilot:log:start -->",
        "end": "<!-- ledger-pilot:log:end -->",
        "columns": 8,
        "require_date": True,
        "require_owner": True,
        "require_pr_ref": True,
        "heading": "### Compiled contribution entries",
        "header": "| Date | ID | Owner | PR | Prediction or change | Evidence and comparison | Decision and next step | Sources |\n| --- | --- | --- | --- | --- | --- | --- | --- |",
        "insert_before_markers": (),
    },
    "sources": {
        "target": "SOURCES.md",
        "start": "<!-- ledger-pilot:sources:start -->",
        "end": "<!-- ledger-pilot:sources:end -->",
        "columns": 4,
        "require_date": True,
        "require_owner": True,
        "require_pr_ref": True,
        "heading": "### Compiled source-use entries",
        "header": "| Date | Owner and PR | Work | Sources and use |\n| --- | --- | --- | --- |",
        "insert_before_markers": ("For a new entry use the date,", "## Which recordings overlap"),
    },
    "reviews": {
        "target": "DISCOVERY_REVIEWS.md",
        "start": "<!-- ledger-pilot:reviews:start -->",
        "end": "<!-- ledger-pilot:reviews:end -->",
        "columns": None,
        "require_date": True,
        "require_owner": False,
        "require_pr_ref": True,
        "heading": None,
        "header": None,
        "insert_before_markers": (),
    },
    "failed": {
        "target": "theories/failed/README.md",
        "start": "<!-- ledger-pilot:failed:start -->",
        "end": "<!-- ledger-pilot:failed:end -->",
        "columns": 3,
        "require_date": False,
        "require_owner": False,
        "require_pr_ref": False,
        "heading": "### Compiled failed-theory entries",
        "header": "| Claim we set aside | What defeated it | What to preserve |\n| --- | --- | --- |",
        "insert_before_markers": ("[Live questions](../current/)",),
    },
    "experiments": {
        "target": "experiments/README.md",
        "start": "<!-- ledger-pilot:experiments:start -->",
        "end": "<!-- ledger-pilot:experiments:end -->",
        "columns": None,
        "require_date": False,
        "require_owner": False,
        "require_pr_ref": True,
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
    if "\\" not in inner:
        return [cell.strip() for cell in inner.split("|")]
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
    spec = TABLE_SPECS[kind]
    errors: list[str] = []
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return [f"{path}: empty fragment"]
    if spec["require_date"] and not DATE_RE.search(text):
        errors.append(f"{path}: missing YYYY-MM-DD date")
    pr_url_token = f"/pull/{pr_num}"
    pr_short_token = f"#{pr_num}"
    if spec["require_pr_ref"] and pr_url_token not in text and pr_short_token not in text:
        errors.append(f"{path}: missing PR reference (#{pr_num} or /pull/{pr_num})")
    if spec["require_owner"] and not OWNER_RE.search(text):
        errors.append(f"{path}: missing @owner handle")

    expected_cols = spec["columns"]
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
    elif kind == "experiments":
        first = text.splitlines()[0].strip()
        if not first.startswith("## "):
            errors.append(f"{path}: experiments fragment must start with a '## ' section heading")
    return errors


def cmd_validate(root: Path, records_dir: Path) -> int:
    all_errors: list[str] = []
    total = 0
    for kind in FRAGMENT_KINDS:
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
    if spec["columns"] is None:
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
    for kind in FRAGMENT_KINDS:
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


REVIEW_DATE_LINE_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\s*)?(?:Reviewed\s+)?\d{4}-\d{2}-\d{2}\b"
)
ANY_PR_REF_RE = re.compile(
    r"\[(?:PR\s*)?#(\d+)\]\([^)]+/pull/\1\b[^)]*\)|https?://github\.com/[^\s)]+/pull/(\d+)\b|\[(?:PR\s*)?#(\d+)\]|(?<![\w/])#(\d+)\b"
)


def leading_review_pr(line: str) -> int | None:
    """Return the first PR number on a dated DISCOVERY_REVIEWS line, or None."""
    if not REVIEW_DATE_LINE_RE.match(line):
        return None
    m = ANY_PR_REF_RE.search(line)
    if not m:
        return None
    for grp in m.groups():
        if grp is not None:
            return int(grp)
    return None


def is_gfm_separator(line: str, expected_cols: int) -> bool:
    """Return True if line is a GFM table separator row with expected_cols columns."""
    sep_cols = split_markdown_row(line)
    return len(sep_cols) == expected_cols and all(re.fullmatch(r":?-{3,}:?", c) for c in sep_cols)


def is_in_valid_gfm_table(lines: list[str], row_idx: int, expected_cols: int) -> bool:
    """Walk up contiguous pipe lines from row_idx and require a GFM header + separator with expected_cols."""
    top = row_idx
    while top > 0 and lines[top - 1].strip().startswith("|"):
        top -= 1
    if row_idx < top + 2:
        return False
    hdr_cols = split_markdown_row(lines[top])
    if len(hdr_cols) != expected_cols:
        return False
    return is_gfm_separator(lines[top + 1], expected_cols)


def cmd_audit(root: Path, pr_num: int, base: str | None) -> int:
    """Read-only PR hygiene audit for required ledger rows, column counts, placement, and optional local links."""
    errors: list[str] = []
    pr_url = f"/pull/{pr_num}"
    pr_pat = re.compile(rf"(?:/pull/{pr_num}\b|\[#{pr_num}\]|\[PR #{pr_num}\]|(?<![\w/])#{pr_num}\b)")

    merge_base: str | None = None
    if base:
        mb = run_git(root, ["merge-base", base, "HEAD"])
        if mb.returncode != 0:
            errors.append(f"could not resolve --base ref '{base}': {mb.stderr.strip()}")
        else:
            merge_base = mb.stdout.strip()

    # 1. DISCOVERY_REVIEWS.md (match only the leading PR link of a review entry, not later citations)
    dr_path = root / "DISCOVERY_REVIEWS.md"
    if not dr_path.exists():
        errors.append("DISCOVERY_REVIEWS.md missing")
    else:
        dr_hits = []
        for ln in dr_path.read_text(encoding="utf-8").splitlines():
            if leading_review_pr(ln) == pr_num:
                dr_hits.append(ln)
        if len(dr_hits) != 1:
            errors.append(f"DISCOVERY_REVIEWS.md: expected 1 entry led by PR #{pr_num}, found {len(dr_hits)}")

    # 2. LOG.md (match PR column 4 only in Contributions table, require 8 columns & valid GFM table block;
    #    also validate any Open tracks row for this PR if present)
    t_pat = re.compile(rf"\bT-{pr_num}\b")
    log_path = root / "LOG.md"
    if not log_path.exists():
        errors.append("LOG.md missing")
    else:
        log_txt = log_path.read_text(encoding="utf-8")
        contrib_idx = log_txt.find("## Contributions")
        open_idx = log_txt.find("## Open tracks")
        if open_idx != -1 and contrib_idx != -1 and open_idx < contrib_idx:
            open_lines = log_txt[open_idx:contrib_idx].splitlines()
            for oidx, oln in enumerate(open_lines):
                if not oln.strip().startswith("|"):
                    continue
                ocols = split_markdown_row(oln)
                matched = (
                    (len(ocols) >= 1 and t_pat.search(ocols[0]))
                    or (len(ocols) >= 4 and pr_pat.search(ocols[3]))
                    or (len(ocols) != 4 and (t_pat.search(oln) or pr_pat.search(oln)))
                )
                if not matched:
                    continue
                if len(ocols) != 4:
                    errors.append(f"LOG.md: Open tracks row for PR #{pr_num} has {len(ocols)} columns (expected 4)")
                if not is_in_valid_gfm_table(open_lines, oidx, 4):
                    errors.append(f"LOG.md: Open tracks row for PR #{pr_num} is detached from the table (block has no 4-column GFM header/separator)")
        contrib_txt = log_txt[contrib_idx:] if contrib_idx != -1 else log_txt
        contrib_lines = contrib_txt.splitlines()
        log_rows = []
        for idx, ln in enumerate(contrib_lines):
            if not ln.strip().startswith("|"):
                continue
            cols = split_markdown_row(ln)
            if len(cols) >= 4 and pr_pat.search(cols[3]):
                log_rows.append((idx, cols))
        if len(log_rows) != 1:
            errors.append(f"LOG.md: expected 1 Contributions row with PR #{pr_num} in the PR column, found {len(log_rows)}")
        else:
            row_idx, row_cols = log_rows[0]
            if len(row_cols) != 8:
                errors.append(f"LOG.md: PR #{pr_num} row has {len(row_cols)} columns (expected 8)")
            if not is_in_valid_gfm_table(contrib_lines, row_idx, 8):
                errors.append(f"LOG.md: PR #{pr_num} row is detached from the table (block has no 8-column GFM header/separator)")

    # 3. SOURCES.md (match Owner and PR column 2 only inside ## Use log, require 4 columns & valid GFM table block)
    src_path = root / "SOURCES.md"
    if not src_path.exists():
        errors.append("SOURCES.md missing")
    else:
        src_txt = src_path.read_text(encoding="utf-8")
        ov_idx = src_txt.find("## Which recordings overlap")
        use_log_txt = src_txt[:ov_idx] if ov_idx != -1 else src_txt
        use_log_lines = use_log_txt.splitlines()
        src_rows = []
        for idx, ln in enumerate(use_log_lines):
            if not ln.strip().startswith("|"):
                continue
            cols = split_markdown_row(ln)
            if len(cols) >= 2 and pr_pat.search(cols[1]):
                src_rows.append((idx, cols))
        if len(src_rows) != 1:
            errors.append(f"SOURCES.md: expected 1 Use log row with PR #{pr_num} in Owner and PR column before '## Which recordings overlap', found {len(src_rows)}")
        else:
            row_idx, row_cols = src_rows[0]
            if len(row_cols) != 4:
                errors.append(f"SOURCES.md: PR #{pr_num} row has {len(row_cols)} columns (expected 4)")
            if not is_in_valid_gfm_table(use_log_lines, row_idx, 4):
                errors.append(f"SOURCES.md: PR #{pr_num} row is detached from the table (block has no 4-column GFM header/separator)")

    # 4. If base is supplied, check branch-changed non-ledger Markdown files for broken local links
    #    and validate every pipe row in any modified index table (failed, current, discoveries)
    index_table_cols = {
        "theories/failed/README.md": 3,
        "theories/current/README.md": 2,
        "discoveries/README.md": 4,
    }
    if merge_base:
        diff = run_git(root, ["diff", "--name-only", merge_base, "HEAD"])
        if diff.returncode != 0:
            errors.append(f"git diff against '{base}' failed: {diff.stderr.strip()}")
        else:
            changed_files = [ln.strip() for ln in diff.stdout.splitlines() if ln.strip()]
            for rel in changed_files:
                if rel in index_table_cols:
                    expected_cols = index_table_cols[rel]
                    flines = (root / rel).read_text(encoding="utf-8").splitlines()
                    fidx = 0
                    while fidx < len(flines):
                        if not flines[fidx].strip().startswith("|"):
                            fidx += 1
                            continue
                        b_start = fidx
                        while fidx < len(flines) and flines[fidx].strip().startswith("|"):
                            fidx += 1
                        b_end = fidx
                        has_valid_header = (
                            b_end - b_start >= 2
                            and len(split_markdown_row(flines[b_start])) == expected_cols
                            and is_gfm_separator(flines[b_start + 1], expected_cols)
                        )
                        if not has_valid_header:
                            for ridx in range(b_start, b_end):
                                cols = split_markdown_row(flines[ridx])
                                if len(cols) != expected_cols:
                                    errors.append(f"{rel}: line {ridx + 1} has {len(cols)} columns (expected {expected_cols})")
                                errors.append(f"{rel}: line {ridx + 1} row is detached from the table (block has no {expected_cols}-column GFM header/separator)")
                        else:
                            for ridx in range(b_start + 2, b_end):
                                cols = split_markdown_row(flines[ridx])
                                if len(cols) != expected_cols:
                                    errors.append(f"{rel}: line {ridx + 1} has {len(cols)} columns (expected {expected_cols})")
                if rel in SHARED_LEDGERS or not rel.endswith(".md"):
                    continue
                md_path = root / rel
                if not md_path.exists():
                    continue
                for target in extract_markdown_targets(md_path.read_text(encoding="utf-8")):
                    if target.startswith(("http://", "https://", "mailto:")):
                        continue
                    resolved = (md_path.parent / target).resolve()
                    if not resolved.is_relative_to(root) or not resolved.exists():
                        errors.append(f"{rel}: broken relative link '{target}'")

    if errors:
        for err in errors:
            print(f"AUDIT FAIL: {err}", file=sys.stderr)
        return 1
    if base:
        print(f"AUDIT PASS: PR #{pr_num} ledger entries, column counts, placement, and local links OK.")
    else:
        print(f"AUDIT PASS: PR #{pr_num} ledger entries, column counts, and placement OK (local link scan skipped; pass --base to enable).")
    return 0


def _scan_table_lines(label: str, lines: list[str], expected_cols: int, line_offset: int = 0) -> tuple[int, list[str]]:
    """Validate every pipe block and data row in lines against expected_cols."""
    errors: list[str] = []
    data_rows = 0
    valid_tables = 0
    idx = 0
    while idx < len(lines):
        if not lines[idx].strip().startswith("|"):
            idx += 1
            continue
        b_start = idx
        while idx < len(lines) and lines[idx].strip().startswith("|"):
            idx += 1
        b_end = idx
        has_hdr = (
            b_end - b_start >= 2
            and len(split_markdown_row(lines[b_start])) == expected_cols
            and is_gfm_separator(lines[b_start + 1], expected_cols)
        )
        if not has_hdr:
            for ridx in range(b_start, b_end):
                cols = split_markdown_row(lines[ridx])
                if len(cols) != expected_cols:
                    errors.append(f"{label}: line {line_offset + ridx + 1} has {len(cols)} columns (expected {expected_cols})")
                errors.append(
                    f"{label}: line {line_offset + ridx + 1} row is detached from the table "
                    f"(block has no {expected_cols}-column GFM header/separator)"
                )
        else:
            valid_tables += 1
            for ridx in range(b_start + 2, b_end):
                data_rows += 1
                cols = split_markdown_row(lines[ridx])
                if len(cols) != expected_cols:
                    errors.append(f"{label}: line {line_offset + ridx + 1} has {len(cols)} columns (expected {expected_cols})")
    if valid_tables == 0:
        errors.append(f"{label}: no valid {expected_cols}-column GFM table (header + separator) found")
    return data_rows, errors


def cmd_check_tables(root: Path, only: str | None = None) -> int:
    """Read-only repo-wide GFM table audit across all 5 shared ledger and index files."""
    checks: list[tuple[str, str, int]] = [
        ("discoveries/README.md", "full", 4),
        ("theories/current/README.md", "full", 2),
        ("theories/failed/README.md", "full", 3),
        ("LOG.md", "open_tracks", 4),
        ("LOG.md", "contributions", 8),
        ("SOURCES.md", "use_log", 4),
    ]
    selected = [c for c in checks if not only or only in c[0] or only in c[1]]
    if not selected:
        print(f"TABLES FAIL: no shared tables match --only {only!r}", file=sys.stderr)
        return 2

    errors: list[str] = []
    total_rows = 0
    for rel, section, exp_cols in selected:
        p = root / rel
        if not p.exists():
            errors.append(f"{rel}: file missing")
            continue
        txt = p.read_text(encoding="utf-8")
        all_lines = txt.splitlines()
        if section == "full":
            n_rows, errs = _scan_table_lines(rel, all_lines, exp_cols, 0)
        elif section == "open_tracks":
            oi = next((i for i, ln in enumerate(all_lines) if ln.startswith("## Open tracks")), None)
            li = next((i for i, ln in enumerate(all_lines) if ln.startswith("## Launch") or ln.startswith("## Contributions")), len(all_lines))
            if oi is None:
                errors.append("LOG.md: missing '## Open tracks' heading")
                continue
            n_rows, errs = _scan_table_lines("LOG.md (Open tracks)", all_lines[oi:li], exp_cols, oi)
        elif section == "contributions":
            ci = next((i for i, ln in enumerate(all_lines) if ln.startswith("## Contributions")), None)
            if ci is None:
                errors.append("LOG.md: missing '## Contributions' heading")
                continue
            n_rows, errs = _scan_table_lines("LOG.md (Contributions)", all_lines[ci:], exp_cols, ci)
        elif section == "use_log":
            ov = next((i for i, ln in enumerate(all_lines) if ln.startswith("## Which recordings overlap")), len(all_lines))
            n_rows, errs = _scan_table_lines("SOURCES.md (Use log)", all_lines[:ov], exp_cols, 0)
        else:
            continue
        total_rows += n_rows
        errors.extend(errs)

    if errors:
        for err in errors:
            print(f"TABLES FAIL: {err}", file=sys.stderr)
        return 1
    print(f"TABLES PASS: {len(selected)} shared table(s) ({total_rows} data rows) valid and contiguous.")
    return 0


def entry_key(rel: str, line: str) -> str | None:
    """Return the PR, track, source, linked page or section heading a shared-ledger line is filed under, or None."""
    if rel == "DISCOVERY_REVIEWS.md":
        pr = leading_review_pr(line)
        return f"PR #{pr}" if pr else None
    cells = split_markdown_row(line)
    pr_col = {"LOG.md": 3, "SOURCES.md": 1}.get(rel)
    if rel == "LOG.md" and len(cells) == 4:
        pr_col = None  # An Open tracks row is filed under its track.
    if pr_col is not None and len(cells) > pr_col:
        m = ANY_PR_REF_RE.search(cells[pr_col])
        return f"PR #{next(filter(None, m.groups()))}" if m else None
    heading = line.startswith("## ")
    if heading or cells:
        source = heading and rel == "SOURCES.md"
        m = re.search(r"\bS\d\w*" if source else r"\bT-\d+\b", line if heading else cells[0])
        if m:
            return m.group()
    if cells and (m := INLINE_LINK_RE.search(cells[0])):
        return m.group(1)
    return line.strip() if heading else None


def lines_under_headings(text: str) -> list[tuple[tuple[str, ...], str]]:
    """Return each non-blank line with its heading path; level 1 is ignored because shell comments look like it."""
    path: tuple[str, ...] = ()
    found = []
    for line in filter(str.strip, text.split("\n")):
        if re.match(r"#{2,6} ", line):
            path = (*(h for h in path if h.index(" ") < line.index(" ")), line)
        found.append((path, line))
    return found


def join_additions(first: list[str], second: list[str]) -> list[str]:
    """Put second after first, but rows of the table above before anything first puts below that table."""
    while first and not first[-1].strip():
        first = first[:-1]
    one_list = all(map(str.strip, first)) and all(lines and LIST_ITEM.match(lines[0]) for lines in (first, second))
    while second and not second[0].strip():
        second = second[1:]
    if not second:
        return first + [""]
    indents = [len(ln) - len(ln.lstrip()) for ln in (second[0], *filter(str.strip, first))]
    if indents[0] > min(indents):
        raise ValueError(f"combining would part {second[0].strip()[:80]!r} from the list item it belongs to")
    own_header = len(second) > 1 and is_gfm_separator(second[1], len(split_markdown_row(second[0])))
    if not second[0].startswith("|") or own_header:
        return first + [""] * (not one_list) + second
    a, b = (len(list(itertools.takewhile(lambda ln: ln.startswith("|"), lines))) for lines in (first, second))
    if a and len(split_markdown_row(first[a - 1])) != len(split_markdown_row(second[0])):
        raise ValueError("combining would join table rows of different widths")
    return first[:a] + second[:b] + (join_additions(first[a:], second[b:]) if first[a:] else second[b:])


def fold_blocks(text: str) -> str:
    """Write each paragraph, list item and fenced block as one line with the blank lines above it.

    A merge then takes or refuses it whole, and never pairs two unrelated blank lines.
    """
    if FOLD in text:
        raise ValueError("the file holds a unit separator character")
    blocks: list[str] = []
    fence, open_block = "", False
    for line in text.removesuffix("\n").split("\n"):
        mark = re.match(r"\s*(`{3,}|~{3,})", line)
        if fence:
            blocks[-1] += FOLD + line
            if mark and mark[1].startswith(fence) and line.strip() == mark[1]:
                fence, open_block = "", False
            continue
        alone = not line.strip() or line.startswith(("|", "#"))
        same_block = open_block and not alone and not mark and not LIST_ITEM.match(line)
        if same_block or (blocks and not blocks[-1].strip()):
            blocks[-1] += FOLD + line
        else:
            blocks.append(line)
        fence, open_block = mark[1] if mark else "", not alone
    return "\n".join(blocks) + "\n"


def unfold(blocks: list[str]) -> list[str]:
    """Return the lines of folded blocks."""
    return [line for block in blocks for line in block.split(FOLD)]


def looks_edited(old: str, new: str) -> bool:
    """Tell whether new may be an edit of old: a row with the same first two cells, or more than half the words in common."""
    cells = split_markdown_row(old)[:2]
    if cells and cells == split_markdown_row(new)[:2]:
        return True
    return SequenceMatcher(None, re.findall(r"\w+", old), re.findall(r"\w+", new), autojunk=False).ratio() > 0.5


def follow_lines(old: list[str], new: list[str]) -> tuple[list[str | None], list[list[str]]]:
    """Return what new made of each old block (None if it is gone), and what new put before each and at the end."""
    kept: list[str | None] = [None] * len(old)
    added: list[list[str]] = [[] for _ in range(len(old) + 1)]
    for op, a, b, c, d in SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if op == "equal":
            kept[a:b] = new[c:d]
            continue
        for line in new[c:d]:
            # An edited block keeps its place. If it is not recognised, it counts as one removed and one added.
            i = next((i for i in range(a, b) if looks_edited(old[i], line)), None)
            if i is None:
                added[a].append(line)
            else:
                kept[i] = line
                a = i + 1
    return kept, added


def merge_lines(main: list[str], old: list[str], branch: list[str], edits: bool) -> list[str]:
    """Merge a conflicting region block by block, main's additions first; raise ValueError if a side touched an old block.

    With edits, a block that only one side changed is taken as that side left it. A removal is refused all the same.
    """
    (main_kept, main_added), (branch_kept, branch_added) = follow_lines(old, main), follow_lines(old, branch)
    merged: list[str] = []
    for i in range(len(old) + 1):
        first, second = unfold(main_added[i]), unfold(branch_added[i])
        if any(map(str.strip, first)) and any(map(str.strip, second)) and first != second:
            merged += join_additions(first, second)
        else:
            merged += first if any(map(str.strip, first)) else second or first
        if i < len(old):
            sides = {main_kept[i], branch_kept[i]}
            text = old[i].strip().split(FOLD)[0][:80]
            if text and not edits and sides != {old[i]}:
                raise ValueError(f"a side changed or removed existing lines, starting at: {text!r}")
            if len(sides - {old[i]}) > 1:
                raise ValueError(f"both sides changed or removed the same text: {text!r}")
            if text and sides == {old[i], None}:
                raise ValueError(f"{'the branch' if main_kept[i] else 'main'} removed or rewrote {text!r}")
            block = next(iter(sides - {old[i]}), old[i])
            if block is not None:
                merged += unfold([block])
    return merged


def rows_in_groups(text: str) -> set[tuple[str, str]]:
    """Return each table row whose first cell is empty, with the last first cell above it that is not."""
    group = ""
    found = set()
    for line in text.split("\n"):
        cells = split_markdown_row(line)
        group = (cells[0] or group) if cells else ""
        if cells and not cells[0]:
            found.add((group, line))
    return found


def rows_off_width(text: str) -> Counter[str]:
    """Count the table rows that have more or fewer cells than the first row of their table."""
    off: Counter[str] = Counter()
    width = 0
    for line in text.split("\n"):
        cells = len(split_markdown_row(line))
        width = cells and (width or cells)
        off[line] += cells != width
    return +off


def split_conflicts(base: str, main: str, branch: str) -> list[str | list[list[str]]]:
    """Merge with git and return the lines, with each conflict as [main's lines, the lines replaced, the branch's lines]."""
    # One more than the longest run that starts a line, so no line can look like a marker.
    size = 1 + max(len(m.group()) for t in (base, main, branch, "=======") for m in re.finditer(r"^(.)\1*", t, re.MULTILINE))
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in (("base", base), ("main", main), ("branch", branch)):
            (Path(tmp) / name).write_bytes(text.encode("utf-8"))
        res = subprocess.run(
            ["git", "merge-file", "-p", "--diff3", f"--marker-size={size}", "main", "base", "branch"],
            cwd=tmp, capture_output=True, check=False,
        )
    if not 0 <= res.returncode <= 127:
        raise ValueError(f"git merge-file failed: {res.stderr.decode().strip()}")
    parts: list[str | list[list[str]]] = []
    hunk: list[list[str]] = []
    for line in res.stdout.decode("utf-8").split("\n"):
        if not line.startswith(tuple(mark * size for mark in "<|=>")):
            (hunk[-1] if hunk else parts).append(line)
        elif line[0] != "<|=>"[len(hunk)]:
            raise ValueError("conflict markers out of order")
        elif line[0] != ">":
            hunk.append([])
        else:
            parts.append(hunk)
            hunk = []
    if hunk:
        raise ValueError("unfinished conflict section")
    return parts


def combine_changes(rel: str, base: str, main: str, branch: str, edits: bool = False) -> str:
    """Three-way merge keeping main's added lines, then the branch's; raise ValueError on any other conflict.

    With edits, a PR author's option, it covers every page and also takes over what only one side changed.
    """
    if rel not in SHARED_LEDGERS and not edits:
        raise ValueError("not a shared ledger")
    base, main, branch = (t if not t or t.endswith("\n") else t + "\n" for t in (base, main, branch))
    if rel in SHARED_LEDGERS:
        try:
            return combine_texts(rel, base, main, branch, whole_blocks=False)
        except ValueError:
            pass  # Git may have paired unrelated lines of two additions. Compare whole paragraphs and code blocks instead.
    return combine_texts(rel, base, main, branch, whole_blocks=True, edits=edits)


def combine_texts(rel: str, base: str, main: str, branch: str, whole_blocks: bool, edits: bool = False) -> str:
    """Merge line by line or block by block, where only additions can conflict unless edits is set. Then check the result."""
    merged: list[str] = []
    conflicting: set[str] = set()
    for part in split_conflicts(*(fold_blocks(t) if whole_blocks else t for t in (base, main, branch))):
        if isinstance(part, str):
            merged += unfold([part])
            continue
        first, replaced, second = part
        changed = [ln for ln in replaced if ln.strip()]
        if changed and not whole_blocks:
            raise ValueError(f"a side changed or removed existing lines, starting at: {changed[0][:80]!r}")
        merged += merge_lines(first, replaced, second, edits) if changed else join_additions(unfold(first), unfold(second))
        conflicting.update(unfold(first + second))
    text = "\n".join(merged)
    counts = [Counter(filter(str.strip, t.split("\n"))) for t in (base, main, branch, text)]
    for line in set().union(*counts):
        old, ours, theirs, now = (count[line] for count in counts)
        if now != ours + theirs - old and not now == ours == theirs:
            raise ValueError(f"combining would lose or repeat {line[:80]!r}")
    if rel not in SHARED_LEDGERS:
        # Ledger entries are told apart below by their track or PR. In a page, the same new text on both sides is one text.
        blocks = [Counter(b.strip() for b in fold_blocks(t).split("\n")) for t in (base, main, branch, text)]
        for block in filter(re.compile(r"\w").search, blocks[3]):
            old, ours, theirs, now = (count[block] for count in blocks)
            if old < min(ours, theirs) and now > max(ours, theirs):
                raise ValueError(f"both sides added {block.split(FOLD)[0][:80]!r}")
    base_lines = Counter(base.split("\n"))
    main_keys, branch_keys, text_keys = (
        Counter(entry_key(rel, ln) for ln in (Counter(t.split("\n")) - base_lines).elements())
        for t in (main, branch, text)
    )
    doubled = sorted(k for k, n in text_keys.items() if k and n > max(main_keys[k], branch_keys[k]))
    if doubled:
        raise ValueError(f"both sides added or edited the entry for {', '.join(doubled)}")
    sides = set(lines_under_headings(main) + lines_under_headings(branch))
    for path, line in lines_under_headings(text):
        # Headings from outside the conflicts are ignored: a side may have renamed one or put one above a whole table.
        if (path, line) not in sides and not conflicting.isdisjoint(path):
            raise ValueError(f"combining would move {line[:80]!r} under {' > '.join(path)[:80]!r}")
    for group, line in sorted(rows_in_groups(text) - rows_in_groups(main) - rows_in_groups(branch)):
        raise ValueError(f"combining would move the row {line[:80]!r} into the group {group[:80]!r}")
    for line in rows_off_width(text) - rows_off_width(main) - rows_off_width(branch):
        raise ValueError(f"combining would leave the row {line[:80]!r} with too many or too few cells")
    return text


def index_entries(root: Path) -> set[tuple[str, str]]:
    """Return every path in the git index with its mode, object and stage."""
    listed = run_git(root, ["ls-files", "-s", "-z"])
    if listed.returncode != 0:
        raise OSError(listed.stderr.strip())
    return {(entry.split("\t", 1)[1], entry.split("\t", 1)[0]) for entry in listed.stdout.split("\0")[:-1]}


def cmd_resolve(root: Path, into_main: bool, edits: bool = False) -> int:
    """Combine and stage both sides' additions in every conflicted file, or change nothing; then check all tables."""
    if into_main and edits:
        print("RESOLVE REFUSED: --edits is for merging main into a PR branch; a merge into main combines added ledger lines only", file=sys.stderr)
        return 1
    if run_git(root, ["rev-parse", "-q", "--verify", "MERGE_HEAD"]).returncode != 0:
        print("RESOLVE REFUSED: no merge in progress", file=sys.stderr)
        return 1
    stages: dict[str, dict[str, str]] = {}
    irregular: set[str] = set()
    for entry in run_git(root, ["ls-files", "-u", "-z"]).stdout.split("\0")[:-1]:
        meta, rel = entry.split("\t", 1)
        mode, oid, stage = meta.split()
        stages.setdefault(rel, {})[stage] = oid
        path = root / rel
        if not mode.startswith("100") or path.resolve() != path or not path.is_file():
            irregular.add(rel)

    errors: list[str] = []
    resolved: dict[str, str] = {}
    for rel, oids in stages.items():
        if rel not in SHARED_LEDGERS and not (edits and rel.endswith(".md")):
            errors.append(f"{rel}: not a shared ledger")
        elif len(oids) != 3:
            errors.append(f"{rel}: added or deleted on one side")
        elif rel in irregular:
            errors.append(f"{rel}: not a regular file, or in a linked folder")
        else:
            base, main, branch = (
                subprocess.run(
                    ["git", "-C", str(root), "cat-file", "blob", oids[s]], capture_output=True, check=True
                ).stdout.decode("utf-8")
                for s in ("123" if into_main else "132")
            )
            try:
                resolved[rel] = combine_changes(rel, base, main, branch, edits)
            except ValueError as exc:
                errors.append(f"{rel}: {exc}")
    if errors:
        for err in errors:
            print(f"RESOLVE REFUSED: {err}", file=sys.stderr)
        return 1

    before: dict[Path, bytes] = {}
    try:
        index = root / run_git(root, ["rev-parse", "--git-path", "index"]).stdout.rstrip("\n")
        for path in (index, *(root / rel for rel in resolved)):
            before[path] = path.read_bytes()
        entries = index_entries(root)
        for rel, text in resolved.items():
            (root / rel).write_bytes(text.encode("utf-8"))
        # Without the option git reads a name such as [ab].md as a pattern and stages a.md too.
        add = run_git(root, ["--literal-pathspecs", "add", "--", *resolved])
        if add.returncode != 0:
            raise OSError(add.stderr.strip())
        others = {rel for rel, _ in index_entries(root) ^ entries} ^ resolved.keys()
        if others:
            raise OSError(f"staging did not change just the resolved files, see these other paths: {', '.join(sorted(others))}")
    except OSError as exc:
        for path, data in before.items():
            if path.read_bytes() != data:
                path.write_bytes(data)
        print(f"ERROR: nothing resolved, files restored: {exc}", file=sys.stderr)
        return 2
    for rel in resolved:
        print(f"RESOLVED, read it before you commit: {rel}" if edits else f"RESOLVED: {rel}")
    return cmd_check_tables(root)


def main() -> int:
    parser = argparse.ArgumentParser(description="Per-PR ledger fragment pilot, PR audit, conflict preflight and conflict resolver.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--records-dir", type=Path, default=None)
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="Validate per-PR ledger/index fragments.")

    p_build = sub.add_parser("build", help="Compile per-PR fragments into combined ledgers and indexes.")
    p_build.add_argument("--check", action="store_true", help="Exit nonzero if compiled files are out of sync.")

    p_pre = sub.add_parser("preflight", help="Simulate merging base into head without touching working tree.")
    p_pre.add_argument("--base", default="main")
    p_pre.add_argument("--head", default="HEAD")
    p_pre.add_argument("--prior-head", default=None, help="Verify branch non-ledger files are byte-identical to this ref.")

    p_aud = sub.add_parser("audit", help="Read-only PR hygiene check for ledger rows, column counts, placement, and local links.")
    p_aud.add_argument("--pr", type=int, required=True, help="Pull request number to audit.")
    p_aud.add_argument("--base", default=None, help="Optional base ref to check branch Markdown links and index tables.")

    p_tbl = sub.add_parser("check-tables", help="Read-only repo-wide GFM table audit across all 5 shared ledger/index files.")
    p_tbl.add_argument("--only", default=None, help="Optional substring filter on filename or section name.")

    p_res = sub.add_parser("resolve", help="During a conflicted merge, combine and stage both sides' added ledger lines; never commits.")
    p_res.add_argument("--into-main", action="store_true", help="The merge brings a PR into main, not main into a PR branch.")
    p_res.add_argument("--edits", action="store_true", help="For a PR's author merging main: in every Markdown file, also take over what only one side changed.")

    args = parser.parse_args()
    root = args.root.resolve()
    records_dir = (args.records_dir or (root / "records")).resolve()

    if args.cmd == "validate":
        return cmd_validate(root, records_dir)
    if args.cmd == "build":
        return cmd_build(root, records_dir, check_only=args.check)
    if args.cmd == "preflight":
        return cmd_preflight(root, args.base, args.head, args.prior_head)
    if args.cmd == "audit":
        return cmd_audit(root, args.pr, args.base)
    if args.cmd == "check-tables":
        return cmd_check_tables(root, args.only)
    if args.cmd == "resolve":
        return cmd_resolve(root, args.into_main, args.edits)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
