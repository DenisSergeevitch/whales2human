"""Source, direction and timing checks for #1513. See follow-gap-checks.md."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
from statistics import median, mean
import sys
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import follow_gap as f
import own_start as motion


def signs(rows, marks):
    for early in [True, False]:
        selected = [e for e in rows if (f.day(e) in f.EARLY) == early]
        for lead in [False, True]:
            scores = []
            for e in selected:
                b = f.clicks(marks[e["rec"], e["lines"][1]])
                j = e["j"]
                if lead and (j < 3 or b[j - 1] >= e["cut"]):
                    continue
                prev = b[j - 1] - b[j - 2]
                change = (
                    prev - (b[j - 2] - b[j - 3]) if lead else e["target"] - e["last"]
                )
                cue = e["cue"] - e["old"]
                if change and cue:
                    scores.append(dict(e, x=cue, z=change))
            cells = f.split(scores, lambda e: (e["rec"], tuple(e["roles"]), e["j"]))
            for g in cells.values():
                for e in g:
                    e["agreed"] = int(e["x"] * e["z"] > 0)
                    e["null"] = mean(int(d["x"] * e["z"] > 0) for d in g)

            def value(g, key):
                return mean(
                    mean(e[key] for e in p) for p in f.split(g, f.pair).values()
                )

            by = f.split(scores, f.day)
            print(
                "direction",
                early,
                lead,
                len(scores),
                len(by),
                sum(e["agreed"] for e in scores),
                sum(e["null"] for e in scores),
                sum(len(g) for g in cells.values() if len(g) > 1),
                *[mean(value(g, k) for g in by.values()) for k in ["agreed", "null"]],
            )


def twins(rows, marks, missing):
    by = defaultdict(list)
    for m in marks.values():
        if m.valid:
            by[m.section[:5], len(m.gaps)].append(m)
    bad = f.y.src.disputed(list(marks.values())) | missing

    @lru_cache(maxsize=None)
    def links(m):
        found = defaultdict(list)
        for q in by[m.section[:5], len(m.gaps)]:
            if m.section[:6] != q.section[:6] and all(
                abs(u - v) <= 0.002 + 1e-12 for u, v in zip(m.gaps, q.gaps)
            ):
                found[q.section[:6]].append(q)
        return {k: g[0] for k, g in found.items() if len(g) == 1}

    def focal(m):
        return m.role == "1"

    shared = set()
    ok = []
    matched = set()
    for g in f.split(rows, f.pair).values():
        e = g[0]
        a, b = [marks[e["rec"], i] for i in e["lines"]]
        for tag in sorted(links(a).keys() & links(b).keys()):
            u, v = links(a)[tag], links(b)[tag]
            if (
                u == v
                or u.section != v.section
                or not u.start < v.start < f.clicks(u)[-1] / f.y.S
            ):
                continue
            if links(u).get(a.section[:6]) != a or links(v).get(b.section[:6]) != b:
                continue
            matched.add(f.pair(e))
            if (
                bad.intersection((a, b, u, v))
                or focal(a) == focal(b)
                or (focal(u), focal(v)) != (focal(b), focal(a))
            ):
                continue
            shared.add(tuple(sorted(((a.line, b.line), (u.line, v.line)))))
            ok.extend(g)
            break
    print(
        "mutual links, reciprocal credits",
        len(matched),
        len(f.split(ok, f.pair)),
        len(ok),
    )
    print("distinct linked pairs", sorted(shared))
    f.evaluate("reciprocal", ok, detail=True)


def sensor_check(root, rows, marks, missing):
    mats, tables = motion.inputs(root, False)
    motion.labels(tables, "S19A")  # asserts numeric role 1 agrees with nonmissing Focal
    bad = f.y.src.disputed(list(marks.values())) | missing
    selected = []
    for tag, g in f.split(rows, lambda e: e["rec"][:6]).items():
        trace = motion.trace(mats[tag], tag)
        for e in g:
            a, b = [marks[e["rec"], i] for i in e["lines"]]
            if b.role != "1" or b in bad:
                continue
            before = motion.sensors(trace, f.clicks(a)[0] // 2)
            now = motion.sensors(trace, e["tick"] // 2)
            if before and now:
                selected.append(
                    dict(
                        e,
                        before=float(np.exp(before[1][0])),
                        now=float(np.exp(now[1][0])),
                    )
                )
    split = median(e["before"] for e in selected if f.day(e) in f.EARLY)
    print("prior RMS split", split)
    for early in (True, False):
        g = [e for e in selected if (f.day(e) in f.EARLY) == early]
        print(
            "motion",
            early,
            len(g),
            median(e["before"] for e in g),
            median(e["now"] for e in g),
        )
        for low in (True, False):
            f.evaluate(
                "low" if low else "high",
                [e for e in g if (e["before"] <= split) == low],
            )


# Same support check as #1325 before_final_audio.py, without its R data imports.
def support(samples, mark, delta):
    # 60 kHz PCM. First differences ending in each half-open 8 ms window.
    i = round(mark * 60000 / 10_000_000) + delta * 60
    if i < 3601 or i + 3600 > len(samples):
        return False

    def height(offset):
        j = i + offset * 60
        return np.abs(np.diff(samples[j - 241 : j + 240])).max()

    noise = np.median([height(k * s) for k in range(16, 57, 8) for s in (-1, 1)])
    return (
        np.max(np.abs(samples[i - 241 : i + 240])) < 32767
        and height(0) > 0
        and height(0) >= 3 * noise
    )


def audio(root, rows, groups):
    matched = []
    totals = Counter()
    for rec, g in f.split(rows, lambda e: e["rec"]).items():
        samples, hz = sf.read(
            root / "S04" / (rec + ".flac"), dtype="int16", always_2d=True
        )
        assert hz == 60000 and samples.shape[1] == 1
        samples = samples[:, 0].astype(np.int32)
        marks = {m.line: f.clicks(m) for m in groups[rec]}
        for e in g:
            i, j = e["lines"]
            k, pos = e["k"], e["j"]
            endpoints = [(i, t) for t in marks[i][k - 1 : k + 1]] + [
                (j, t) for t in marks[j][pos : pos + 2]
            ]
            assert len(endpoints) == 4
            if any(
                abs(u - v) <= 8 * f.MS
                for n, u in endpoints
                for m, z in marks.items()
                if n != m
                for v in z
            ):
                totals["competing"] += 1
                continue
            for offset in (-24, 0, 24):
                if all(support(samples, t // 2, offset) for n, t in endpoints):
                    totals[offset] += 1
                    if not offset:
                        matched.append(e)
    print("audio", dict(totals))
    f.evaluate("audio", matched, detail=True)


def boundaries(rows, marks, ref):
    # This tests the prediction only. The availability of a *score* may change.
    for e in rows:
        a, b = [f.clicks(marks[e["rec"], i]) for i in e["lines"]]
        t = e["tick"]
        for series in (
            (a, b),
            ([v for v in a if v <= t] + [t + 1], [v for v in b if v <= t] + [t + 2]),
        ):
            q = f.forecast(
                ref,
                f.day(e),
                [v for v in series[0] if v <= t - 50 * f.MS],
                [v for v in series[1] if v <= t],
            )
            assert all(e[k] == v for k, v in q.items())
    print("altered suffixes", len(rows))
    for age, yes in [
        (50 * f.MS - 1, False),
        (50 * f.MS, True),
        (350 * f.MS, True),
        (350 * f.MS + 1, False),
    ]:
        assert (
            bool(f.forecast({}, "test", [0, 1, 500 * f.MS - age], [2, 3, 500 * f.MS]))
            == yes
        )
    for early in (True, False):
        g = [e for e in rows if (f.day(e) in f.EARLY) == early]
        print(
            "sample",
            early,
            len({e["rec"] for e in g}),
            len({e["rec"][:6] for e in g}),
            "within 50ms starts",
            sum(e["lag"] <= 50 * f.MS for e in g),
            "shortest lead ms",
            min(e["tick"] - e["cut"] for e in g) / f.MS,
        )
        print(
            "affected by clamp", sum(abs(e["cue"] - e["base"]) > 50 * f.MS for e in g)
        )
        print(
            "fresh beats, ties, losses against own",
            dict(
                Counter(
                    int(
                        np.sign(
                            abs(e["base"] - e["target"]) * 20
                            - abs(f.move(e, e["cue"]) - e["target"] * 20)
                        )
                    )
                    for e in g
                )
            ),
        )
        # Require a full interval after B starts, even for the cue's first click.
        f.evaluate(
            "both cue clicks after B onset",
            [
                e
                for e in g
                if e["cut"] - e["cue"] > f.clicks(marks[e["rec"], e["lines"][1]])[0]
            ],
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--other", action="store_true")
    parser.add_argument("--sensors", action="store_true")
    parser.add_argument("--coverage", action="store_true")
    args = parser.parse_args()
    logs = json.loads(args.log.read_text())
    tables = f.y.sources(args.root, args.other)
    groups, _, missing = tables["S19A"]
    marks = {(rec, m.line): m for rec, g in groups.items() for m in g}
    rows = logs["S19A"]
    boundaries(rows, marks, f.bank(groups))
    signs(rows, marks)
    twins(rows, marks, missing)
    if args.sensors:
        sensor_check(args.root, rows, marks, missing)
    if args.other:
        audio(args.root, logs["S04"], tables["S04"][0])
    if args.coverage:
        f.y.coverage(args.root)


if __name__ == "__main__":
    main()
