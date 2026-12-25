"""T-958. Printed buzz marks and subsequent displayed fluke strokes."""

from argparse import ArgumentParser
from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import MIN, PANELS, read

DAYS = ("222", "228")
SHIFTS = (-300, -120, -60, 0, 60, 120, 300)
EPS = 1e-12  # numerical ties


def count(seq, t, lo, hi):
    return bisect_left(seq, t + hi * MIN) - bisect_left(seq, t + lo * MIN)


def alignment(tag, panels):
    """Read the same grid points at all offsets. Never use the best lag to retime."""
    sound, motion = panels[tag]
    start, length = PANELS[tag][:2]
    other, other_length = PANELS[tag[:3] + ("b" if tag[-1] == "a" else "a")][:2]
    diffs = []
    for i in range(0, length, 4):
        if not other <= start + i < other + other_length:
            continue
        t = i * MIN
        if t >= motion.end or i < 12 or (i + 12) * MIN >= sound.end:
            continue
        b = motion.before(t)
        a = [sound.before(t + k * MIN) for k in range(-12, 13)]
        if b is not None and None not in a:
            diffs.append([abs(z - b) for z in a])
    if not diffs:
        return dict(n=0, passed=False)
    med = [median(x) for x in zip(*diffs)]
    best = [i - 12 for i, v in enumerate(med) if abs(v - min(med)) <= EPS]
    ok = (
        len(diffs) >= 20
        and med[12] < min(100, med[0], med[-1])
        and max(map(abs, best)) <= 2
        and all(p.audit["continuous"] for p in panels[tag])
    )
    return dict(n=len(diffs), median_m=med, best_min=best, passed=ok)


@dataclass
class Row:
    tag: str
    grid: int
    hour: int
    own: list
    extra: list
    flag: int
    future: int
    rate: float
    follow: bool
    prior_change: float
    recent_buzz: bool


def blocks(marks, t, names, n):
    return [int(count(marks[key], t, i, i + 4) > 0) for key in names for i in range(-4 * n, 0, 4)]


def movement(strokes, t, now, four, twelve):
    rates = [count(strokes, t, i, i + 4) / 4 for i in (-12, -8, -4)]
    return rates + [now, now - four, now - twelve, abs(now - four)]


def direction(panels, tag, shift=0, grid=0, capped=False):
    start, length = PANELS[tag][:2]
    side = int(tag.endswith("b"))
    a = tag[:3] + ("b" if tag[-1] == "a" else "a")
    other, duration = PANELS[a][:2]
    start = start * MIN + side * shift * 1000
    other = other * MIN + (1 - side) * shift * 1000
    sa, ma = panels[a]
    sb, mb = panels[tag]
    am, bm = sa.marks, sb.marks
    frames = min(sa.end, ma.end), min(sb.end, mb.end)

    def fills(panel):
        z = panel.marks["stroke"]
        return (
            [x for i, x in enumerate(z) if not i or x // MIN != z[i - 1] // MIN] if capped else z
        )

    za, zb = fills(ma), fills(mb)
    rows, audit = [], Counter()
    for k, i in enumerate(range(grid, length, 4)):
        audit["grid"] += 1
        t = i * MIN  # elapsed on B
        u = t + start - other  # same nominal decision on A
        if min(u, t) < 28 * MIN or t + 24 * MIN > length * MIN or u + 24 * MIN > duration * MIN:
            audit["duration"] += 1
            continue
        if u + 24 * MIN > frames[0] or t + 24 * MIN > frames[1]:
            audit["frame"] += 1
            continue
        if not count(am["search"], u, -20, -16):
            audit["no_search"] += 1
            continue
        bd = [mb.before(t - m * MIN) for m in (0, 4, 12, 16)]
        ad = [ma.before(u - m * MIN) for m in (16, 20, 28)]
        if None in bd + ad:
            audit["no_depth"] += 1
            continue
        if bd[0] < 100:
            audit["shallow"] += 1
            continue
        own = movement(zb, t, *bd[:3]) + blocks(bm, t, ("search", "buzz", "coda"), 7)
        cutoff = u - 16 * MIN
        angle = 2 * np.pi * ((start + t) % (1440 * MIN)) / (1440 * MIN)
        extra = (
            movement(za, cutoff, *ad)
            + [abs(ad[0] - bd[-1])]
            + blocks(am, cutoff, ("search", "coda"), 3)
            + blocks(am, cutoff - 4 * MIN, ("buzz",), 2)
            + [np.sin(angle), np.cos(angle)]
        )
        y = count(zb, t, 0, 4) / 4
        flag = int(count(am["buzz"], u, -20, -16) > 0)
        future = int(count(am["buzz"], u, 20, 24) > 0)
        prior = (count(zb, t, -24, -20) - count(zb, t, -28, -24)) / 4
        rows.append(
            Row(
                tag,
                k,
                (start + t) // (60 * MIN) % 24,
                own,
                extra,
                flag,
                future,
                y,
                bool(count(mb.x, t, 0, 4)),
                prior,
                bool(count(am["buzz"], u, -24, -20)),
            )
        )
    audit["kept"] = len(rows)
    assert sum(audit.values()) == 2 * audit["grid"]
    return rows, audit


def ridge(x, y, test):
    """Fit one or more outcomes using only training rows."""
    keep = np.ptp(x, axis=0) > 0
    x = x[:, keep]
    mu, sd = x.mean(axis=0), x.std(axis=0)
    z = (x - mu) / sd
    base = y.mean(axis=0)
    slopes = np.linalg.solve(z.T @ z + 30 * np.eye(len(mu)), z.T @ (y - base))
    return base + ((test[:, keep] - mu) / sd) @ slopes


@dataclass
class Prediction:
    rows: list
    error: np.ndarray  # observed minus shared forecast
    r: np.ndarray  # observed A buzz minus predicted chance
    losses: np.ndarray

    def subset(self, condition):
        mask = np.array([condition(x) for x in self.rows], dtype=bool)
        return Prediction(
            [x for x in self.rows if condition(x)],
            self.error[mask],
            self.r[mask],
            self.losses[mask],
        )

    def gain(self):
        return (self.losses[:, 1] - self.losses[:, 2]).mean()


def evaluate(panels, shifts=(0, 0), omit_strokes=False, **options):
    rows, audit, pred = {}, {}, {}
    for day, shift in zip(DAYS, shifts):
        for tag in (day + "a", day + "b"):
            rows[tag], audit[tag] = direction(panels, tag, shift, **options)
    support = {k: [sum(x.flag == g for x in group) for g in (0, 1)] for k, group in rows.items()}
    valid = all(min(v) > 0 for v in support.values())
    for d in DAYS:
        totals = np.add(support[d + "a"], support[d + "b"])
        valid = valid and min(totals) >= 5 and sum(totals) >= 20

    def data(seq):
        # First three extras are A’s past stroke rates. The independent reader
        # initially omitted them. Keep that interpretation as a sensitivity.
        first = 3 if omit_strokes else 0
        return (
            np.array([v.own for v in seq]),
            np.array([v.own + v.extra[first:] for v in seq]),
            np.array([[v.rate, v.flag, v.future] for v in seq]),
        )

    for k, seq in rows.items():
        train = [v for j in rows if j[:3] != k[:3] for v in rows[j]]
        if not seq or not train:
            continue
        b, c, y = data(train)
        bt, ct, truth = data(seq)
        own = ridge(b, y[:, 0], bt)
        shared, p, q = ridge(c, y, ct).T
        actual, flag, future = truth.T
        r, f = flag - p.clip(0, 1), future - q.clip(0, 1)
        estimates = np.array(
            [own, shared, shared + 0.5 * r, shared - 0.5 * r, shared + 0.5 * f]
        ).T
        pred[k] = Prediction(seq, actual - shared, r, (actual[:, None] - estimates) ** 2)
    return pred, support, bool(valid), audit


def summary(blocks):
    """Average within wearer, then across wearers in one date."""
    used = [p for p in blocks if p.rows]
    if not used:
        return None
    loss = np.mean([p.losses.mean(axis=0) for p in used], axis=0)
    er = np.mean([np.mean(p.error * p.r) for p in used])
    rr = np.mean([np.mean(p.r**2) for p in used])
    b = max(er, 0) / rr if rr else 0
    gain = loss[1] - loss[2]
    assert abs(gain - er + 0.25 * rr) < 1e-9
    return dict(
        n=sum(len(p.rows) for p in used),
        mse=loss.tolist(),
        gain=gain,
        best_b=b,
        ceiling=2 * b * er - b * b * rr,
    )


def by_wearer(p, details):
    out = summary([p])
    delta = p.losses[:, 1] - p.losses[:, 2]
    win, tie = int(sum(delta > EPS)), int(sum(abs(delta) <= EPS))
    out["win_tie_loss"] = [win, tie, len(delta) - win - tie]
    for flag in (0, 1):
        group = [v for v in p.rows if v.flag == flag]
        if group:
            out["buzz" if flag else "no_buzz"] = dict(
                n=len(group),
                missing=sum(not v.follow for v in group),
                rate=np.mean([v.rate for v in group]),
                prior_change=np.mean([v.prior_change for v in group]),
            )
    worst = int(np.argmin(delta))
    if delta[worst] < -EPS:
        v = p.rows[worst]
        baseline = v.rate - p.error[worst]
        out["worst"] = dict(
            k=v.grid,
            buzz=v.flag,
            rate=v.rate,
            shared=baseline,
            updated=baseline + 0.5 * p.r[worst],
            gain=delta[worst],
        )
    if details:
        out["misses"] = [[v.grid, g] for v, g in zip(p.rows, delta) if g < -EPS]
    return out


def rotations(pred):
    """Each possible shift has a fixed gain. Draw one index per tag per draw."""
    if len(pred) < 4:
        return None
    values = []
    for name in sorted(pred):
        p = pred[name]
        curve = [
            np.mean(np.roll(p.r, j) * p.error) - 0.25 * np.mean(p.r**2)
            for j in range(len(p.rows))
        ]
        assert abs(curve[0] - p.gain()) < 1e-9
        values.append(curve)
    actual = np.mean([v[0] for v in values])
    rng = np.random.Generator(np.random.PCG64(42))
    draws = np.array([np.mean([v[rng.integers(len(v))] for v in values]) for _ in range(1999)])
    # Verification after two Monte Carlo implementations differed. Each
    # pair of date-level sums represents one equally likely set of shifts.
    left = np.add.outer(*values[:2]).ravel()
    right = np.sort(np.add.outer(*values[2:]).ravel())
    total = len(left) * len(right)
    below = int(np.searchsorted(right, 4 * (actual - EPS) - left).sum())
    return dict(
        exact_at_least=total - below,
        possible=total,
        actual=actual,
        mean=draws.mean(),
        tail=(1 + sum(draws >= actual - EPS)) / 2000,
        central95=np.quantile(draws, [0.025, 0.975]).tolist(),
    )


def date_scores(pred, keep=lambda x: True):
    return {
        d: summary([p.subset(keep) for name, p in pred.items() if name.startswith(d)])
        for d in DAYS
    }


def compact(full):
    """Keep the clock summary small. --details returns every setting and omission."""
    clocks = list(full["clocks"].values())

    def both(test):
        return sum(all(test(r) for r in c["scores"].values()) for c in clocks)

    if any(r is None for c in clocks for r in c["scores"].values()):
        return full
    summary = dict(
        trials=len(clocks),
        eligible=sum(c["supported"] for c in clocks),
        positive=both(lambda r: r["gain"] > 0),
        reaches_one_percent=both(lambda r: r["gain"] >= 0.01 * r["mse"][1]),
        beats_B=both(lambda r: r["mse"][2] < r["mse"][0]),
    )
    for d in DAYS:
        group = [c["scores"][d] for c in clocks]
        gains = [r["gain"] for r in group]
        summary[d] = dict(
            n_range=[min(r["n"] for r in group), max(r["n"] for r in group)],
            gain_range=[min(gains), max(gains)],
            positive=sum(1 for v in gains if v > 0),
            max_percent=max(100 * r["gain"] / r["mse"][1] for r in group),
        )
    full["clocks"] = summary
    return full


def report(panels, details, omit_strokes=False):
    checks = {tag: alignment(tag, panels) for tag in PANELS}
    pred, support, valid, audit = evaluate(panels, omit_strokes=omit_strokes)
    primary = date_scores(pred)
    control = rotations(pred)
    out = dict(
        figures={k: [p.audit for p in v] for k, v in panels.items()},
        alignment=checks,
        exclusions=audit,
        no_buzz_buzz=support,
        supported=valid,
        order=["B", "shared", "buzz", "opposite", "future"],
        dates=primary,
        wearer={k: by_wearer(p, details) for k, p in pred.items()},
        rotation=control,
    )

    def variant(**kwargs):
        predictions, counts, eligible, _ = evaluate(panels, omit_strokes=omit_strokes, **kwargs)
        return dict(counts=counts, supported=eligible, scores=date_scores(predictions))

    out["grid"] = variant(grid=2)
    out["capped"] = variant(capped=True)
    out["clocks"] = {f"{a},{b}": variant(shifts=(a, b)) for a, b in product(SHIFTS, repeat=2)}
    assert out["clocks"]["0,0"]["scores"] == primary
    out["subsets"] = {
        "follow": date_scores(pred, lambda v: v.follow),
        "not_rising": date_scores(pred, lambda v: v.own[2] <= v.own[1]),
        "new_block": date_scores(pred, lambda v: not v.recent_buzz),
        "afternoon": date_scores(pred, lambda v: 13 <= v.hour < 18),
    }
    out["omit"] = {}
    for day in DAYS:
        who = [k for k in pred if k.startswith(day)]
        hours = sorted({v.hour for k in who for v in pred[k].rows})
        for k in who:
            out["omit"][k] = date_scores(pred, lambda v: v.tag != k)[day]
        for h in hours:
            out["omit"][f"{day}-{h:02}"] = date_scores(pred, lambda v: v.hour != h)[day]
    if not valid:
        verdict = "inconclusive: support"
    elif not all(c["passed"] for c in checks.values()):
        verdict = "inconclusive: alignment"
    elif any(r["gain"] <= 0 for r in primary.values()):
        verdict = "retire specified update on drawings"
    else:

        def positive(r):
            return r is not None and r["gain"] > 0

        ok = all(
            r["mse"][2] <= 0.99 * r["mse"][1] and r["mse"][2] < min(r["mse"][0], r["mse"][4])
            for r in primary.values()
        )
        ok &= control["tail"] <= 0.05
        ok &= all(
            x["supported"] and all(map(positive, x["scores"].values()))
            for x in (out["grid"], *out["clocks"].values())
        )
        ok &= all(positive(v) for s in out["subsets"].values() for v in s.values())
        ok &= all(map(positive, out["omit"].values()))
        verdict = "candidate on drawings" if ok else "inconclusive: guards"
    return dict(verdict=verdict, **out)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep the input checks enabled")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("thesis", type=Path)
    parser.add_argument(
        "--details", action="store_true", help="include every clock setting and missed grid index"
    )
    parser.add_argument(
        "--without-a-strokes",
        action="store_true",
        help="reproduce the second reader’s initial comparison (post-score check)",
    )
    args = parser.parse_args()
    result = report(read(args.thesis), args.details, args.without_a_strokes)
    if args.without_a_strokes:
        result["sensitivity"] = "A motion features exclude prior stroke rates"
    print(json.dumps(result if args.details else compact(result), indent=2, allow_nan=False))
