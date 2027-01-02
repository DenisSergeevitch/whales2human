"""Whole-minute assignment on the published T-3512 track geometry."""
import cmath
import csv
import gzip
import math
import sys
from collections import defaultdict
from datetime import date, datetime, timezone
from hashlib import sha256
from itertools import product
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.optimize import linear_sum_assignment

TABLE = "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee"
KEYS = "22794d44e29e5982da123198563199ff3aa774485624bf9ca370e9b63800f0f1"
BREAK = date(2019, 11, 5)
EPS = 1e-10


def require(ok, why):
    if not ok:
        raise ValueError(why)


class Row(NamedTuple):
    stamp: int
    index: int
    a: complex
    b: complex
    za: float
    zb: float


def panels(reserve):
    text = reserve.read_text(encoding="utf-8-sig").strip()
    require(sha256(text.encode()).hexdigest() == KEYS, "expected T-3448 two-column projection")
    keys = {(k[-3:], t) for k, t in csv.reader(text.splitlines()[1:]) if k.startswith("BLE")}
    days = {date.fromisoformat(t[:8]) for _, t in keys}
    data = Path("experiments/two-landers/table.csv.gz").read_bytes()
    require(sha256(data).hexdigest() == TABLE, "unexpected T-3512 input")
    header, *lines = gzip.decompress(data).decode().splitlines()
    require(header.split(",")[1:3] == ["recording_384", "recording_705"], "expected file keys")
    groups = defaultdict(list)
    for index, line in enumerate(lines):
        groups[tuple(line.split(",", 3)[1:3])].append((index, line))
    print("Original pairs and rows", len(groups), len(lines))
    panels = [defaultdict(list) for _ in range(3)]
    used = {}
    for pair, rows in groups.items():
        a, b = [f.split(".")[1] for f in pair]
        if ("384", a) in keys or ("705", b) in keys:
            continue
        day = date.fromisoformat(a[:8])
        dates = {day, date.fromisoformat(b[:8])}
        for f in pair:
            require(used.setdefault(f, day) == day, "file crosses folds")
        distance = min(abs((d-r).days) for d in dates for r in days)
        for i, line in rows:
            r = dict(zip(header.split(","), line.split(","), strict=True))
            stamp = round(float(r["time"])*10)
            require(datetime.fromtimestamp(stamp/10, timezone.utc).date() == day,
                    "timestamp date differs from A file date")
            points = []
            for k in ("384", "705"):
                radius = float(r["distance_"+k])
                angle = math.radians(float(r["bearing_"+k]))
                z = float(r["depth_"+k])
                require(radius > 0 and all(map(math.isfinite, (radius, angle, z))), "geometry")
                points.append((cmath.rect(radius, angle), z))
            (x, za), (y, zb) = points
            for screen, panel in enumerate(panels):
                if distance >= screen:
                    panel[day, pair, r["whale"]].append(Row(stamp, i, x, y, za, zb))
    for name, panel in zip(("exact", "date", "buffer"), panels):
        npair = len({k[1] for k in panel})
        nrow = sum(map(len, panel.values()))
        print(f"\n{name} retained pairs rows tracks {npair} {nrow} {len(panel)}"
              f" excluded pairs rows {len(groups)-npair} {len(lines)-nrow}")
        yield panel


def rosters(panel):
    groups = defaultdict(lambda: defaultdict(list))
    for (d, pair, key), rows in panel.items():
        for r in rows:
            groups[d, pair, r.stamp//600][key].append(r)
    by_day = defaultdict(list)
    for (day, _, _), tracks in sorted(groups.items()):
        minute = []
        for key, rows in tracks.items():
            choices = []
            for q in sorted(rows):
                offered = []
                for rows_b in tracks.values():
                    r = min(rows_b, key=lambda p: (abs(q.stamp-p.stamp), p.index))
                    offered.append(r if abs(q.stamp-r.stamp) <= 300 else None)
                choices.append((q, offered))
                if offered.count(None) < len(tracks)-1:
                    break
            minute.append(choices[-1] if offered.count(None) < len(tracks)-1 else choices[0])
        by_day[day].append(minute)
    return by_day


def fit(panel, train):
    w = [(r, 1/len(v)) for (d, _, _), v in panel.items() if d in train for r in v]
    total = sum(t for _, t in w)
    a, b = [sum(getattr(r, k)*t for r, t in w)/total for k in ("a", "b")]
    rot = sum((r.a-a).conjugate()*(r.b-b)*t for r, t in w)
    return (a, b, rot/abs(rot)) if rot else None


def costs(minute, model):
    a, b, u = model
    table = np.full((len(minute), len(minute)), np.inf)
    for i, (q, choices) in enumerate(minute):
        pred = b + u*(q.a-a)
        require(abs(pred) > 0, "invalid projected range")
        for j, r in enumerate(choices):
            if r is not None:
                table[i, j] = math.hypot(math.degrees(cmath.phase(r.b/pred))/2.5,
                                          math.log(abs(r.b)/abs(pred))/.12,
                                          (q.za-r.zb)/100)
    return table


def calibration(panel, rosters, held):
    train = {d for d in rosters if d != held and (d < BREAK) == (held < BREAK)}
    if len(train) < 2:
        return None, None, 0
    distances = []
    for d in sorted(train):
        model = fit(panel, train-{d})
        if model is None:
            return None, None, 0
        for minute in rosters[d]:
            m = costs(minute, model)
            np.fill_diagonal(m, np.inf)
            distances.extend(z for z in m.min(axis=1) if math.isfinite(z))
    model = fit(panel, train)
    cut = sorted(distances)[len(distances)//20] if model and distances else None
    return model, cut, len(distances)



def exhaustive(m, cut, joint):
    offers = [[(j, c) for j, c in enumerate(row) if c < cut] + [(-1, cut)] for row in m]
    answers = []
    for allocation in product(*offers):
        keys, costs = zip(*allocation)
        chosen = [k for k in keys if k != -1]
        if not joint or len(set(chosen)) == len(chosen):
            answers.append((sum(costs), keys))
    minimum = min(answers)[0]
    tied = [keys for z, keys in answers if z-minimum <= EPS]
    return minimum, [v[0] if len(set(v)) == 1 else -1 for v in zip(*tied)]


def assign(m, cut, joint):
    # -1 means empty. Each real track has capacity one only in joint mode.
    n = len(m)
    matrix = np.hstack((np.where(m < cut, m, np.inf), np.full_like(m, cut)))

    def solve():
        cols = linear_sum_assignment(matrix)[1] if joint else matrix.argmin(axis=1)
        return matrix[np.arange(n), cols].sum(), cols

    optimum, selected = solve()
    result = [-1]*n
    for i, j in enumerate(selected):
        if j < n:
            matrix[i, j] = np.inf
            if solve()[0]-optimum > EPS:
                result[i] = int(j)
            matrix[i, j] = m[i, j]
    best, check = exhaustive(m, cut, joint)
    require(abs(best-optimum) <= EPS and result == check, "assignment check failed")
    return result


def trials(minute, model, cut):
    eligible = [i for i, (_, options) in enumerate(minute)
                if len(options)-options.count(None) > 1]
    if not eligible:
        return
    if cut is None:
        for i in eligible:
            yield np.tile([1, 0, 0, 1, 0, 0, 0], (2, 1))
        return
    m = costs(minute, model)
    intact = [assign(m, cut, joint) for joint in (False, True)]
    for i in eligible:
        masked = m.copy()
        masked[:, i] = np.inf
        rows = []
        for joint, before in enumerate(intact):
            after = assign(masked, cut, joint)
            changed = [k for k in range(len(m)) if k != i and before[k] != after[k]]
            rows.append([1, before[i] == i, before[i] not in (-1, i), before[i] == -1,
                         after[i] != -1, len(changed), sum(before[k] == k for k in changed)])
        yield np.array(rows, dtype=int)


def show(label, counts):
    print(label, " | ".join(" ".join(map(str, row)) for row in counts))


def summarize(blocks, common):
    valid = {}
    print("Common" if common else "All")
    for day, trials in blocks.items():
        rows = [t for t in trials if not common or not t[:, 3].any()]
        counts = sum(rows, np.zeros((2, 7), dtype=int))
        show(day, counts)
        if rows:
            valid[day] = counts
    show("pooled", sum(valid.values(), np.zeros((2, 7), dtype=int)))
    if not valid:
        print("No supported dates")
        return
    rates = np.mean([c[:, 1:5]/c[0, 0] for c in valid.values()], axis=0)
    print("Equal-date C W A S", " | ".join(" ".join(f"{x:.4f}" for x in r) for r in rates))
    if common:
        # Drop one date from predictions without refitting.
        ok = True
        for omit in [None, *valid]:
            group = [c for d, c in valid.items() if d != omit]
            a, b = sum(group, np.zeros((2, 7), dtype=int))
            passed = a[0] >= 20 and len(group) >= 5 and b[4] < a[4] and b[1] >= a[1]
            ok = ok and passed
            print("omit", omit or "-", "days n C_ind C_joint S_ind S_joint",
                  len(group), a[0], a[1], b[1], a[4], b[4], bool(passed))
        print("Stable improvement", bool(ok))


def run(panel):
    roster = rosters(panel)
    print("date minutes tracks-in-minutes eligible calibration-n cutoff")
    blocks = {}
    for day, minutes in sorted(roster.items()):
        model, cut, n = calibration(panel, roster, day)
        blocks[day] = [t for m in minutes for t in trials(m, model, cut)]
        print(day, len(minutes), sum(map(len, minutes)), len(blocks[day]), n,
              "-" if cut is None else f"{cut:.6f}")
    for common in (False, True):
        summarize(blocks, common)


def controls():
    for m, independent, joint in [
        ([[1, 2], [2, 1]], [0, 1], [0, 1]),
        ([[1, .5], [3, 1]], [1, 1], [0, 1]),
        ([[1, 1], [1, 1]], [-1, -1], [-1, -1]),
        ([[4]], [-1], [-1]),
    ]:
        for j, expected in enumerate((independent, joint)):
            require(assign(np.array(m, float), 4., j) == expected, "control")
    for j, answer in enumerate(([1, 1], [-1, 1])):
        require(assign(np.array([[np.inf, 2], [np.inf, 1]]), 4., j) == answer, "deletion")
    print("Controls passed. Exhaustive checks on every scored intact and masked assignment.")
    print("independent | joint. N correct wrong abstain substitutions changed-neighbours lost-correct")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("python -I -B experiments/minute-matching/check.py reserve.csv")
    controls()
    for panel in panels(Path(sys.argv[1])):
        run(panel)
