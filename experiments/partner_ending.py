"""T02 #1551. Time left at B's third click, with and without A's first two gaps."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, product
import json
from math import log
from pathlib import Path
from statistics import median, mean
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yield_turn as y

S = y.S
MS = S // 1000
MODELS = ("allB", "pairedB", "context", "both")


def clicks(m):
    return list(accumulate(map(y.stamp, m.gaps), initial=y.stamp(m.start)))


def split(rows, key=lambda e: e["rec"][:5]):
    out = defaultdict(list)
    for e in rows:
        out[key(e)].append(e)
    return out


def collect(groups, at=3, limit=3 * S, shift=0, guard=50 * MS):
    """Shift all starts of the target role together, rechecking adjacency."""
    counts = Counter()
    pairs, single = [], []
    for rec, rows in sorted(groups.items()):
        counts["rows"] += len(rows)
        if rec in y.src.OMIT:
            counts["duplicate"] += len(rows)
            continue
        times = {m: clicks(m) for m in rows}
        for m, c in times.items():
            if m.valid and len(c) >= at:
                single.append(
                    dict(
                        rec=rec,
                        line=m.line,
                        own=np.diff(c[:at]).tolist(),
                        target=c[-1] - c[at - 1],
                    )
                )
        for role in sorted({m.role for m in rows}):
            t = {m: c[0] + shift * (m.role == role) for m, c in times.items()}
            g = sorted(rows, key=lambda m: (t[m], m.line))
            freq = Counter(t.values())
            for i, b in enumerate(g):
                if b.role != role:
                    continue
                if not i:
                    counts["first"] += 1
                    continue
                a = g[i - 1]
                if max(freq[t[a]], freq[t[b]]) > 1:
                    counts["tie"] += 1
                elif "?" in (role, a.role):
                    counts["unknown"] += 1
                elif a.role == role:
                    counts["same"] += 1
                elif not (a.valid and b.valid):
                    counts["invalid"] += 1
                elif len(times[b]) < at or len(times[a]) < 3:
                    counts["short"] += 1
                elif limit and t[b] - t[a] > limit:
                    counts["far"] += 1
                elif times[a][2] + guard > times[b][at - 1] + shift:
                    counts["late"] += 1
                elif i + 1 < len(g) and t[g[i + 1]] <= times[b][at - 1] + shift:
                    counts["new"] += 1
                else:
                    counts["kept"] += 1
                    prev = [m for m in g[: i - 1] if t[m] >= t[a] - 15 * S]
                    earlier = [m for m in g[: i - 1] if m.role == role]
                    completed = [
                        (c[1] + shift, c[1] - c[0])
                        for m in earlier
                        if len(c := times[m]) > 1
                        and t[a] - 15 * S <= c[1] + shift < t[a]
                        and c[1] > c[0]
                    ]
                    prior = max(completed, default=(0, 200 * MS))[1]
                    ca, cb = times[a], times[b]
                    pairs.append(
                        dict(
                            rec=rec,
                            line=b.line,
                            a=a.line,
                            roles=[a.role, role],
                            lag=t[b] - t[a],
                            activity=[sum(m.role == role for m in prev), len(prev)],
                            prior=prior,
                            own=np.diff(cb[:at]).tolist(),
                            cue=np.diff(ca[:3]).tolist(),
                            issue=cb[at - 1] + shift,
                            target=cb[-1] - cb[at - 1],
                        )
                    )
    assert counts["rows"] == sum(n for k, n in counts.items() if k != "rows")
    return pairs, single, dict(counts)


def features(e, full):
    base = [log(g / S) for g in e["own"]]
    if not full:
        return base
    return base + [
        log(0.2 + e["lag"] / S),
        *[log(1 + n) for n in e["activity"]],
        log(e["prior"] / S),
        *[log(g / S) for g in e["cue"]],
    ]


def library(rows, full):
    early = sorted(
        (e for e in rows if e["rec"][:5] in y.EARLY), key=lambda e: e["line"]
    )
    return (
        np.array([features(e, full) for e in early]),
        np.array([e["target"] for e in early]),
        np.array([e["rec"][:5] for e in early]),
    )


def models(pairs, single):
    return library(pairs, True), library(single, False)


def predict(e, banks, k=21, weight=0.5):
    """The query needs only the observed prefix, history and date."""

    def distances(bank, full):
        x, target, day = bank
        use = day != e["rec"][:5]
        return (x[use] - features(e, full)) ** 2, target[use]

    def estimate(d, t):
        order = np.argsort(np.round(d, 9), kind="stable")[:k]
        assert len(order) == k
        return int(np.partition(t[order], k // 2)[k // 2])

    paired, single = banks
    d, u = distances(single, False)
    w, v = distances(paired, True)
    own = w[:, :-6].sum(axis=1)
    ctx = own + w[:, -6:-2] @ [0.1, 0.05, 0.05, 0.1]
    both = ctx + weight * w[:, -2:].sum(axis=1)
    return [
        estimate(d.sum(axis=1), u),
        estimate(own, v),
        estimate(ctx, v),
        estimate(both, v),
    ]


def score(rows, banks, **opt):
    for e in rows:
        e["pred"] = predict(e, banks, **opt)
    return rows


def errors(e):
    return [abs(p - e["target"]) for p in e["pred"]]


def average(rows, f):
    return mean(mean(f(e) for e in g) for g in split(rows).values())


def show(name, rows, test=False):
    if not rows:
        print(name, 0)
        return
    groups = split(rows)
    diffs = [
        Fraction(sum(errors(e)[-2] - errors(e)[-1] for e in g), len(g))
        for g in groups.values()
    ]
    mae = [average(rows, lambda e: errors(e)[j]) / MS for j in range(4)]
    print(
        name,
        len(rows),
        len(groups),
        len({e["rec"] for e in rows}),
        sum(e["target"] == 0 for e in rows),
        *[round(v, 3) for v in mae],
        "gain",
        round(float(mean(diffs)) / MS, 3),
        "wins",
        sum(d > 0 for d in diffs),
    )
    if test:
        total = sum(diffs)
        count = sum(
            sum(d * s for d, s in zip(diffs, sign)) >= total
            for sign in product((-1, 1), repeat=len(diffs))
        )
        print(
            "flips",
            count,
            2 ** len(diffs),
            "leave out ms",
            *[
                round(float((total - d) / (len(diffs) - 1)) / MS, 3)
                for d in diffs
                if len(diffs) > 1
            ],
        )
        print(
            "lead ms",
            median(e["target"] for e in rows) / MS,
            "100 ms (hits, equal-date %)",
            *[
                (
                    sum(errors(e)[j] <= 100 * MS for e in rows),
                    round(100 * average(rows, lambda e: errors(e)[j] <= 100 * MS), 2),
                )
                for j in range(4)
            ],
        )


def later(rows):
    return [e for e in rows if e["rec"][:5] not in y.EARLY]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--other", action="store_true")
    parser.add_argument("--log", required=True, type=Path)
    args = parser.parse_args()
    sets = y.sources(args.data, args.other)
    banks = models(*collect(sets["S19A"][0])[:2])
    audit = {}
    print("source n days REC zero", *MODELS, "(date MAE ms)")
    for name, (groups, _, missing) in sets.items():
        if name != "S19A" and not args.other:
            continue
        rows, singles, counts = collect(groups)
        print(
            name,
            len(groups),
            "RECs",
            len(missing),
            "missing focal",
            counts,
            "allB",
            len(singles),
        )
        audit[name] = score(rows, banks)
        for day, g in split(rows).items():
            show(day, g)
        show(name + " early", [e for e in rows if e["rec"][:5] in y.EARLY])
        show(name + " later", later(rows), name == "S19A")
        if name == "S04":
            show("trim", [e for e in rows if e["rec"] not in y.TRIM])
    with args.log.open("x") as f:
        json.dump(audit, f, sort_keys=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
