"""Create shuffled review jobs. Only a fully checked minute may count as empty."""
import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows, *, newline="\r\n"):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("x", newline="", encoding="utf-8") as stream:
        w = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator=newline)
        w.writeheader()
        w.writerows(rows)


def group_summary(pairs):
    return dict(complete=len(pairs), first=sum(a for a, b in pairs),
                second=sum(b for a, b in pairs), both=sum(a and b for a, b in pairs),
                neither=sum(not a and not b for a, b in pairs))


def ratings(layout, labels):
    """Validate complete ID coverage, statuses and central-minute arrivals."""
    valid_ids = {r["clip_id"] for r in layout}
    if len(valid_ids) != len(layout):
        raise ValueError("Duplicate key")
    keyed = {r["clip_id"]: r for r in labels}
    if len(keyed) != len(labels) or set(keyed) != valid_ids:
        raise ValueError("The form must retain all original IDs exactly once")
    for job in layout:
        cid = job["clip_id"]
        row = keyed[cid]
        status = row["status"].strip()
        if status not in {"COMPLETE", "PENDING", "UNCLEAR", "NO_AUDIO"}:
            raise ValueError(f"{cid}: invalid status")
        if status != "COMPLETE":
            if row["fifths_s"].strip():
                raise ValueError(f"{cid}: record marks only for COMPLETE clips")
            yield job, status, []
            continue
        points = [D(x) for x in row["fifths_s"].split()]
        if any(not x.is_finite() or not D(5) <= x < D(65) for x in points):
            raise ValueError(f"{cid}: mark must be in [5, 65)")
        yield job, status, points


def in_mask(points, mask):
    retained = set(map(int, mask.split()))
    return any(int(x - 5) in retained for x in points)


def score(layout, labels):
    cells = defaultdict(dict)
    statuses = Counter()
    for job, status, points in ratings(layout, labels):
        statuses[status] += 1
        if status == "COMPLETE":
            choice = in_mask(points, job["kept_seconds"])
            cells[job["event"]][job["window"]] = (bool(points), choice)

    def compare(left, right, i):
        return group_summary([(d[left][i], d[right][i]) for d in cells.values()
                              if left in d and right in d])
    return {"status": dict(statuses),
            "down_before_vs_after": compare("down_pre", "down_post", 0),
            "up_before_vs_after": compare("up_pre", "up_post", 0),
            "matched_down_vs_up": compare("down_post", "up_pre", 1)}


def make(jobs, out):
    if not jobs:
        return
    random.Random(20261220).shuffle(jobs)
    layout = [dict(clip_id=f"W{i:04d}", **job) for i, job in enumerate(jobs, 1)]
    cuts = [{k: r[k] for k in ("clip_id", "tag", "start_s", "end_s")} for r in layout]
    form = [dict(clip_id=r["clip_id"], status="PENDING", fifths_s="", note="") for r in layout]
    score(layout, form)
    write(out / "operator/cuts.csv", cuts)
    write(out / "operator/key.csv", layout)
    write(out / "rater/review.csv", form)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", type=Path)
    parser.add_argument("form", type=Path)
    args = parser.parse_args()
    print(json.dumps(score(read(args.key), read(args.form)), indent=2))
