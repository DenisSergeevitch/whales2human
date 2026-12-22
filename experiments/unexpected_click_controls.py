"""#1534. Challenge common endings, attribution, earlier motion and possible holes."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
from statistics import mean, median
import sys
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unexpected_click as m
import own_start as motion

MS = m.MS


def marks_by_id(groups):
    return {(rec, r.line): r for rec, g in groups.items() for r in g}


def history(groups):
    library = defaultdict(list)
    for rec, rows in groups.items():
        if rec[:5] in m.y.EARLY:
            for r in rows:
                if r.valid:
                    g = list(map(m.y.stamp, r.gaps))
                    for j in range(2, len(g) + 1):
                        library[j].append(
                            (r.line, rec[:5], g[j] if j < len(g) else 0, *g[:j])
                        )
    ref = {}
    for j, g in library.items():
        _, days, target, *x = zip(*sorted(g))
        ref[j] = np.array(days), np.array(target), np.log(np.array(x).T)
    return ref


def enrich(e, ref, marks):
    a, b = [m.clicks(marks[e["rec"], i]) for i in e["lines"]]
    j, p, P, D = e["j"], e["p"], e["P"], e["D"]
    assert a[j] == p and 5 * (D - p - 1) < 8 * P <= 5 * (D - p)
    # Mutating either suffix cannot enter the exposure or matching history.
    seen = [v for v in a if v < D]
    visible = seen[j + 1] - p if j + 1 < len(seen) else 0
    assert e["kind"] == m.label(P, e["G"], visible)
    assert e["k"] == len([v for v in b if v <= p])
    e.update(
        pre=sum(v > p and 5 * (v - p) < 4 * P for v in b),
        until=sum(p < v < D for v in b),
        done=int(b[-1] <= p),
        doneD=int(b[-1] < D),
        anyB=int(e["after"] > 0),
        chance=None,
    )
    if j in ref:
        dates, answers, x = ref[j]
        ix = np.flatnonzero(dates != e["rec"][:5])
        d = ((x[ix] - np.log(np.diff(a[: j + 1]))) ** 2).sum(axis=1)
        v = answers[ix[np.argsort(d, kind="stable")[:21]]]
        if len(v) >= 10:
            e["chance"] = Fraction(int(((v > 0) & (5 * v < 8 * P)).sum()), len(v))


def tighter(events, roles):
    options = defaultdict(list)
    exposed = []
    for e in events:
        if e["chance"] is None:
            continue
        key = e["rec"][:6], e["k"], e["j"]
        if e["kind"] == "normal":
            options[key].append(e)
        if e["kind"] == "overdue":
            exposed.append((key, e))
    result = []
    for key, e in exposed:
        choices = []
        for c in options[key]:
            if abs(e["chance"] - c["chance"]) > Fraction(1, 10) or (
                roles and c["roles"] != e["roles"]
            ):
                continue
            d = m.distance(e, c)
            if d is not None:
                choices.append((d, m.pair(c), c["j"], c))
        if choices:
            result.append((e, min(choices)[-1]))
    return result


def challenge(events, ref, marks, name):
    for e in events:
        enrich(e, ref, marks)
    for kind in m.LABELS:
        matched = m.matches(events, kind)
        for key in ("pre", "until", "done", "doneD", "anyB"):
            m.show(name + "-" + kind + " " + key, matched, metric=key)
        m.show(
            name + "-" + kind + " both still active",
            [z for z in matched if not any(r["doneD"] for r in z)],
        )
    # Last class is overdue.
    by = m.split(matched, m.day)
    m.show(
        name + " at least five",
        [z for g in by.values() if len({m.pair(a) for a, b in g}) >= 5 for z in g],
    )
    print("position pooled", *[mean(z[i]["after"] for z in matched) for i in [0, 1]])
    print(
        "max control uses",
        max(Counter((m.pair(b), b["j"]) for a, b in matched).values()),
    )
    scored = [z for z in matched if all(e["chance"] is not None for e in z)]
    m.show(name + " predicted", scored, metric="chance")
    high = [z for z in scored if z[0]["chance"] >= Fraction(4, 5)]
    m.show(name + " high", high, full=True)
    m.show(name + " high resumed", [z for z in high if z[0]["q"]])
    for roles in [False, True]:
        new = tighter(events, roles)
        m.show(name + " rematch " + str(roles), new)
        m.show(
            name + " rematch high " + str(roles),
            [z for z in new if z[0]["chance"] >= Fraction(4, 5)],
        )
    m.show(name + " resumed", [z for z in matched if z[0]["q"]], full=True)
    return matched


# Mutual links and the pulse check adapted from our #1513.
def twins(rows, marks, missing):
    by = defaultdict(list)
    for mark in marks.values():
        if mark.valid:
            by[mark.section[:5], len(mark.gaps)].append(mark)
    bad = m.y.src.disputed(list(marks.values())) | missing

    @lru_cache(maxsize=None)
    def links(mark):
        found = defaultdict(list)
        for q in by[mark.section[:5], len(mark.gaps)]:
            if mark.section[:6] != q.section[:6] and all(
                abs(u - v) <= 0.002 + 1e-12 for u, v in zip(mark.gaps, q.gaps)
            ):
                found[q.section[:6]].append(q)
        return {k: g[0] for k, g in found.items() if len(g) == 1}

    def focal(mark):
        return mark.role == "1"

    shared = set()
    ok = []
    matched = set()
    for g in m.split(rows, m.pair).values():
        e = g[0]
        a, b = [marks[e["rec"], i] for i in e["lines"]]
        for tag in sorted(links(a).keys() & links(b).keys()):
            u, v = links(a)[tag], links(b)[tag]
            if (
                u == v
                or u.section != v.section
                or not u.start < v.start < m.clicks(u)[-1] / m.y.S
            ):
                continue
            if links(u).get(a.section[:6]) != a or links(v).get(b.section[:6]) != b:
                continue
            matched.add(m.pair(e))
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
        len(m.split(ok, m.pair)),
        len(ok),
    )
    print("distinct linked pairs", sorted(shared))
    return {m.pair(e) for e in ok}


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


def sensor_check(root, events, marks, missing):
    mats, tables = motion.inputs(root, False)
    motion.labels(tables, "S19A")
    bad = m.y.src.disputed(list(marks.values())) | missing
    for tag, group in m.split(events, lambda e: e["rec"][:6]).items():
        trace = motion.trace(mats[tag], tag)
        for e in group:
            a, b = [marks[e["rec"], i] for i in e["lines"]]
            if b.role != "1" or b in bad:
                continue
            before = motion.sensors(trace, m.clicks(a)[0] // 2)
            here = motion.sensors(trace, e["p"] // 2)
            if before and here:
                e["start"] = float(np.exp(before[1][0]))
                e["now"] = float(np.exp(here[1][0]))
    for kind in m.LABELS:
        matched = [z for z in m.matches(events, kind) if all("now" in e for e in z)]
        m.show("focal " + kind, matched)
        if matched:
            print(
                "sensor medians",
                kind,
                *[
                    median(s[k][key] for s in matched)
                    for key in ["start", "now"]
                    for k in (0, 1)
                ],
            )
            close = [
                (e, c)
                for e, c in matched
                if max(e["now"], c["now"]) <= 1.5 * min(e["now"], c["now"])
            ]
            m.show("similar motion " + kind, close)


def audio(root, groups, events, ref):
    exposure = {(e["rec"], e["lines"][0], e["j"]) for e in events}
    counts = Counter()
    for rec, rows in sorted(groups.items()):
        if rec in m.y.src.OMIT:
            continue
        samples, hz = sf.read(
            root / "S04" / (rec + ".flac"), dtype="int16", always_2d=True
        )
        assert hz == 60000 and samples.shape[1] == 1
        samples = samples[:, 0].astype(np.int32)
        for r in rows:
            a = m.clicks(r)
            for j in range(2, len(a) - 1):
                P = m.predict(ref, rec[:5], a[: j + 1])
                p = a[j]
                q = a[j + 1] - p
                if not 9 * P <= 5 * q <= 11 * P:
                    continue
                target = p + P
                busy = any(
                    abs(v - target) <= 8 * MS
                    for s in rows
                    if s != r
                    for v in m.clicks(s)
                )
                ends = all(support(samples, t // 2, 0) for t in (p, p + q))
                hits = [bool(support(samples, target // 2, d)) for d in (-24, 0, 24)]
                if (rec, r.line, j) in exposure:
                    print(
                        "May double",
                        rec,
                        r.line,
                        j + 1,
                        "P, observed ms",
                        P / MS,
                        q / MS,
                        "busy, ends, peaks",
                        busy,
                        bool(ends),
                        hits,
                    )
                counts["doubles"] += 1
                counts["busy"] += int(busy)
                counts["ends"] += int(ends)
                if not busy:
                    for d, val in zip((-24, 0, 24), hits):
                        counts[d] += int(val)
                    counts["ends+center"] += int(ends and hits[1])
    print("May peaks", dict(counts))


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("data", type=Path)
    args.add_argument("log", type=Path)
    args.add_argument("--other", action="store_true")
    args.add_argument("--sensors", action="store_true")
    args.add_argument("--coverage", action="store_true")
    opt = args.parse_args()
    logs = json.loads(opt.log.read_text())
    sets = m.y.sources(opt.data, opt.other)
    groups, _, missing = sets["S19A"]
    ref = history(groups)
    marks = marks_by_id(groups)
    events = [e for e in logs["S19A"]["events"] if e["covered"]]
    linked = twins(events, marks, missing)
    for kind in m.LABELS:
        paired = m.matches(events, kind)
        print(
            "reciprocal",
            kind,
            sum(m.pair(a) in linked for a, b in paired),
            sum(m.pair(a) in linked and m.pair(b) in linked for a, b in paired),
        )
    challenge(events, ref, marks, "S19A")
    if opt.sensors:
        sensor_check(opt.data, events, marks, missing)
    if opt.other:
        may = [e for e in logs["S04"]["events"] if e["covered"]]
        groups = sets["S04"][0]
        challenge(may, ref, marks_by_id(groups), "S04")
        audio(opt.data, groups, may, m.bank(sets["S19A"][0]))
    if opt.coverage:
        m.y.coverage(opt.data)


if __name__ == "__main__":
    main()
