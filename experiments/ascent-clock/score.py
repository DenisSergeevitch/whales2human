"""Paired ascent audit. Run with the parent of S06 and S19A."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
TICK = 100_000_000  # ns
WAIT = 5 * TICK
PAIRS = [
    ("119a", "119b", -1870161, 33440, 31580),
    ("078a", "078c", -2466838, 35570, 36143),
    ("090a", "090b", -1449715, 36851, 32480),
    ("091a", "091b", -2000202, 31520, 29540),
]


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    start: int
    third: int
    gaps: tuple
    role: str


def inputs(folder):
    pins = dict(
        line.split()[::-1]
        for line in (ROOT / "experiments/heard-coda-surfacing.sha256").read_text().splitlines()
    )

    def checked(name):
        file = folder / name
        if sha256(file.read_bytes()).hexdigest() != pins[name]:
            raise ValueError(name)
        return file

    pressure = {}
    for x, y, _, tx, ty in PAIRS:
        for tag, stop in ((x, tx), (y, ty)):
            year = 14 if tag.startswith("119") else 15
            name = f"S06/sw{year}_{tag}prh10.mat"
            obj = loadmat(checked(name), variable_names=["p", "fs"], squeeze_me=True)
            assert obj["fs"] == 10
            p = obj["p"][: stop * 10].astype(float)
            p[:20] = np.nan
            pressure[tag] = p
    pressure["119b"][[10212, 10213, 28198]] = np.nan
    pressure["078a"][39991] = np.nan
    pressure["078c"] = pressure["078c"][:163460]
    pressure["091a"][64320] = np.nan

    marks = defaultdict(list)
    with checked("S19A/dswp-2014-2016-retagged-maor-2025.csv").open() as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"][2:]
            if tag not in pressure:
                continue
            start = Decimal(row["TsTo"])
            g = tuple(Decimal(row[k] or "0") for k in ("ICI1", "ICI2"))
            role = {("1.0", "1"): "A"}.get((row["Focal"], row["Whale"]), "?")
            if row["Focal"] == "0.0" and row["Whale"] not in ("", "1"):
                role = "B"
            marks[tag].append(
                Mark(line, tag, round(start * 10**9), round((start + sum(g)) * 10**9), g, role)
            )
    return pressure, marks


def links(marks, verbose=True):
    for x, y, ms, *_ in PAIRS:
        for left, right, offset in ((x, y, ms), (y, x, -ms)):
            delta = offset * 10**6
            counts, used = Counter(), set()
            for b in sorted(marks[right], key=lambda m: (m.third, m.line)):
                short = b.gaps[1] < b.gaps[0]
                key = "+" if short else "-"
                if min(b.gaps) < Decimal(".015"):
                    counts["invalid " + b.role] += 1
                    continue
                candidates = [
                    a
                    for a in marks[left]
                    if min(a.gaps) >= Decimal(".015")
                    and abs(b.start - a.start - delta) <= WAIT + 1
                    and abs(b.third - a.third - delta) <= WAIT + 1
                    and all(abs(i - j) <= Decimal(".002000001") for i, j in zip(a.gaps, b.gaps))
                ]
                if b.role != "B":
                    counts[b.role] += 1
                    if b.role == "A" and any(a.role == "A" for a in candidates):
                        counts["double credit view"] += 1
                    continue
                reason = (
                    "none"
                    if not candidates
                    else "multiple"
                    if len(candidates) > 1
                    else "wrong role"
                    if candidates[0].role != "A"
                    else "reused"
                    if candidates[0] in used
                    else "linked"
                )
                counts[reason + key] += 1
                if reason == "linked":
                    a = candidates[0]
                    used.add(a)
                    yield a, b, delta, short
            if verbose:
                print("B stream", right, len(marks[right]), dict(counts))


def depth(p, i):
    return float(p[i - 9 : i + 1].mean())


def motion(p, i):
    d, prev, old = (depth(p, i - k) for k in (0, 50, 100))
    v = (prev - d) / 5
    dv = v - (old - prev) / 5
    return d, v, dv, v + dv / 2


def paired(a, b):
    weight = max(0, min(1, a[0] / b[0])) if b[0] > 0 else 0
    return 0.75 * b[3] + 0.25 * weight * a[3]


def forecast(a, b, delta, short, data, marks, shift):
    def before(t):
        return (t + shift - 1) // TICK

    start, onset = before(a.start), before(b.start)
    ia = before(min(a.third, b.third - delta))
    ib, end = before(b.third), before(b.third + WAIT)
    pa, pb = data[a.tag], data[b.tag]
    if start > ia:
        return "early cap"
    for p, first, last in ((pa, start, ia), (pb, onset, end)):
        if (
            first < 210
            or first > last
            or last >= len(p)
            or not np.isfinite(p[first - 210 : last + 1]).all()
        ):
            return "history"
    if any(depth(pb, i) <= 1 for i in range(onset, end + 1)):
        return "shallow"
    ma, mb = motion(pa, ia), motion(pb, ib)
    if ma[1] <= 0:
        return "A not rising"
    if ma[0] >= mb[0]:
        return "B not deeper"
    flag = next(
        (
            "pre" if i <= onset else "prefix" if i <= ib else "wait"
            for i in range(onset - 50, end + 1)
            if motion(pb, i)[2] >= 0.05
        ),
        "clear",
    )
    conflict = any(
        m != r and r.start - 10 * TICK <= m.start <= last * TICK - shift
        for r, last in ((a, ia), (b, ib))
        for m in marks[r.tag]
    )
    issue = b.third + WAIT + shift

    def eta(speed):
        if speed <= 0:
            return 120.0
        return min(120.0, max(0.0, (mb[0] - 1) / speed - (issue - ib * TICK) / 1e9))

    speed = paired(ma, mb)
    base = eta(speed)
    early = max(0.0, base - 5)
    predictions = (eta(mb[3]), base, early if short else base, early, base if short else early)
    pre = paired(motion(pa, start - 100), motion(pb, onset - 100))
    return {
        "day": b.tag[:3],
        "tag": b.tag,
        "lines": (a.line, b.line),
        "short": short,
        "issue": issue,
        "flag": flag,
        "conflict": conflict,
        "raw": bool(pb[end] > 1),
        "pred": predictions,
        "end": end,
        "ia": ia,
        "speed": speed,
        "A": ma,
        "B": mb,
        "prior": depth(pb, onset - 100) - depth(pb, onset) - 10 * pre,
    }


def visit(p, issue):
    first = issue // TICK + 1
    run = 0
    for i in range(first, first + 1209):
        if i >= len(p) or not np.isfinite(p[i]):
            return None, None
        run = run + 1 if p[i] <= 1 else 0
        if run == 10:
            return ((i - 9) * TICK - issue) / 1e9, i - 9
    return 120.0, None


def evaluate(rows, label):
    dates = defaultdict(list)
    for r in rows:
        if r["actual"] is not None:
            dates[r["day"]].append(r)
    losses = {}
    for day, group in dates.items():
        errors = [np.abs(np.array(r["pred"]) - r["actual"]) for r in group]
        losses[day] = np.mean(errors, axis=0)
        visits = [(r["tag"], r["cross"]) for r in group if r["cross"] is not None]
        print(
            label,
            day,
            len(group),
            sum(r["short"] for r in group),
            len(visits),
            len(set(visits)),
            losses[day].round(5),
        )
    if losses:
        result = np.mean(list(losses.values()), axis=0)
        gains = {d: x[1] - x[2] for d, x in losses.items()}
        print(
            label,
            "overall",
            result.round(5),
            "gain",
            round(result[1] - result[2], 5),
            "omit",
            {
                d: round(float(mean(gains[t] for t in gains if t != d)), 5)
                for d in gains
                if len(gains) > 1
            },
        )
    for field in ("prior", "after"):
        by_day = [
            np.mean(
                [
                    [abs(r[field]), abs(r[field] - 0.5 * r["short"])]
                    for r in rows
                    if r["day"] == day and r[field] is not None
                ],
                axis=0,
            )
            for day in sorted({r["day"] for r in rows if r[field] is not None})
        ]
        if by_day:
            print(label, field, np.mean(by_day, axis=0).round(5))


def run(data, marks, matched, shift):
    rows, counts, last = [], Counter(), {}
    for a, b, delta, short in matched:
        r = forecast(a, b, delta, short, data, marks, shift)
        counts[b.tag[:3], "+" if short else "-", r if isinstance(r, str) else "issued"] += 1
        if isinstance(r, str):
            continue
        i = r["end"]
        sliced = {a.tag: data[a.tag][: r["ia"] + 1], b.tag: data[b.tag][: i + 1]}
        # Repeat linkage without future third marks and remove future starts
        # separately (an earlier start may have only one available click).
        limits = {a.tag: b.third + WAIT - delta, b.tag: b.third + WAIT}
        visible = defaultdict(list)
        begun = {}
        for tag, limit in limits.items():
            visible[tag] = [m for m in marks[tag] if m.third <= limit]
            begun[tag] = [m for m in marks[tag] if m.start <= limit]
        assert (a, b, delta, short) in links(visible, verbose=False)
        assert r == forecast(a, b, delta, short, sliced, begun, shift)
        r["spaced"] = r["issue"] - last.get(b.tag, -(10**15)) >= 120 * 10**9
        if r["spaced"]:
            last[b.tag] = r["issue"]
        p = data[b.tag]
        r["actual"], r["cross"] = visit(p, r["issue"])
        r["after"] = (
            depth(p, i) - depth(p, i + 100) - 10 * r["speed"]
            if i + 100 < len(p) and np.isfinite(p[i + 1 : i + 101]).all()
            else None
        )
        rows.append(r)
        print("case", r)
    print("shift ns", shift, counts)
    evaluate(rows, "all")
    evaluate([r for r in rows if r["flag"] == "clear"], "clear")
    if not shift:
        for key in ("spaced", "raw", "uncontested"):
            evaluate(
                [r for r in rows if (not r["conflict"] if key == "uncontested" else r[key])], key
            )
    return rows


def followup(rows, folder, matched):
    """Descriptive checks added after viewing the primary score."""
    without = [r for r in rows if r["cross"] != 316369]
    for subset, label in ((without, "omit visit"), (rows, "all")):
        evaluate(
            [r for r in subset if r["flag"] == "clear" and not r["conflict"]],
            label + " clear no start",
        )
    evaluate(without, "omit visit")
    evaluate([r for r in without if r["flag"] == "clear"], "omit visit clear")
    evaluate([r for r in rows if r["B"][1] > 0], "both rising")
    with (folder / "S19A/dswp-2014-2016-retagged-maor-2025.csv").open() as f:
        source = dict(enumerate(csv.DictReader(f), 2))
    link = {(a.line, b.line): (a, b) for a, b, *_ in matched}
    clean, collisions = [], []
    for r in rows:
        a, b = link[r["lines"]]
        conflict = False
        for m, last in ((a, r["ia"]), (b, r["end"] - 5)):
            prefix = [m.start, m.start + round(m.gaps[0] * 10**9), m.third]
            for n, other in source.items():
                if n == m.line or other["Tag"] != "sw" + m.tag:
                    continue
                t = Decimal(other["TsTo"])
                for j in range(41):
                    if j:
                        gap = Decimal(other[f"ICI{j}"] or "0")
                        if gap <= 0:
                            break
                        t += gap
                    click = round(t * 10**9)
                    if click > last * TICK:
                        break
                    if click >= m.start - 10 * TICK:
                        conflict = True
                        if any(abs(q - click) <= 2_000_000 for q in prefix if q <= last * TICK):
                            collisions.append((m.line, n))
        if not conflict:
            clean.append(r)
    print("collisions", collisions)
    evaluate(clean, "no other click")
    evaluate([r for r in clean if r["flag"] == "clear"], "clear no other click")


def edge_tests():
    # A speed increase starting at click three cannot set a prior flag.
    ramp = np.full(500, 20.0)
    ramp[300:] -= np.arange(200) / 10
    assert max(motion(ramp, j)[2] for j in range(220, 300)) == 0
    assert motion(ramp, 310)[2] > 0.05
    issue = 100 * TICK
    p = np.full(1310, 5.0)
    p[100:110] = 0  # exactly at issue, only nine subsequent ticks
    assert visit(p, issue) == (120.0, None)
    assert visit(p[:-1], issue) == (None, None)
    p[-10:] = 1
    assert visit(p, issue) == (120.0, 1300)
    p[119] = np.nan
    assert visit(p, issue) == (None, None)
    p[110] = 0
    assert visit(p, issue) == (0.1, 101)


if __name__ == "__main__":
    edge_tests()
    data, marks = inputs(Path(sys.argv[1]))
    matched = list(links(marks))
    with (ROOT / "tools/coda-pairs.csv").open() as f:
        pairs = {
            frozenset((int(r["line"]), int(r["other_line"])))
            for r in csv.DictReader(f)
            if r["table"] == "S19A"
        }
    print(
        "unlisted links",
        [(a.line, b.line) for a, b, *_ in matched if {a.line, b.line} not in pairs],
    )
    for shift in (0, -WAIT, WAIT):
        rows = run(data, marks, matched, shift)
        if shift == 0:
            followup(rows, Path(sys.argv[1]), matched)
