"""Second implementation: read original rows, issue on clipped histories, solve via potentials."""

import csv
import math
import runpy
import sys
from collections import defaultdict
from dataclasses import replace
from decimal import Decimal
from itertools import accumulate, pairwise, takewhile
from pathlib import Path
from typing import NamedTuple

import numpy as np
import xlrd

api = runpy.run_path(str(Path(__file__).with_name("duet.py")))


def ensure(cond, context):
    if not cond:
        raise AssertionError(context)


class Mark(NamedTuple):
    f: str
    line: int
    start: int
    role: int
    gaps: tuple
    end: int


def us(x):
    return round(Decimal(str(x)) * 10**6)


def raw(root):
    d = defaultdict(list)
    for filename in ("dialogues.csv", "retag.csv"):
        with (root / filename).open(encoding="utf-8-sig", newline="") as fp:
            rows = csv.reader(fp)
            header = next(rows)
            for line, v in enumerate(rows, 2):
                rec = v[header.index("REC")]
                tag = rec[2:6]
                if tag in {"091b", "097a", "100b", "115b", "133b", "134a"}:
                    part = "later" if filename == "dialogues.csv" else "retag"
                elif tag == "103a" and filename == "retag.csv":
                    part = "extra"
                elif (
                    tag in {"061b", "078a", "085a", "090a", "106a", "114b", "119a"}
                    and filename == "dialogues.csv"
                ):
                    part = "fit"
                else:
                    continue
                t = us(v[header.index("TsTo")])
                j = header.index("ICI1")
                n = int(v[header.index("nClicks")])
                gs = tuple(map(us, v[j : j + n - 1]))
                end = t + (
                    us(v[header.index("Duration")]) if gs and min(gs) <= 0 else sum(gs)
                )
                d[part, rec].append(
                    Mark(rec, line, t, int(v[header.index("Whale")]), gs, end)
                )
    for tag, nums in [("140a", [2, 3, 15, 16]), ("143a", [1, 2, 3, 4, 5, 6, 7, 9])]:
        for i in nums:
            rec = f"sw{tag}_Coda_{i}"
            book = xlrd.open_workbook(str(root / "may" / (rec + ".xls")))
            sheet = book.sheets()[0]
            for j in range(1, sheet.nrows):
                stamps = sorted(
                    us(cell.value) for cell in sheet.row(j)[4:] if cell.value != ""
                )
                g = tuple(map(int, np.diff(stamps)))
                d["may", rec].append(
                    Mark(
                        rec,
                        j + 1,
                        stamps[0],
                        int(sheet.cell_value(j, 1)),
                        g,
                        stamps[-1],
                    )
                )
    return {k: sorted(v, key=lambda x: (x.start, x.line)) for k, v in d.items()}


class Trial(NamedTuple):
    key: tuple
    features: tuple
    match: bool
    returns: tuple
    y: tuple
    lag: int

    @property
    def day(self):
        return self.key[0][:6]


def visible_clicks(start, gaps, decision):
    valid = takewhile(lambda gap: gap > 0, gaps)
    return takewhile(lambda t: t <= decision, accumulate(valid, initial=start))


def independently(marks, part, delta=0, space=False):
    result = []
    for (k, rec), clip in sorted(marks.items()):
        if k != part:
            continue
        ordered = sorted(
            [m._replace(start=m.start + delta) if m.role == 1 else m for m in clip],
            key=lambda e: (e.start, e.line),
        )
        by_time = defaultdict(list)
        for e in ordered:
            by_time[e.start].append(e)
        starts = sorted(by_time)
        reserved = -math.inf
        for j, t in enumerate(starts[1:]):
            s = starts[j]
            if (space and s <= reserved) or len(by_time[s]) + len(by_time[t]) != 2:
                continue
            a, b = by_time[s][0], by_time[t][0]
            if a.role == b.role or t - s <= 20000 or t - s > 1500000:
                continue
            end = t + 600000
            if any(not e.gaps or not 20000 <= e.gaps[0] <= 600000 for e in [a, b]):
                continue
            known = [e for e in ordered if e.start <= end]
            if any(e.start > t and e.role in {a.role, b.role} for e in known):
                continue
            base = []
            for e in [a, b]:
                prev = [z for z in known if z.start < e.start and z.role == e.role]
                if any(
                    click >= e.start
                    for z in prev
                    for click in visible_clicks(z.start, z.gaps, end)
                ):
                    break
                gap = e.start - max([e.start - 10000000] + [z.start for z in prev])
                base.append(
                    (
                        (end - e.start) * 1.0 / 1000000,
                        math.log(e.gaps[0] / 1000000),
                        math.log(gap / 1000000),
                        min(sum(e.start - z.start < 10000000 for z in prev), 4),
                        int(e.role == 1),
                    )
                )
            if len(base) < 2:
                continue
            count = (min(12, sum(end - e.start < 10000000 for e in known)),)
            same = 5 * a.gaps[0] <= 6 * b.gaps[0] and 5 * b.gaps[0] <= 6 * a.gaps[0]
            reserved = end + 8000000
            out = []
            bins = []
            for e in (a, b):
                target = min(
                    (
                        (z.start, z.line)
                        for z in ordered
                        if z.role == e.role and 0 < z.start - end <= 8000000
                    ),
                    default=None,
                )
                out.append(target[1] if target else None)
                bins.append(
                    math.ceil((target[0] - end) / 250000) - 1 if target else None
                )
            result.append(
                Trial(
                    (rec, a.line, b.line),
                    (base[0] + base[1] + count, base[1] + base[0] + count),
                    same,
                    tuple(out),
                    tuple(bins),
                    t - s,
                )
            )
    return result


def crop(call, decision):
    clicks = visible_clicks(call.t, call.g, decision)
    gaps = tuple(t - s for s, t in pairwise(clicks))
    return replace(call, g=gaps, dur=sum(gaps))


def compare(marks, clips, name, delta=0, space=False):
    left = independently(marks, name, delta, space)
    right = api["build"](clips, delta=delta, space=space)
    ensure(len(left) == len(right) == len({r.key for r in left}), name)
    for x, y in zip(left, right, strict=True):
        ensure(
            (x.key, x.match, x.returns, x.y, x.lag)
            == (
                y.key,
                y.same,
                tuple(z.i if z else None for z in y.future),
                y.ij,
                y.b.t - y.a.t,
            ),
            x.key,
        )
        np.testing.assert_allclose(x.features, y.x, rtol=0, atol=1e-14)
    candidates = 0
    if not delta and not space:
        for seq in clips:
            for k, (a, b) in enumerate(pairwise(seq)):
                key = (a.rec, a.i, b.i)
                decision = b.t + 600000
                prefix = [crop(c, decision) for c in seq if c.t <= decision]
                full = api["issue"](seq, k)
                cropped = api["issue"](prefix, k)
                ensure((full is None) == (cropped is None), ("eligibility", key))
                if full is not None:
                    ensure(full.key == cropped.key == key, key)
                    ensure(full.x == cropped.x and full.same == cropped.same, key)
                candidates += 1
    return (
        [q for q in left if None not in q.returns],
        api["eligible"](right),
        len(left),
        candidates,
    )


def probabilities(train, test):
    out = np.zeros((len(test), 2, 32))
    for k in [0, 1]:
        x = np.array([a.features[k] for a in train])
        y = np.array([a.y[k] for a in train])
        variable = np.max(x, axis=0) != np.min(x, axis=0)
        std = np.where(variable, np.sqrt(((x - x.mean(0)) ** 2).mean(0)), 1.0)
        labels = np.arange(32)
        for idx, a in enumerate(test):
            dist = np.linalg.norm((x - a.features[k]) / std, axis=1)
            ix = sorted(range(len(x)), key=dist.__getitem__)[:40]
            bumps = np.exp(-((labels[:, None] - y[ix]) ** 2) / 2)
            out[idx, k] = (0.1 + (bumps / bumps.sum(0)).sum(1)) / (3.2 + len(ix))
    return out


def table(u, v, trial):
    # Construct both physical cycle lengths, not a signed lag correction.
    a0 = 0
    b0 = trial.lag
    decision = b0 + 600000
    returns = decision + np.arange(1, 33) * 250000
    pa, pb = returns - a0, returns - b0
    pace = np.where(abs(pa[:, None] - pb) <= 750000, 2.0, 1.0)
    together = np.where(abs(returns[:, None] - returns) <= 500000, 2.0, 1.0)
    kernel = np.stack([pace, pace * together, pace * together ** (1 + trial.match)])
    b = np.ones((3, 32, 1))
    for _ in range(60):
        a = u[:, None] / (kernel @ b)
        b = v[:, None] / (kernel.transpose(0, 2, 1) @ a)
    return np.concatenate(
        (np.outer(u, v)[None, :, :], a * kernel * b.transpose(0, 2, 1))
    )


def verify(train, test):
    ts, ys = test[:2]
    forecasts = api["forecast"](train[1], ys)
    out = []
    maxerr = 0
    for q, (u, v), f in zip(ts, probabilities(train[0], ts), forecasts, strict=True):
        other = table(u, v, q)
        maxerr = max(maxerr, abs(f.t - other).max())
        ensure(np.max(abs(f.t - other)) < 1e-10, q.key)
        i, j = q.y
        product, pace, duet, extra = np.log2(other[:, i, j])
        win = duet - pace
        left = 0.0
        if i != j:
            p, d = other[1:3] if i < j else other[1:3].transpose(0, 2, 1)
            h, later = sorted([i, j])
            a = p[h, later] / sum(p[h, l2] for l2 in range(h + 1, 32))
            b = d[h, later] / sum(d[h, l2] for l2 in range(h + 1, 32))
            left = math.log2(b / a)
        out.append((q.day, [win, duet - product, extra - duet, win - left, left]))
    return forecasts, out, maxerr


def run(root):
    source = api["data"](root)  # Verifies all input hashes before either reader parses.
    marks = raw(root)
    rows = {}
    for name, clips in source.items():
        ensure(
            sum(len(c) for c in clips)
            == sum(len(z) for (p, _), z in marks.items() if p == name),
            name,
        )
        for c in clips:
            original = marks[name, c[0].rec]
            for e, m in zip(c, original, strict=True):
                ensure((e.rec, e.i, e.t, e.who, e.g, e.t + e.dur) == tuple(m), m.line)
        rows[name] = compare(marks, clips, name)
        trials, scored, issued, candidates = rows[name]
        ensure(candidates == sum(len(c) - 1 for c in clips), name)
        print(
            "raw calls, candidates, issued, complete, different-bin",
            name,
            sum(map(len, clips)),
            candidates,
            issued,
            len(trials),
            sum(t.y[0] != t.y[1] for t in trials),
        )
        for match in (False, True):
            group = [r for r in scored if r.same == match]
            print(
                " match",
                match,
                "complete, same-bin, exact return ties",
                len(group),
                sum(r.ij[0] == r.ij[1] for r in group),
                sum(r.future[0].t == r.future[1].t for r in group),
            )
        if name in ("fit", "later"):
            compare(marks, clips, name, space=True)
    for offset in (-20000, 20000):
        compare(marks, source["later"], "later", offset)
    print(
        "Full and cropped eligibility and features agree for",
        sum(r[3] for r in rows.values()),
        "candidates.",
    )
    print("All locators, outcomes, spaced and offset joins agree.")
    train = rows["fit"]
    for name, test in rows.items():
        if name == "fit":
            runs = []
            for day in sorted({q.day for q in train[0]}):
                hold = [q.day == day for q in train[0]]
                sides = [
                    [
                        [z for z, h in zip(seq, hold, strict=True) if h == which]
                        for seq in train[:2]
                    ]
                    for which in (False, True)
                ]
                runs.append(verify(*sides))
        else:
            runs = [verify(train, test)]
        ff = [f for part, _, _ in runs for f in part]
        byday = defaultdict(list)
        for _, out, _ in runs:
            for day, values in out:
                byday[day].append(values)
        mean = np.mean([np.mean(v, axis=0) for v in byday.values()], axis=0)
        ref = api["scores"](ff)
        derivative = np.mean(
            [
                np.mean([(2 ** v[0] - 1) / math.log(2) for v in values])
                for values in byday.values()
            ]
        )
        print(
            name,
            "mixture derivative at zero, pooled gain",
            f"{derivative:.7f}",
            f"{np.mean([v[0] for u in byday.values() for v in u]):.7f}",
        )
        np.testing.assert_allclose(
            mean,
            [ref[k] for k in ("gain", "base", "extra", "first", "left")],
            rtol=0,
            atol=1e-10,
        )
        print(
            name,
            len(ff),
            "all cells within 1e-10; gain/product-gain/extra/first/remainder",
            *(f"{x:.7f}" for x in mean),
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
