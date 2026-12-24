#!/usr/bin/env python3
"""Count the tests this repository has run and compare the positives with chance.

Reads only files inside the repository: the contributions table in LOG.md and the
row-by-row classification in experiments/selection-audit-rows.csv. Prints the
counts the frozen plan asks for and the full table of rows marked uncertain.

Plan: experiments/selection-audit-plan.md
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import re
import sys
from collections import Counter

SCORED = ("positive", "negative", "abstained")
CLASSES = SCORED + ("reproduction", "correction", "unscorable")
DEFAULT_ALPHA = 0.05
SELF_PR = "955"  # this audit does not count its own contributions row


def strip_links(text: str) -> str:
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text).replace("**", "")


def read_log_rows(path: pathlib.Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    if "## Contributions" not in text:
        sys.exit(f"{path}: no '## Contributions' section")
    rows = []
    for line in text.split("## Contributions", 1)[1].splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8 or cells[0] == "Date" or set(cells[0]) <= set("- "):
            continue
        pr = re.search(r"/pull/(\d+)", cells[3])
        rows.append(
            {
                "idx": len(rows),
                "id": strip_links(cells[1]),
                "owner": cells[2],
                "pr": pr.group(1) if pr else "none",
                "verdict": strip_links(cells[6]),
            }
        )
    return rows


def read_classification(path: pathlib.Path) -> dict[int, dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return {int(r["idx"]): r for r in csv.DictReader(handle)}


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--log", default="LOG.md", help="path to LOG.md")
    parser.add_argument(
        "--classification",
        default="experiments/selection-audit-rows.csv",
        help="path to the row-by-row classification",
    )
    parser.add_argument(
        "--include-self",
        action="store_true",
        help=f"also count PR #{SELF_PR}, this audit's own log row (excluded by default)",
    )
    parser.add_argument(
        "--alpha",
        type=float,
        default=DEFAULT_ALPHA,
        help=f"threshold assumed where a row states none (default {DEFAULT_ALPHA})",
    )
    args = parser.parse_args()

    rows = read_log_rows(pathlib.Path(args.log))
    if not args.include_self:
        self_rows = [r for r in rows if r["pr"] == SELF_PR]
        rows = [r for r in rows if r["pr"] != SELF_PR]
        if self_rows:
            print(f"excluded this audit's own row(s): {[r['idx'] for r in self_rows]} (PR #{SELF_PR})")
    classes = read_classification(pathlib.Path(args.classification))

    missing = [r["idx"] for r in rows if r["idx"] not in classes]
    if missing:
        sys.exit(f"unclassified log rows: {missing}")
    extra = sorted(set(classes) - {r["idx"] for r in rows})
    if extra:
        sys.exit(f"classification rows with no log row: {extra}")
    for idx, rec in classes.items():
        if rec["class"] not in CLASSES:
            sys.exit(f"row {idx}: unknown class {rec['class']!r}")
        if rec["pr"] != rows[idx]["pr"]:
            sys.exit(f"row {idx}: PR {rec['pr']} does not match log PR {rows[idx]['pr']}")

    counts = Counter(classes[r["idx"]]["class"] for r in rows)
    print(f"log rows parsed: {len(rows)}")
    prs = {r["pr"] for r in rows}
    no_pr = sum(1 for r in rows if r["pr"] == "none")
    print(f"distinct PRs:    {len(prs - {'none'})} (+{no_pr} row(s) with no PR link)")
    print()
    for name in CLASSES:
        print(f"  {name:<13} {counts[name]:4d}")
    print()

    scored = [r for r in rows if classes[r["idx"]]["class"] in SCORED]
    # One PR contributes at most one scored test. Keep its first scored row.
    seen, collapsed, dropped = set(), [], []
    for row in scored:
        if row["pr"] in seen and row["pr"] != "none":
            dropped.append(row)
            continue
        seen.add(row["pr"])
        collapsed.append(row)

    positives = [r for r in collapsed if classes[r["idx"]]["class"] == "positive"]
    abstained = [r for r in collapsed if classes[r["idx"]]["class"] == "abstained"]

    stated = [
        (r, float(classes[r["idx"]]["alpha"]))
        for r in collapsed
        if classes[r["idx"]]["alpha"]
    ]
    assumed = [r for r in collapsed if not classes[r["idx"]]["alpha"]]
    expected = sum(a for _, a in stated) + args.alpha * len(assumed)
    expected_stated_only = sum(a for _, a in stated)

    p, e = len(positives), expected
    print(f"scored tests (rows):        {len(scored)}")
    print(f"scored tests (PRs, primary): {len(collapsed)}  [{len(dropped)} extra rows collapsed]")
    print(f"rows stating a threshold:    {len(stated)}; assumed {args.alpha}: {len(assumed)}")
    print()
    print(f"P, positive verdicts:        {p}")
    print(f"E, illustrative (see note):  {e:.2f}")
    print(f"P / E:                       {p / e:.3f}" if e else "P / E: undefined")
    print(f"E using stated thresholds only: {expected_stated_only:.2f}")
    print("note, after review: E is the assumed 0.05 times the number of scored tests. The rows")
    print("state pass bars in their own units, not significance levels, so E is an illustration")
    print("of scale and not a count expected by chance. See selection_audit_review.py.")
    print()
    if e and p >= 2 * e:
        reading = "H-signal: not explained by the number of attempts"
    elif e and p > 0.5 * e:
        reading = "H-selection is sufficient: correct for multiplicity before reading the table"
    else:
        reading = "H-abstention: the tests are not resolving in either direction"
    print(f"reading (per the frozen plan): {reading}")
    print()
    print(
        f"abstention rate: {len(abstained)}/{len(collapsed)} = "
        f"{len(abstained) / len(collapsed):.1%} of scored tests"
    )
    print()

    print("positive verdicts, in full:")
    for row in positives:
        print(f"  row {row['idx']:3d}  {row['id']}  (PR #{row['pr']}, {row['owner']})")
        print(f"        {row['verdict']}")
    print()

    uncertain = [r for r in rows if classes[r["idx"]].get("uncertain", "").strip() == "yes"]
    print(f"rows marked uncertain, in full ({len(uncertain)}):")
    for row in uncertain:
        rec = classes[row["idx"]]
        print(f"  row {row['idx']:3d}  class={rec['class']:<12} {row['id']}")
        print(f"        basis: {rec['basis']}")
        print(f"        verdict: {row['verdict']}")
    if not uncertain:
        print("  none")
    print()

    disagreed = [r for r in rows if classes[r["idx"]].get("second_pass", "").strip()
                 and classes[r["idx"]]["second_pass"] != classes[r["idx"]]["class"]]
    if any(classes[r["idx"]].get("second_pass", "").strip() for r in rows):
        rate = len(disagreed) / len(rows)
        print(f"independent re-read disagreed on {len(disagreed)}/{len(rows)} = {rate:.1%}")
        print(f"the plan abstains above 10%: {'ABSTAIN' if rate > 0.10 else 'within bound'}")
        for row in disagreed:
            rec = classes[row["idx"]]
            print(f"  row {row['idx']:3d}  first={rec['class']:<12} second={rec['second_pass']:<12} {row['id']}")

        # Both passes' counts, reported as data. The plan's criterion has already
        # decided whether a verdict may be claimed; this does not revisit it.
        print()
        print("counts under each pass (reported, not a verdict):")
        for label, key in (("first pass ", "class"), ("second pass", "second_pass")):
            seen2, coll2 = set(), []
            for row in rows:
                cls = classes[row["idx"]][key]
                if cls not in SCORED:
                    continue
                if row["pr"] in seen2 and row["pr"] != "none":
                    continue
                seen2.add(row["pr"])
                coll2.append((row, cls))
            pos = sum(1 for _, c in coll2 if c == "positive")
            abst = sum(1 for _, c in coll2 if c == "abstained")
            exp = args.alpha * len(coll2)
            print(f"  {label}: scored {len(coll2):3d}  P {pos}  E {exp:.2f}  P/E {pos / exp:.3f}"
                  f"  abstention {abst / len(coll2):.1%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
