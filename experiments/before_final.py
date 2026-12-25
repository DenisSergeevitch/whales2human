"""T02 #1325. Test a half-second motion reading against the next annotated start."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
import json
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import activity_switch as source  # noqa: E402

T = 10_000_000  # 100 ns units for half-open windows, not physical precision
H = T // 2
EPS = T // 500
EARLY = {"sw106", "sw114", "sw119", "sw061", "sw078", "sw085", "sw090"}
STOP = {
    "sw061b": 26830,
    "sw078a": 35600,
    "sw085a": 34260,
    "sw090b": 32485,
    "sw106a": 30655,
    "sw106b": 32175,
    "sw114b": 23390,
    "sw119a": 33470,
    "sw119b": 31620,
}
MAY_SKIP = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"}
MAY_CHECK = {"sw140b_Coda_27", "sw143a_Coda_8"}


def ticks(s):
    return round(s * T)


@dataclass
class Call:
    rec: str
    i: int
    role: int
    gaps: tuple
    clicks: tuple
    conflict: bool = False

    @property
    def t(self):
        return self.clicks[0]


def calls(records):
    """Use all views to flag disputed focal credits, even views later omitted."""
    by_day, by_rec = defaultdict(list), {}
    for rec, rows in records.items():
        series = []
        for i, (start, role, intervals) in enumerate(rows, 1):
            gaps = tuple(map(ticks, intervals))
            seq = tuple(accumulate(gaps, initial=ticks(start)))
            row = Call(rec, i, role, gaps, seq)
            series.append(row)
            if role == 1 and gaps:
                by_day[rec[:5], len(gaps)].append(row)
        by_rec[rec] = sorted(series, key=lambda a: a.t)
    for group in by_day.values():
        for a in group:
            a.conflict = any(
                a.rec[:6] != b.rec[:6] and all(abs(x - y) <= EPS for x, y in zip(a.gaps, b.gaps))
                for b in group
            )
    return by_rec


def sensor(path, tag):
    m = loadmat(path, variable_names=["A", "p", "fs"], squeeze_me=True)
    hz, acc, p = m["fs"], m["A"], m["p"]
    assert hz in (10, 12.5) and acc.shape == (len(p), 3)
    dt = ticks(1 / hz)
    stop = min(len(p) * dt - 60 * T, (STOP.get(tag, 10**6) - 30) * T)
    return acc, p, dt, stop


def motion(trace, t):
    acc, p, dt, stop = trace
    if t - 5 * H < 0 or t + 2 * T >= stop:
        return None

    def energy(center):
        start = -(-(center - H) // dt)
        end = -(-(center - T // 10) // dt)

        # [center - .5, center - .1) and [center + .1, center + .5)
        def rms(lo, hi):
            d = np.diff(acc[lo:hi], axis=0)
            return np.sqrt(np.mean(np.sum(d * d, axis=1)))

        return rms(start, end), rms(-(-(center + T // 10) // dt), -(-(center + H) // dt))

    old, past = energy(t - 2 * T)
    base, now = energy(t)
    k = (t - 1) // dt
    depth, prior = p[k], p[(t - T - 1) // dt]
    if not np.isfinite([old, past, base, now, depth, prior]).all():
        return None
    return (log(base + 1e-12), float(depth), float(depth - prior)), int(now > base), int(past > old)


def prefix(rows, t, clicks):
    """Only annotations through the decision may affect these features."""
    heard = [x for x in clicks if x <= t + H]
    if len(heard) < 2 or any(t - H <= x <= t + H for r in rows if r.role == 1 for x in r.clicks):
        return None
    a, b = [sorted(r.t for r in rows if r.role == role and r.t < t) for role in (0, 1)]

    def recent(series):
        return (
            sum(x >= t - 5 * T for x in series),
            min(5, (t - series[-1]) / T) if series else 5.0,
        )

    cycle = min(5, (b[-1] - b[-2]) / T) if len(b) > 1 else 5.0
    return (*recent(b), cycle), (*recent(a), len(heard), (heard[-1] - t) / T)


def classify(a, rows, end, lo, hi):
    """All hindsight gates are separate from the prefix and movement code."""
    t = a.t
    if not 13 * T // 20 <= end - t <= 3 * H:
        return "end", None
    if lo > t - H:
        return "left", None
    window = [r for r in rows if r.t <= t + 2 * T and r.clicks[-1] >= t - H]
    if any(r.role not in (0, 1) or not r.gaps or min(r.gaps) <= 0 for r in window):
        return "unclear", None
    if any(r.conflict for r in window):
        return "credit", None
    focal = [r for r in window if r.role == 1]
    if any(abs(x - y) <= EPS for r in focal for x in r.clicks for y in a.clicks):
        return "shared", None
    b = min((r.t for r in focal if r.t > t + H), default=None)
    if b is None:
        kind = "unmarked"
    elif b < end:
        kind = "early"
    elif b < end + H:
        kind = "after"
    else:
        kind = "later"
    return "right" if hi < t + 2 * T else "kept", (kind, None if b is None else b - end)


@dataclass
class Trial:
    rec: str
    i: int
    t: int
    status: str
    kind: str
    margin: int | None
    own: tuple
    both: tuple
    rise: int
    old: int

    @property
    def y(self):
        return int(self.kind == "after")

    @property
    def early(self):
        return int(self.kind == "early")


def select(label, by_rec, lengths, files=None, shift=0):
    out = []
    totals = Counter()
    gates = defaultdict(Counter)
    tag = None
    for rec, rows in sorted(by_rec.items()):
        totals["marks"] += len(rows)
        if rec in MAY_SKIP or label == "May-trim" and rec in MAY_CHECK:
            totals["omitted"] += len(rows)
            continue
        if files and tag != rec[:6]:
            tag = rec[:6]
            trace = sensor(files[tag], tag)
        lo, hi = (
            (0, ticks(lengths[rec]))
            if rec in lengths
            else (rows[0].t, max(r.clicks[-1] for r in rows))
        )
        for a in rows:
            if a.role != 0:
                continue
            totals["other"] += 1
            prev = prefix(rows, a.t, a.clicks)
            if prev is None:
                totals["prefix out"] += 1
                continue
            own, extra = prev
            rise = old = -1
            if files:
                reading = motion(trace, a.t + shift)
                if reading is None:
                    totals["sensor out"] += 1
                    continue
                motion_base, rise, old = reading
                own += motion_base
            status, result = classify(a, rows, a.clicks[-1], lo, hi)
            gates[rise][status] += 1
            if result:
                out.append(Trial(rec, a.i, a.t, status, *result, own, own + extra, rise, old))
    print("screen", label, dict(totals), {k: dict(v) for k, v in gates.items()})
    return sorted(out, key=lambda r: (r.rec[:6], r.t, r.rec, r.i))


def kept(rows):
    return [r for r in rows if r.status == "kept"]


def counts(label, rows):
    print(
        "counts",
        label,
        len(rows),
        len({r.rec[:5] for r in rows}),
        dict(Counter(r.kind for r in rows)),
        "lead >=100ms",
        sum(r.early and r.margin <= -T // 10 for r in rows),
    )


def evaluate(label, rows, audit, target="y", dev=False):
    first = [r for r in rows if r.rec[:5] in EARLY]
    days = sorted({r.rec[:5] for r in rows if (r.rec[:5] in EARLY) == dev})
    rng = np.random.default_rng(1225)
    scores, controls = [], []
    for day in days:
        train = [r for r in first if r.rec[:5] != day]
        test = [r for r in rows if r.rec[:5] == day]
        if len({getattr(r, target) for r in train}) < 2:
            print(label, day, "no fit")
            continue
        own, ctx = (source.prior.forecast(train, test, f, target) for f in ("own", "both"))
        y = np.array([getattr(r, target) for r in test])
        rise = np.array([r.rise for r in test])
        old = np.array([r.old for r in test])

        def update(flags):
            return ctx + log(1.5) * (flags - 0.5)

        pred = source.prior.logistic(np.stack([own, ctx, update(rise), update(old)]))
        err = (y - pred) ** 2
        scores.append(err.mean(axis=1))
        by_tag = defaultdict(list)
        for i, r in enumerate(test):
            if audit:
                print(json.dumps(dict(**vars(r), run=label, p=pred[:, i].tolist())), file=audit)
            by_tag[r.rec[:6]].append(i)
        shifted = np.empty((999, len(test)))
        for idx in by_tag.values():
            offsets = rng.integers(len(idx), size=(999, 1))
            shifted[:, idx] = rise[idx][(np.arange(len(idx)) - offsets) % len(idx)]
        controls.append((err[1] - (y - source.prior.logistic(update(shifted))) ** 2).mean(axis=1))
        print(label, day, len(test), sum(y), int(y @ rise), sum(rise), source.rounded(scores[-1]))
    if scores:
        avg = np.mean(scores, axis=0)
        diff = np.array([r[1] - r[2] for r in scores])
        drop = (sum(diff) - diff) / (len(scores) - 1) if len(scores) > 1 else [np.nan]
        print(
            label,
            "equal",
            len(scores),
            source.rounded(avg),
            "gain",
            round(float(diff.mean()), 8),
            "wins",
            sum(diff > 0),
            "delete",
            source.rounded([min(drop), max(drop)]),
            "shifts",
            sum(np.mean(controls, axis=0) >= diff.mean() - 1e-12),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--audit", type=argparse.FileType("x"))
    args = parser.parse_args()
    files = {}
    for line in (HERE / "dive-depth.sha256").read_text().splitlines():
        h, name = line.split()
        if name.startswith("S06/"):
            files["sw" + Path(name).name[5:9]] = source.checked(args.root / name, h)
    tables, lengths = source.sources(args.root)
    main_calls = calls(tables["S19A"])
    assert len(files) == 23 and set(files) == {r[:6] for r in main_calls}
    full = select("main", main_calls, lengths, files)
    main_rows = kept(full)
    for name in ("early", "late"):
        counts(name, [r for r in main_rows if (r.rec[:5] in EARLY) == (name == "early")])
    print("day n target target_with_rise rise B_only context current earlier")
    evaluate("development", main_rows, args.audit, dev=True)
    evaluate("test", main_rows, args.audit)
    evaluate("overlap", main_rows, args.audit, target="early")
    evaluate("no-right", full, args.audit)
    evaluate("no-entry", [r for r in main_rows if not r.early], args.audit)
    for tenth in (-1, 1):
        label = f"clock{tenth:+d}"
        moved = kept(select(label, main_calls, lengths, files, tenth * T // 10))
        evaluate(label, moved, args.audit)
    for label in ("S19A", "S01", "S81A", "S04", "May-trim"):
        rows = kept(select(label, calls(tables["S04" if label == "May-trim" else label]), lengths))
        counts(label, rows)
        if args.audit:
            for r in rows:
                print(json.dumps(dict(**vars(r), run=label)), file=args.audit)


if __name__ == "__main__":
    main()
