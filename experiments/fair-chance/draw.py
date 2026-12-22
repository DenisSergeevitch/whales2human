"""Draw the pages for the fair-chance audit. Opens a page only to list its source links.

python3 -s -E draw.py          print the draw
python3 -s -E draw.py --write  also write sample.csv
"""
import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from failure_map import pages  # noqa: E402

SEED = 20261222
# Pages about our own tests, named by the failure map or #970 and needed for the search.
EXCLUDED = {"thirty-checks.md", "positive-control.md", "listener-power.md"}
NORWAY = {"S95T", "S101B", "S101T", "S148M", "S160W", "S164F"}
# stratum: (pages to code, of which also coded by the blind second reader)
TAKE = {"dominica-calls": (22, 7), "dominica-movement": (11, 4), "norway": (10, 4),
        "other": (7, 3), "pacific": (5, 3), "none": (5, 3)}


def stratum(sources):
    """First match wins, so a page has one stratum even when it links several sources."""
    s = set(sources.split())
    if s & NORWAY:
        return "norway"
    if s & {"S02", "S03"}:
        return "pacific"
    if "S06" in s:
        return "dominica-movement"
    if s & {"S01", "S04", "S19A"}:
        return "dominica-calls"
    return "other" if s else "none"


def draw():
    frame = {name: [] for name in TAKE}
    for row in pages():
        if row["page"] not in EXCLUDED:
            frame[stratum(row["sources"])].append(row["page"])
    rng, rows = random.Random(SEED), []
    for name, (n, second) in TAKE.items():
        order = rng.sample(sorted(frame[name]), n + 1)
        for i, page in enumerate(order):
            use = "pilot" if i == n else "both" if i < second else "first"
            rows.append(dict(page=page, stratum=name, stratum_pages=len(frame[name]), use=use))
    return rows


if __name__ == "__main__":
    rows = draw()
    for r in rows:
        print(*r.values())
    if "--write" in sys.argv:
        with open(HERE / "sample.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
