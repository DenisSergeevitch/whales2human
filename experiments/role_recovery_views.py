"""T-1262. Replay the review's cross-tag check on the original role forecasts."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

# With -I, load the scorer beside this file, regardless of the working directory.
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import role_recovery as study


def choose(rows, gaps, reverse=False):
    """Match X only against already retained starts. Never rebuild earlier history."""
    seen = defaultdict(list)
    removed = {}
    # windows() supplies ascending tags. A stable sort keeps REC and time order within each.
    priority = sorted(rows, key=lambda w: w.tag, reverse=True) if reverse else rows
    for w in priority:
        i = w.x.row
        group = seen[w.day, w.x.count]
        peers = [j for tag, j in group if tag != w.tag and
                 all(abs(a - b) < Decimal(".002") for a, b in zip(gaps[i], gaps[j], strict=True))]
        if peers:
            removed[i] = peers
        else:
            group.append((w.tag, i))
    return removed


def report_matches(label, removed, windows, gaps):
    """Local source row locators. Each side uses its own tag clock."""
    for i, peers in removed.items():
        for j in peers:
            delta = max(abs(a - b) for a, b in zip(gaps[i], gaps[j], strict=True))
            print("match", label, i, j, "max_gap_delta_ms", delta * 1000)
            for k in (i, j):
                w = windows[k]
                print("view", k, w.day, w.tag, w.rec, "start_s", w.x.start,
                      "pause_ms", f"{1000 * (w.x.start - w.a.end):.4f}", "known_B", int(bool(w.b)))


def main(path, matches, shifts=False):
    rows, _ = study.windows(path, False)  # checks the three pinned inputs
    windows = {w.x.row: w for w in rows}
    # Read decimal intervals from the source to enforce the strict 2 ms limit.
    with path.open(encoding="utf-8-sig", newline="") as stream:
        gaps = {i: tuple(Decimal(r[f"ICI{k}"]) for k in range(1, windows[i].x.count))
                for i, r in enumerate(csv.DictReader(stream), 2) if i in windows}
    with (study.EXT / "retag_context.csv").open(newline="") as stream:
        flagged = {int(c["row"]) for c in csv.DictReader(stream) if c["view_risk"] == "1"}

    later = [w for w in rows if w.b and w.x.start > w.a.end + .25]
    samples = [("arrival", rows, False), ("advance", later, True)]
    for task, sample, advance in samples:
        print("all-source view_risk", task, sum(w.x.row in flagged for w in sample))
        study.score(sample, "original_" + task, advance=advance)

    for order in ("first", "last"):
        # Reverse only the priority for matching. Preserve the order for rotations.
        removed = choose(rows, gaps, reverse=(order == "last"))
        print(order, "removed by number of matching retained views",
              dict(sorted(Counter(map(len, removed.values())).items())))
        if matches:
            report_matches(order, removed, windows, gaps)
        for task, sample, advance in samples:
            ids = {w.x.row for w in sample}
            lost = ids.intersection(removed)
            kept = [w for w in sample if w.x.row not in lost]
            if not lost <= flagged:
                raise ValueError("Match outside the repository's candidate flags")
            print(order, task, "excluded", len(lost), "including repeats",
                  sum(w.repeat and w.x.row in lost for w in sample),
                  "without eligible retained peer", sum(ids.isdisjoint(removed[i]) for i in lost))
            study.score(kept, order + "_" + task, advance=advance, full=True, show_shifts=shifts)

        # A retained view can be ineligible at 250 ms. Match only within that sample.
        advance_only = choose(later, gaps, reverse=(order == "last"))
        if matches:
            report_matches(order + "_advance_only", advance_only, windows, gaps)
        eligible = [w for w in later if w.x.row not in advance_only]
        study.score(eligible, order + "_advance_only", advance=True, full=True, show_shifts=shifts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("--matches", action="store_true", help="print local row pairs and timing checks")
    parser.add_argument("--shifts", action="store_true", help="print each shift gain for independent replay")
    args = parser.parse_args()
    main(args.retagged, args.matches, args.shifts)
