"""Compare past and future other onsets on the same wearer starts.

Independent implementation of the selection and score from @Takexito's
#737 at b7d2e927. See onset-direction-plan.md. NumPy, Python 3.11+.
"""

import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, combinations, product
from math import exp, log1p
from pathlib import Path

import numpy as np

DATES = "S01/DominicaCodas.csv"
MARKS = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
PINS = {
    DATES: "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    MARKS: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
S = 10**22


def clock(s):
    t = Decimal(s) * S
    if t != int(t):
        raise ValueError(f"Unexpected time precision {s}")
    return int(t)


@dataclass(frozen=True)
class Call:
    line: int
    tag: str
    rec: str
    focal: str
    n: int
    gaps: tuple
    clicks: tuple

    @property
    def start(self):
        return self.clicks[0]

    @property
    def last(self):
        return self.clicks[-1]

    @property
    def complete(self):
        return self.n <= 40 and len(self.clicks) == self.n


def rows(root, name):
    with (root / name).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"Check input {name}")
    with (root / name).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def inputs(root):
    lookup = {}
    for row in rows(root, DATES):
        d, m, y = map(int, row["Date"].replace("/", "-").split("-"))
        lookup[row["codaNUM2018"]] = f"{y:04d}-{m:02d}-{d:02d}"
    tags, votes = defaultdict(list), defaultdict(Counter)
    for i, row in enumerate(rows(root, MARKS), 2):
        tag = row["Tag"]
        if day := lookup.get(row["codaNUM2018"]):
            votes[tag][day] += 1
        n = int(row["nClicks"])
        gaps = tuple(clock(row[f"ICI{k}"]) for k in range(1, min(n, 41)))
        stop = next((j for j, g in enumerate(gaps) if g <= 0), len(gaps))
        clicks = tuple(accumulate(gaps[:stop], initial=clock(row["TsTo"])))
        tags[tag].append(Call(i, tag, row["REC"], row["Focal"], n, gaps, clicks))
    dates = {tag: votes[tag].most_common(1)[0][0] for tag in tags}
    # Screen the whole date before splitting. Keep both ends of every conflict.
    pools = defaultdict(list)
    for tag, calls in tags.items():
        calls.sort(key=lambda c: (c.start, c.line))
        for c in calls:
            pools[dates[tag], c.n].append(c)
    flags = set()
    for pool in pools.values():
        for a, b in combinations(pool, 2):
            if (
                a.tag != b.tag
                and "1.0" in (a.focal, b.focal)
                and all(
                    abs(x - y) <= S // 500 for x, y in zip(a.gaps, b.gaps, strict=True)
                )
            ):
                flags.update([a.line, b.line])
    return tags, dates, flags


@dataclass(frozen=True)
class Interval:
    origin: Call
    prior: int
    length: int
    target: int | None


def intervals(calls, flags, flow):
    wear = [c for c in calls if c.focal == "1.0"]
    if not wear:
        flow["unknown"] += sum(not c.focal for c in calls)
        return []
    # All rows in a connected run share its terminal time.
    end = {}
    run = []
    right = -(10**40)
    for c in calls:
        if c.start > right + 30 * S:
            end.update((v.line, right) for v in run)
            run = []
        run.append(c)
        right = max(right, c.last)
    end.update((v.line, right) for v in run)
    blocked = [c.last for c in calls if c.focal == "0.0" and not c.complete]
    flagged = [c for c in calls if c.line in flags]
    out = []
    for i, c in enumerate(wear):
        u = c.last
        nxt = wear[i + 1] if i + 1 < len(wear) else None
        if not c.complete:
            flow["incomplete"] += 1
        elif any(v.start <= u and v.last >= u - 60 * S for v in flagged):
            flow["duplicate"] += 1
        elif nxt and nxt.start <= u:
            flow["overlap"] += 1
        elif any(t <= u < t + 7 * S for t in blocked):
            flow["blocked"] += 1
        else:
            limit = min(end[c.line], u + 60 * S)
            censor = min([v.start for v in flagged if v.start > u], default=limit + 1)
            block = min([t for t in blocked if t > u], default=limit + 1)
            stop = min(limit, block, censor)
            target = None
            if nxt and nxt.start <= stop and nxt.start < censor:
                stop, target = nxt.start, nxt.line
            if stop == u:
                flow["zero"] += 1
                continue
            flow["events" if target else "censored"] += 1
            prior = min(c.start - wear[i - 1].start, 60 * S) if i else 60 * S
            out.append(Interval(c, prior, stop - u, target))
    return out


def count(a, lo, hi):
    """Number in (lo,hi]."""
    return bisect_right(a, hi) - bisect_right(a, lo)


def timeline(calls, flags, mode):
    wear = [c for c in calls if c.focal == "1.0"]
    other = [c for c in calls if c.focal == "0.0"]
    starts = [c.start for c in other]
    ends = sorted(c.last for c in other if c.complete)
    own = sorted(c.last for c in wear if c.complete and c.line not in flags)
    cue = starts
    if mode == "unshared":
        train = sorted(x for c in wear for x in c.clicks)
        tol = S // 1000
        cue = [
            c.start
            for c in other
            if not any(
                bisect_left(train, t - tol) < bisect_right(train, t + tol)
                for t in c.clicks
            )
        ]
    bounds = {}
    for c in calls:
        a, b = bounds.get(c.rec, (c.start, c.last))
        bounds[c.rec] = (min(a, c.start), max(b, c.last))

    def features(v, elapsed):
        t = v.origin.last + elapsed
        if mode == "excerpt":
            a, b = bounds[v.origin.rec]
            if t - S < a or t + S > b:
                return None
        gap = 0 if mode == "reference" else S // 5
        past = count(cue, t - S, t - gap) > 0
        future = mode != "reference" and bisect_left(cue, t + S) > bisect_left(
            cue, t + gap
        )
        original = mode in ("reference", "at_start")
        h = t if original else t - S
        x = (
            past,
            future,
            count(ends, h - 2 * S, h) > 0,
            log1p(count(ends, h - 60 * S, h - 2 * S)),
            log1p(count(starts, h - 60 * S, h - S if original else h)),
            log1p(count(own, h - 60 * S, h)),
        )
        if original:
            return x
        k = bisect_right(starts, h)
        age = min(h - starts[k - 1], 60 * S) if k else 60 * S
        return (
            *x,
            log1p(age / S),
            log1p((v.origin.last - v.origin.start) / S),
            log1p(v.prior / S),
        )

    return features


def design(tags, dates, flags, mode):
    flow = Counter()
    events = []
    for tag, calls in sorted(tags.items()):
        ivs = intervals(calls, flags, flow)
        features = timeline(calls, flags, mode)
        for v in ivs:
            if not v.target:
                continue
            if mode not in ("reference", "at_start") and v.length < S:
                flow["too early"] += 1
                continue
            case = features(v, v.length)
            if case is None:
                flow["outside bracket"] += 1
                continue
            controls = [
                z
                for w in ivs
                if w.length >= v.length
                and (mode != "excerpt" or w.origin.rec == v.origin.rec)
                if (z := features(w, v.length)) is not None
            ]
            assert case in controls
            events.append(
                (dates[tag], v, np.array(case, float), np.array(controls, float))
            )
    events.sort(key=lambda e: e[0])
    return events, flow


class Risk:
    """Each block contains covariates minus those of its observed event."""

    def __init__(self, events, cols):
        self.x = np.ascontiguousarray(
            np.vstack([r - z for d, v, z, r in events])[:, cols]
        )
        size = [len(r) for d, v, z, r in events]
        self.index = np.repeat(np.arange(len(size)), size)
        self.first = np.cumsum([0] + size[:-1])

    def likelihood(self, beta, fit=False):
        eta = self.x @ beta
        top = np.maximum.reduceat(eta, self.first)
        weight = np.exp(eta - top[self.index])
        norm = np.add.reduceat(weight, self.first)
        if not fit:
            return -top - np.log(norm)
        p = weight / norm[self.index]
        weighted = self.x * p[:, None]
        mean = np.add.reduceat(weighted, self.first, axis=0)
        info = self.x.T @ weighted - mean.T @ mean + np.eye(len(beta))
        return np.linalg.solve(info, -mean.sum(axis=0) - beta)

    def fit(self):
        beta = np.zeros(self.x.shape[1])
        for _ in range(60):
            delta = self.likelihood(beta, True)
            beta += delta
            if np.max(abs(delta)) < 1e-9:
                return beta
        raise ArithmeticError("Newton did not converge")


def compare(events, ref=False, short=False):
    common = list(range(2, len(events[0][2])))
    extra = [[], [0]] if ref else [[], [0], [1], [0, 1]]
    logp = np.zeros((len(events), len(extra)))
    slopes = []
    dates = np.array([d for d, v, z, r in events])
    for k, flags in enumerate(extra):
        cols = common + flags
        if flags and len(flags) == 1 and not short:
            slopes.append(Risk(events, cols).fit()[-1])
        for d in sorted(set(dates)):
            train = [e for e in events if e[0] != d]
            test = [e for e in events if e[0] == d]
            b = Risk(train, cols).fit()
            logp[dates == d, k] = Risk(test, cols).likelihood(b)
    return logp[:, 1:] - logp[:, 0, None], slopes


def summary(mode, events, flow, details):
    x = np.stack([z[:2] for d, v, z, r in events])
    sizes = np.array([len(r) for d, v, z, r in events])
    means = np.stack([r[:, :2].mean(axis=0) for d, v, z, r in events])
    total = Counter(d for d, v, z, r in events)
    lead = min(total, key=lambda d: (-total[d], d))
    ref = mode == "reference"
    print(mode, "selection", dict(flow))
    print(
        "events dates tags non-singleton",
        len(x),
        len(total),
        len({v.origin.tag for d, v, z, r in events}),
        sum(sizes > 1),
    )
    if ref:
        print("original observed and expected", x[:, 0].sum(), means[:, 0].sum())
    else:
        print(
            "observed past mirror both",
            *x.sum(0),
            x.prod(axis=1).sum(),
            "expected",
            *means.sum(0),
        )
    gain, b = compare(events, ref)
    print("pooled slopes", *b, "hazard ratios", *map(exp, b))
    print("mean gains", *gain.mean(axis=0))
    if ref:
        if (
            sum(flow.values()),
            flow["events"],
            flow["censored"],
            x[:, 0].sum(),
            round(means[:, 0].sum(), 2),
            round(gain.mean(), 4),
        ) != (1580, 959, 43, 262, 135.90, 0.0654):
            raise ValueError("Original comparison failed")
        return
    diff = gain[:, 0] - gain[:, 1]
    print(
        "past minus mirror",
        diff.mean(),
        "joint over past and mirror",
        *(gain[:, 2, None] - gain[:, :2]).mean(axis=0),
    )
    sums = []
    wins = 0
    print(
        "date n non-singleton observed past mirror expected past mirror gains past mirror joint difference"
    )
    for d in sorted(total):
        mask = np.array([e[0] == d for e in events])
        sums.append(float(diff[mask].sum()))
        wins += int(total[d] >= 10 and sums[-1] > 0)
        print(
            d,
            total[d],
            sum(sizes[mask] > 1),
            *x[mask].sum(0),
            *means[mask].sum(0),
            *gain[mask].mean(0),
            diff[mask].mean(),
        )
    if details:
        print(
            "case mode date origin target elapsed risk past mirror gains past mirror joint"
        )
        for (d, v, z, r), g in zip(events, gain, strict=True):
            print(
                "case",
                mode,
                d,
                v.origin.line,
                v.target,
                v.length / S,
                len(r),
                int(z[0]),
                int(z[1]),
                *g,
            )
    if mode not in (
        "main",
        "isolated",
        "strict",
        "isolated_restored",
        "strict_restored",
    ):
        return
    # Using subset sums makes an all-positive sign pattern an exact tie.
    tails = sum(
        sum(s for s, flip in zip(sums, bits) if flip) <= 0
        for bits in product([False, True], repeat=len(sums))
    )
    tail = tails / 2 ** len(sums)
    fixed = [
        (sum(sums) - s) / (len(x) - n)
        for s, n in zip(sums, [total[d] for d in sorted(total)])
    ]
    print("delete-date fixed range", min(fixed), max(fixed))
    nd = sum(n >= 10 for n in total.values())
    print("date wins", wins, nd, "sign reference", tails, 2 ** len(sums), tail)
    if nd < 6 or sum(sizes > 1) < 100:
        print("insufficient support")
        return
    omit, _ = compare([e for e in events if e[0] != lead], short=True)
    dropped = (omit[:, 0] - omit[:, 1]).mean()
    print("refit without", lead, "gains", *omit.mean(0), "difference", dropped)
    if mode != "main":
        return
    passed = (
        diff.mean() >= 0.01
        and gain[:, 0].mean() > 0
        and b[0] > 0
        and wins * 2 > nd
        and dropped > 0
        and tail <= 0.05
    )
    print("direction prediction", "passes" if passed else "fails")


def crossed(name, restored, kept):
    """Change the comparison set at test time without moving the fitted slopes."""
    assert all(
        v == w and np.array_equal(z, y)
        for (_, v, z, _), (_, w, y, _) in zip(restored, kept, strict=True)
    )
    dates = np.array([e[0] for e in kept])
    for train_label, training in [("all", restored), ("isolated", kept)]:
        delta = np.zeros((2, len(kept)))
        for d in sorted(set(dates)):
            learn = [e for e in training if e[0] != d]
            for flag in (0, 1):
                cols = [*range(2, len(kept[0][2])), flag]
                beta = Risk(learn, cols).fit()
                for j, panel in enumerate((restored, kept)):
                    test = [e for e in panel if e[0] == d]
                    delta[j, dates == d] += (1 - 2 * flag) * Risk(
                        test, cols
                    ).likelihood(beta)
        switches = np.flatnonzero(delta.prod(axis=0) < 0)
        print(
            "cross",
            name,
            "trained",
            train_label,
            "tested all then isolated",
            *delta.mean(axis=1),
            "switches",
            len(switches),
        )
        if len(switches):
            k = switches[np.argmax(abs(delta[0, switches] - delta[1, switches]))]
            d, v, z, r = kept[k]
            print(
                "switch",
                d,
                v.origin.line,
                v.target,
                "sizes",
                len(restored[k][3]),
                len(r),
                "flags",
                *z[:2],
                "differences",
                *delta[:, k],
            )


def isolation(tags, dates, flags, details):
    """Post hoc check. Keep all controls for a matched baseline on the selected cases."""
    observed = np.zeros(3)
    expected = np.zeros(3)
    panels = {name: [] for name in ["isolated", "strict"]}
    restored = {name: [] for name in panels}
    flow = Counter()
    for tag, calls in sorted(tags.items()):
        ivs = intervals(calls, flags, Counter())
        wear = [c.start for c in calls if c.focal == "1.0"]
        other = [c.start for c in calls if c.focal == "0.0"]
        stop = sorted(
            [c.start for c in calls if c.line in flags]
            + [c.last for c in calls if c.focal == "0.0" and not c.complete]
        )
        bounds = {}
        for c in calls:
            a, b = bounds.get(c.rec, (c.start, c.last))
            bounds[c.rec] = (min(a, c.start), max(b, c.last))
        normal = timeline(calls, flags, "main")
        clean = timeline(calls, flags, "unshared")

        def overlaps(t, other=other, wear=wear):
            past = future = leads = False
            for x in other[bisect_right(other, t - S) : bisect_left(other, t + S)]:
                if abs(t - x) < S // 5:
                    continue
                for y in wear[bisect_right(wear, x - S) : bisect_left(wear, x + S)]:
                    if y != t and abs(y - x) >= S // 5:
                        past |= x < t
                        future |= x > t
                        leads |= t < x < y
            return past, future, leads

        def exclude(w, e, case, bounds=bounds, stop=stop, wear=wear):
            t = w.origin.last + e
            a, b = bounds[w.origin.rec]
            if t - 2 * S < a or t + 2 * S > b:
                return "bracket"
            if bisect_right(stop, t + 2 * S) > bisect_left(stop, t):
                return "censor"
            if bisect_left(wear, t + 2 * S) - bisect_right(wear, t - 2 * S) != int(
                case
            ):
                return "neighbor"
            if not case and w.length < e + 2 * S:
                return "short"
            return None

        for v in ivs:
            e = v.length
            if not v.target or e < S:
                continue
            risk = [w for w in ivs if w.length >= e]
            observed += overlaps(v.origin.last + e)
            expected += np.mean([overlaps(w.origin.last + e) for w in risk], axis=0)
            why = "early" if e < 2 * S else exclude(v, e, True)
            if why:
                flow["event " + why] += 1
                continue
            keep = [v]
            for w in risk:
                if w is v:
                    continue
                if reason := exclude(w, e, False):
                    flow["control " + reason] += 1
                    continue
                keep.append(w)
            flow["controls retained"] += len(keep) - 1
            for name, fn in [("isolated", normal), ("strict", clean)]:
                members = [
                    w
                    for w in keep
                    if name == "isolated" or w.origin.rec == v.origin.rec
                ]
                if len(members) == 1:
                    flow["singleton " + name] += 1
                    continue

                def make(group, tag=tag, v=v, fn=fn, e=e):
                    return (
                        dates[tag],
                        v,
                        np.array(fn(v, e), float),
                        np.array([fn(w, e) for w in group], float),
                    )

                panels[name].append(make(members))
                restored[name].append(make(risk))

    print(
        "overlap past mirror mirror-before-next observed",
        *observed,
        "expected",
        *expected,
    )
    print("isolation exclusions", dict(flow))
    for name, kept in panels.items():
        raw = restored[name]
        thin = np.zeros(2)
        for (_, _, z, r), (_, _, _, k) in zip(raw, kept, strict=True):
            control = (r[:, :2].sum(0) - z[:2]) / (len(r) - 1)
            thin += (z[:2] + (len(k) - 1) * control) / len(k)
        print(name, "uniform thinning expected", *thin)
        for label, group in [(name, kept), (name + "_restored", raw)]:
            group.sort(key=lambda item: item[0])
            if len({d for d, *_ in group}) < 2:
                print(label, "insufficient dates")
                continue
            summary(label, group, Counter(), details)
        if len({e[0] for e in kept}) >= 2:
            crossed(name, raw, kept)


def run(root, details, isolate):
    tags, dates, flags = inputs(root)
    print("flagged", len(flags))
    if len(flags) != 457:
        raise ValueError("Original flags differ")
    for mode in ("reference", "main", "unshared", "excerpt", "at_start"):
        events, flow = design(tags, dates, flags, mode)
        summary(mode, events, flow, details)
    if isolate:
        isolation(tags, dates, flags, details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--isolate", action="store_true")
    args = parser.parse_args()
    run(args.root, args.details, args.isolate)
