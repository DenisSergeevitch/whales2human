"""Rebuild #3419 with pair enumeration and explicit row weights, then check saved decisions."""

import csv
import gzip
import hashlib
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "whale-minutes"


def table(file):
    with (gzip.open if file.suffix == ".gz" else open)(file, "rt") as f:
        return list(csv.DictReader(f))


def change(final, initial):
    return int(10 * (Decimal(final) - Decimal(initial)) + 5400) % 3600 - 1800


def rebuild():
    for row in table(HERE / "inputs.csv"):
        with (HERE.parent / row["file"]).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == row["sha256"]
    excluded = {
        (r["recorder"], r["recording"])
        for r in table(ROOT.parent / "silent-neighbour/left-out.csv")
    }
    species = {(r["recorder"], r["day"]): r["kind"] for r in table(ROOT / "days.csv")}
    allowed = set()
    for line in (
        (HERE / "plan.md").read_text().split("```text")[1].split("```")[0].strip().splitlines()
    ):
        start, stop = (datetime.strptime(t, "%Y%m%d") for t in line.split())
        while start <= stop:
            allowed.add(start.date())
            start += timedelta(days=1)
    for path in sorted((ROOT / "recordings").glob("*.csv.gz")):
        rec = path.name[:-7]
        if rec[:3] in ("BLE", "SAV"):
            continue
        limits = {}
        for file in table(path):
            f = file["recording"]
            if (rec, f) in excluded or species.get((rec, f[:8])) == "other":
                continue
            if int(file["fit"] or -1) < 70:
                continue
            length = int(file["seconds"])
            if rec in ("2022", "2023", "2024"):
                t = datetime.fromisoformat(f)
                if (
                    t.date() not in allowed
                    or (t + timedelta(seconds=length - 1)).date() not in allowed
                ):
                    continue
            limits[f] = length
        good = {
            (r["recording"], int(r["whale"])): r["pulses"]
            for r in table(ROOT / "whales" / path.name)
            if r["recording"] in limits
            and int(r["steady"]) >= 60
            and Decimal(".5") <= Decimal(r["uneven"] or 0) < 10
        }
        ix = {
            (r["recording"], int(r["minute"]), int(r["whale"])): r
            for r in table(ROOT / "minutes" / path.name)
            if (r["recording"], int(r["whale"])) in good
        }
        active = defaultdict(dict)
        for (f, t, i), r in ix.items():
            a = ix.get((f, t - 1, i))
            if not a or (t + 4) * 60 > limits[f]:
                continue
            if all(
                x["bearing"] and int(x["clicks"]) >= 12 and float(x["interval"] or 0) > 0
                for x in (a, r)
            ):
                active[f, t][i] = (
                    a["bearing"],
                    r["bearing"],
                    max(-1, min(1, change(r["bearing"], a["bearing"]) / 20)),
                    max(-1, min(1, math.log(float(a["interval"]) / float(r["interval"]), 1.1))),
                )
        for (f, t), tracks in active.items():
            pairs = defaultdict(list)
            for i, j in permutations(tracks, 2):
                start, end = [change(tracks[j][k], tracks[i][k]) for k in (0, 1)]
                if all(150 <= x <= 1650 for x in (start, end)) or all(
                    -1650 <= x <= -150 for x in (start, end)
                ):
                    pairs[i].append((abs(end), j, end))
            for i, candidates in pairs.items():
                group = {}
                for _, j, d in sorted(candidates):
                    group.setdefault(1 if d > 0 else -1, (j, d))
                yield (rec, f, t, i), recalc(group, tracks, i), followup(ix, f, t + 2, i)


def recalc(group, tracks, i):
    own = 0.5 + tracks[i][2] / 5
    p = own
    effect = 0
    for side, (j, d) in group.items():
        p += math.cos(d * math.pi / 1800) * tracks[j][2] / (10 * len(group))
        effect += side * tracks[j][3] / (10 * len(group))
    minus, plus = (group.get(side, ("", 0))[0] for side in (-1, 1))
    replace = (
        (tracks[i][3] - tracks[plus][3]) / 20
        if len(group) == 2
        else next(iter(group)) * tracks[i][3] / 10
    )
    return {
        "minus": str(minus),
        "plus": str(plus),
        "motion": p,
        "cue": p + effect,
        "own": own,
        "rotated": p + replace,
    }


def followup(ix, f, t, i):
    before, after = ix.get((f, t, i)), ix.get((f, t + 1, i))
    if not before or not after or not before["bearing"] or not after["bearing"]:
        return "missing"
    if int(before["clicks"]) < 12 or int(after["clicks"]) < 12:
        return "sparse"
    diff = change(after["bearing"], before["bearing"])
    return "tie" if diff % 1800 == 0 else str(int(diff > 0))


def recounted():
    # Build the full set before reading the published forecasts.
    rebuilt = {k: (pred, y) for k, pred, y in rebuild()}
    saved = table(HERE / "decisions.csv")
    assert len(saved) == len(rebuilt)
    dates = sorted({datetime.fromisoformat(k[1]).date() for k in rebuilt})
    blocks = {}
    for d in dates:
        blocks[d] = min(
            [blocks[d - timedelta(days=i)] for i in (1, 2) if d - timedelta(days=i) in blocks]
            or [d]
        )
    for row in saved:
        f = row["file"]
        k = (row["rec"], f, int(row["m"]), int(row["B"]))
        pred, y = rebuilt.pop(k)
        assert pred["minus"] == row["minus"] and pred["plus"] == row["plus"], k
        assert y == row["y"], k
        for model in ("motion", "cue", "rotated", "own"):
            assert abs(float(row[model]) - pred[model]) < 1e-11, k
        d = datetime.fromisoformat(f).date()
        assert blocks[d].strftime("%Y%m%d") == row["block"]
        yield blocks[d], d, pred, int(y) if y.isdigit() else None
    assert not rebuilt


def weighted(cases, equal=False):
    by_day = Counter(d for b, d, p, y in cases)
    per_block = Counter(b for b, d in {(b, d) for b, d, p, y in cases})
    for b, d, p, y in cases:
        weight = 1 / len(cases) if equal else 1 / (len(per_block) * per_block[b] * by_day[d])
        yield weight, p, y


def coefficients(cases, equal=False):
    linear, square = [], []
    for weight, pred, y in weighted(cases, equal):
        p = pred["motion"]
        v = pred["cue"] - p
        linear.append(2 * weight * v * (y - p))
        square.append(weight * v * v)
    return math.fsum(linear), math.fsum(square)


def main():
    all_rows = list(recounted())
    rows = [r for r in all_rows if r[-1] is not None]
    blocks = {r[0] for r in rows}
    print("MATCH", len(all_rows), "issues,", len(rows), "scores,", len(blocks), "blocks")
    for model in ("motion", "cue", "rotated", "own"):
        loss = math.fsum(w * (p[model] - y) ** 2 for w, p, y in weighted(rows))
        correct = sum((p[model] - 0.5) * (y - 0.5) > 0 for b, d, p, y in rows)
        print(model, f"{loss:.9f}", correct, "correct")
    # Descriptive counts, without changing the registered block score.
    changes = Counter()
    one_side = Counter()
    for b, d, pred, y in rows:
        before = (pred["motion"] - 0.5) * (y - 0.5) > 0
        after = (pred["cue"] - 0.5) * (y - 0.5) > 0
        changes[before, after] += 1
        if "" in (pred["minus"], pred["plus"]):
            side = 1 if pred["plus"] else -1
            v = side * (pred["cue"] - pred["motion"])
            one_side[("faster" if v > 0 else "slower" if v < 0 else "same"), side == 2 * y - 1] += 1
    print("corrected", changes[False, True], "spoiled", changes[True, False])
    for change in ("faster", "slower", "same"):
        n = one_side[change, True]
        print(change, "toward", n, "of", n + one_side[change, False])
    print("post hoc L Q", *(f"{v:+.9f}" for v in coefficients(rows)))
    print("equal cases L Q", *(f"{v:+.9f}" for v in coefficients(rows, True)))
    deleted = [coefficients([r for r in rows if r[0] != b])[0] for b in blocks]
    print(f"delete one block L range {min(deleted):+.9f} {max(deleted):+.9f}")
    bounds = []
    for w, p, y in weighted(all_rows):
        values = [
            (p["motion"] - t) ** 2 - (p["cue"] - t) ** 2 for t in ((0, 1) if y is None else (y,))
        ]
        bounds.append((w * min(values), w * max(values)))
    print("all issues gain bounds", *(f"{math.fsum(v):+.9f}" for v in zip(*bounds)))


if __name__ == "__main__":
    main()
