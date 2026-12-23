"""T02 #1513. The next interval of a later-starting coda in an overlap."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, product
import json
from pathlib import Path
from statistics import mean
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yield_turn as y  # #1413, pinned data and local role labels

MS = y.S // 1000
EARLY = y.EARLY


def clicks(m):
    return list(accumulate(map(y.stamp, m.gaps), initial=y.stamp(m.start)))


def bank(groups):
    by = defaultdict(list)
    for rec, rows in groups.items():
        if rec[:5] in EARLY:
            for m in rows:
                if m.valid:
                    g = list(map(y.stamp, m.gaps))
                    for j in range(2, len(g)):
                        by[j].append((m.line, rec[:5], g[j], *g[:j]))
    result = {}
    for j, rows in by.items():
        lines, days, nexts, *features = zip(*sorted(rows))
        result[j] = (np.array(days), np.array(nexts), np.log(np.array(features).T))
    return result


def self_gap(ref, day, prefix):
    """Call on B's prefix only. Training rows already sorted by source line."""
    gaps = np.diff(prefix)
    if len(gaps) in ref:
        dates, answers, x = ref[len(gaps)]
        dist = ((x - np.log(gaps)) ** 2).sum(axis=1)
        candidates = np.flatnonzero(dates != day)
        ix = candidates[np.argsort(dist[candidates], kind="stable")[:21]]
        if len(ix):
            return int(np.median(answers[ix]))
    return int(gaps[-1])


def forecast(ref, day, a, b):
    # a has already been truncated at the lead cutoff. b ends at issue.
    t = b[-1]
    if len(a) < 3 or not (b[0] < a[-1] and 50 * MS <= t - a[-1] <= 350 * MS):
        return
    return dict(
        base=self_gap(ref, day, b),
        last=b[-1] - b[-2],
        cue=a[-1] - a[-2],
        old=a[-2] - a[-3],
        tick=t,
        cut=a[-1],
        k=len(a) - 1,
    )


def collect(dataset, ref, shift=0):
    groups, _, missing = dataset
    disputed = y.src.disputed([m for g in groups.values() for m in g]) | missing
    c = Counter()
    events = []
    for rec, rows in sorted(groups.items()):
        c["marks"] += len(rows)
        if rec in y.src.OMIT:
            c["duplicate"] += len(rows)
            continue
        g = sorted(rows, key=lambda m: m.start)
        marks = [clicks(m) for m in g]
        freq = Counter(z[0] for z in marks)
        for i in range(1, len(g)):
            c["adjacent"] += 1
            r, s = g[i - 1 : i + 1]
            a = [u + shift for u in marks[i - 1]]
            b = marks[i]
            if not r.valid or not s.valid or "?" in (r.role, s.role):
                c["invalid_or_unknown"] += 1
                continue
            if r.role == s.role:
                c["same"] += 1
                continue
            if not a[0] < b[0] < a[-1]:
                c["no_overlap"] += 1
                continue
            c["overlaps"] += 1
            if freq[marks[i - 1][0]] > 1 or freq[b[0]] > 1:
                c["ties"] += 1
                continue
            c["accepted"] += 1
            # Retrospective strict screen for the complete pair only.
            separate = all(abs(u - v) > 2 * MS for u, v in product(a, b))
            alone = not any(
                q[0] <= max(a[-1], b[-1]) and q[-1] >= a[0]
                for n, q in enumerate(marks)
                if n not in (i - 1, i)
            )
            clean = separate and alone and r not in disputed and s not in disputed
            c["too_short"] += len(b) < 3
            for j in range(2, len(b)):
                t = b[j]
                if i + 1 < len(g) and marks[i + 1][0] <= t:
                    c["third_start"] += len(b) - j
                    break
                f = forecast(
                    ref, rec[:5], a[: bisect_right(a, t - 50 * MS)], b[: j + 1]
                )
                if f is None:
                    c["no_cue"] += 1
                    continue
                c["issued"] += 1
                active = a[-1] > t
                if j + 1 == len(b):
                    c["B_ends"] += 1
                    c["B_ends_active"] += active
                    continue
                c["A_ended" if not active else "scored"] += 1
                end = b[j + 1]
                k = bisect_right(a, end)
                future = a[k + 1] - a[k] if k + 1 < len(a) else None
                events.append(
                    dict(
                        f,
                        rec=rec,
                        roles=[r.role, s.role],
                        lines=[r.line, s.line],
                        j=j,
                        lag=b[0] - a[0],
                        target=end - t,
                        active=active,
                        through=a[-1] >= end,
                        strict=clean,
                        future=future,
                    )
                )
    print("counts", shift // MS, dict(c))
    return events


def split(rows, key):
    by = defaultdict(list)
    for e in rows:
        by[key(e)].append(e)
    return by


def day(e):
    return e["rec"][:5]


def pair(e):
    return e["rec"], tuple(e["lines"])


def move(e, gap, weight=4):
    # Predictions in 20ths of a clock tick for exact comparisons.
    delta = (gap - e["base"]) * weight
    limit = 200 * MS
    return 20 * e["base"] + max(-limit, min(limit, delta))


def costs(rows, cue="cue", weight=4, plant=False):
    totals = []
    for g in split(rows, pair).values():
        losses = []
        for e in g:
            t = 20 * e["target"]
            if plant:
                t += 100 * MS * int(np.sign(e["cue"] - e["base"]))
            preds = (
                20 * e["base"],
                move(e, e["old"]),
                move(e, e[cue], weight),
                20 * e["last"],
            )
            losses.append(tuple(abs(q - t) for q in preds))
        totals.append([Fraction(sum(v), len(v)) for v in zip(*losses)])
    return [mean(v) for v in zip(*totals)]


def ms(x):
    return round(float(x / (20 * MS)), 6)


def evaluate(label, rows, detail=False, **options):
    if not rows:
        print(label, "empty")
        return
    groups = split(rows, day)
    data = []
    for d, g in sorted(groups.items()):
        row = costs(g, **options)
        data.append(row)
        if detail:
            print(label, d, len(g), len(split(g, pair)), *map(ms, row))
    losses = [mean(v) for v in zip(*data)]
    print(label, len(rows), len(split(rows, pair)), len(groups), *map(ms, losses))
    if detail:
        for i in (0, 1):
            gains = [r[i] - r[2] for r in data]
            deletions = (
                [(sum(gains) - x) / (len(gains) - 1) for x in gains]
                if len(gains) > 1
                else gains
            )
            n = sum(
                sum(a * b for a, b in zip(gains, s)) >= sum(gains)
                for s in product((-1, 1), repeat=len(gains))
            )
            print(
                "gain over",
                i,
                ms(mean(gains)),
                sum(x > 0 for x in gains),
                ms(min(deletions)),
                ms(max(deletions)),
                n,
                2 ** len(gains),
            )
    return losses


def rotations(rows):
    # All cyclic offsets, including zero. Each position sees each donor once.
    output = []
    movable = 0
    for g in split(rows, lambda e: (e["rec"], tuple(e["roles"]), e["j"])).values():
        movable += len(g) if len(g) > 1 else 0
        for e in g:
            output.append(
                dict(
                    e,
                    rotated=mean(
                        Fraction(abs(20 * e["target"] - move(e, d["cue"]))) for d in g
                    ),
                )
            )

    def score(p):
        return mean(e["rotated"] for e in p)

    print(
        "rotation",
        movable,
        ms(
            mean(
                mean(score(p) for p in split(g, pair).values())
                for g in split(output, day).values()
            )
        ),
    )


def checks(name, rows):
    evaluate(name, rows, detail=True)
    rotations(rows)
    evaluate(name + " planted", rows, plant=True)
    for way in (-1, 0, 1):
        chosen = [e for e in rows if np.sign(e["cue"] - e["base"]) == way]
        print(
            "shorter/tied/longer",
            way,
            len(chosen),
            sum((e["target"] - e["base"]) * way > 0 for e in chosen),
        )
    for label, rule in [
        ("through", lambda e: e["through"]),
        ("strict", lambda e: e["strict"]),
        ("lag", lambda e: e["lag"] > 50 * MS),
        ("future subset", lambda e: e["future"] is not None),
    ]:
        subset = [e for e in rows if rule(e)]
        evaluate(name + " " + label, subset)
    evaluate(name + " future control", subset, cue="future")
    evaluate(name + " first", [p[0] for p in split(rows, pair).values()])
    evaluate(
        name + " one tag",
        [
            e
            for g in split(rows, day).values()
            for e in g
            if e["rec"][:6] == g[0]["rec"][:6]
        ],
    )


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--other", action="store_true")
    p.add_argument("--log", type=Path)
    args = p.parse_args()
    sets = y.sources(args.data, args.other)
    ref = bank(sets["S19A"][0])
    logs = {}
    for name, dataset in sets.items():
        if name != "S19A" and not args.other:
            continue
        print("source", name)
        allrows = collect(dataset, ref)
        rows = [e for e in allrows if e["active"]]
        logs[name] = rows
        if name == "S04":
            evaluate("May", rows, detail=True)
            evaluate("May trim", [e for e in rows if e["rec"] not in y.TRIM])
            continue
        early = [e for e in rows if day(e) in EARLY]
        late = [e for e in rows if day(e) not in EARLY]
        if name != "S19A":
            evaluate(name + " early", early)
            evaluate(name + " later", late)
            continue
        checks("early", early)
        checks("later", late)
        best = min(
            range(11), key=lambda w: evaluate(f"early {w}/20", early, weight=w)[2]
        )
        evaluate(f"later {best}/20", late, weight=best)
        for group, flag in [("early", True), ("later", False)]:
            evaluate(
                group + " without active screen",
                [e for e in allrows if (day(e) in EARLY) == flag],
            )

        def key(e):
            return pair(e), e["j"]

        original = {key(e): e for e in rows}
        for s in (-50, 50):
            varied = [e for e in collect(dataset, ref, s * MS) if e["active"]]
            keys = {key(e) for e in varied}
            print(
                "shift",
                s,
                "dropped, added, changed cue",
                len(original.keys() - keys),
                len(keys - original.keys()),
                sum(
                    e["k"] != original[key(e)]["k"]
                    for e in varied
                    if key(e) in original
                ),
            )
            for group, flag in [("early", True), ("later", False)]:
                evaluate(
                    f"{group} {s}ms", [e for e in varied if (day(e) in EARLY) == flag]
                )
    if args.log:
        with args.log.open("x") as stream:
            json.dump(logs, stream)


if __name__ == "__main__":
    main()
