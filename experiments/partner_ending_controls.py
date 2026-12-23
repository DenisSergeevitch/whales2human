"""#1551. Stress tests for time left, role assignment and peak support."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache
import json
from pathlib import Path
from statistics import median, mean
import sys
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_ending as m
import own_start as motion

MS = m.MS


def masked(rows, groups, banks):
    """Truncate the whole section at issue, including calls still in progress."""
    for e in rows:
        rec, end = e["rec"], e["issue"]
        prefix = []
        for r in groups[rec]:
            c = m.clicks(r)
            if c[0] > end:
                continue
            n = sum(t <= end for t in c) - 1
            g = r.gaps[:n]
            prefix.append(replace(r, gaps=g, end=r.start + sum(g)))
        (q,) = [z for z in m.collect({rec: prefix})[0] if z["line"] == e["line"]]
        assert dict(q, pred=m.predict(q, banks)) == dict(e, target=0)
    print("truncated at issue", len(rows))


def decoys(rows, banks):
    out = []
    for group in m.split(rows, lambda e: (e["rec"], *e["roles"])).values():
        for e in group:
            budget = e["lag"] + sum(e["own"]) - 50 * MS
            donors = [q for q in group if e != q and sum(q["cue"]) <= budget]
            if donors:
                losses = [
                    abs(e["target"] - m.predict(dict(e, cue=q["cue"]), banks)[3])
                    for q in donors
                ]
                out.append(dict(e, n=len(losses), sham=mean(losses)))
    m.show("with donors", out)
    print(
        "donor uses, sham MAE",
        sum(e["n"] for e in out),
        round(m.average(out, lambda e: e["sham"]) / MS, 3),
    )
    for day, g in m.split(out).items():
        print(
            "donors",
            day,
            len(g),
            round(mean(e["sham"] - m.errors(e)[3] for e in g) / MS, 3),
        )


def ridge(rows):
    train = [e for e in rows if e["rec"][:5] in m.y.EARLY]
    test = [dict(e) for e in m.later(rows)]

    def vector(e):
        v = m.features(e, True)
        return [e["pred"][0] / MS, *v, *[a * b for a in v[-2:] for b in v[:2]]]

    x = np.array([vector(e) for e in train])
    z = np.array([vector(e) for e in test])
    residual = np.array([(e["target"] - e["pred"][0]) / MS for e in train])
    for j, d in [(2, 7), (3, 13)]:
        mu = x[:, :d].mean(axis=0)
        sd = x[:, :d].std(axis=0)
        w = (x[:, :d] - mu) / sd
        beta = np.linalg.solve(
            w.T @ w + 100 * np.eye(d), w.T @ (residual - residual.mean())
        )
        correction = (z[:, :d] - mu) / sd @ beta + residual.mean()
        for e, c in zip(test, correction):
            e["pred"] = [*e["pred"]]
            e["pred"][j] = max(0, e["pred"][0] + round(c * MS))
    m.show("ridge", test)


def compare(groups, missing, rows, marks):
    pairs, all_b, _ = m.collect(groups)
    banks = m.models(pairs, all_b)
    late = m.later(rows)
    assert m.score(pairs, banks) == rows
    masked(late, groups, banks)
    decoys(late, banks)
    ridge(rows)
    for k, w in [(7, 0.5), (51, 0.5), (21, 0.05), (21, 0.15)]:
        m.show(f"k{k} w{w}", m.score([dict(e) for e in late], banks, k=k, weight=w))
    for opt in [
        dict(at=2),
        dict(at=4),
        dict(limit=None),
        dict(guard=100 * MS),
        dict(shift=-50 * MS),
        dict(shift=50 * MS),
    ]:
        p, b, _ = m.collect(groups, **opt)
        new = m.models(p, b) if "shift" not in opt else banks
        g = m.score(m.later(p), new)
        m.show(str(opt), g)
        if "shift" in opt:
            common = {e["line"]: e for e in late}
            same = [
                e for e in g if e["line"] in common and common[e["line"]]["a"] == e["a"]
            ]
            print(
                "same pairs, changed predictions",
                len(same),
                sum(e["pred"] != common[e["line"]]["pred"] for e in same),
            )
    used = set()
    unique = []
    for e in sorted(late, key=lambda e: (e["rec"], e["issue"])):
        if not used.intersection((e["a"], e["line"])):
            unique.append(e)
            used.update((e["a"], e["line"]))
    m.show("no reuse", unique)
    m.show(
        "one tag",
        [
            e
            for _, g in m.split(late).items()
            for e in g
            if e["rec"][:6] == min(x["rec"][:6] for x in g)
        ],
    )
    bad = m.y.src.disputed(list(marks.values())) | missing
    print("credit screen", len(bad), len(missing))

    def calls(e):
        return marks[e["a"]], marks[e["line"]]

    def long(e):
        return all(min(marks[e[k]].gaps) >= 0.020 for k in ("a", "line") if k in e)

    def clean(e):
        a, b = calls(e)
        for r in (a, b):
            c = m.clicks(r)
            tested = c[:3] + ([c[-1]] if r == b else [])
            if any(
                abs(u - v) <= 8 * MS
                for q in groups[e["rec"]]
                if q != r
                for v in m.clicks(q)
                for u in tested
            ):
                return False
        return True

    for label, check in [
        ("time left", lambda e: e["target"] > 0),
        ("100 ms left", lambda e: e["target"] >= 100 * MS),
        ("A3 before B", lambda e: sum(e["cue"]) < e["lag"]),
        ("A3 during B", lambda e: sum(e["cue"]) >= e["lag"]),
        ("overlap", lambda e: m.clicks(calls(e)[0])[-1] > m.clicks(calls(e)[1])[0]),
        ("credit", lambda e: not bad.intersection(calls(e))),
        ("clear", clean),
        ("gaps", long),
    ]:
        pool = (
            [e for e in pairs if check(e)]
            if label in ("credit", "clear", "gaps")
            else None
        )
        if pool is not None:
            b = [e for e in all_b if long(e)] if label == "gaps" else all_b
            print("training pairs", label, sum(e["rec"][:5] in m.y.EARLY for e in pool))
            m.show(label, m.score(m.later(pool), m.models(pool, b)))
        else:
            m.show(label, [e for e in late if check(e)], label == "time left")
    print(
        "closer, same, farther",
        Counter(
            int(m.errors(e)[2] > m.errors(e)[3]) - int(m.errors(e)[2] < m.errors(e)[3])
            for e in late
        ),
    )
    for label, g in [
        ("early", [e for e in rows if e["rec"][:5] in m.y.EARLY]),
        ("later", late),
    ]:
        ids = {e[k] for e in g for k in ("a", "line")}
        print(
            label,
            "tags, rows, clicks",
            len({e["rec"][:6] for e in g}),
            len(ids),
            sum(1 + len(marks[i].gaps) for i in ids),
        )
        if label == "early":
            print("all B library", sum(e["rec"][:5] in m.y.EARLY for e in all_b))
            m.show("omit sw106", [e for e in g if e["rec"][:5] != "sw106"])
    print(
        "order within 50 ms, A3 ties B1",
        sum(e["lag"] <= 50 * MS for e in late),
        sum(sum(e["cue"]) == e["lag"] for e in late),
    )
    for e in late:
        if e["line"] in (2925, 3912):
            print(
                "example",
                e["rec"],
                e["a"],
                e["line"],
                *[v / MS for v in [*e["cue"], *e["own"], e["target"], *e["pred"]]],
            )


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

    same = reverse = 0
    reciprocal = []
    for e in rows:
        a, b = marks[e["a"]], marks[e["line"]]
        for tag in sorted(links(a).keys() & links(b).keys()):
            u, v = links(a)[tag], links(b)[tag]
            if u == v or u.section != v.section:
                continue
            if links(u).get(a.section[:6]) != a or links(v).get(b.section[:6]) != b:
                continue
            if u.start >= v.start:
                reverse += 1
                continue
            same += 1
            if (
                not bad.intersection((a, b, u, v))
                and focal(a) != focal(b)
                and (focal(u), focal(v)) == (focal(b), focal(a))
            ):
                reciprocal.append((e, abs((v.start - u.start) - (b.start - a.start))))
    print(
        "mutual links ordered / reversed or tied / reciprocal",
        same,
        reverse,
        len(reciprocal),
    )
    if reciprocal:
        print(
            "reciprocal delay difference ms",
            round(1000 * median(t for _, t in reciprocal), 3),
            round(1000 * max(t for _, t in reciprocal), 3),
        )
        m.show("reciprocal views", [e for e, _ in reciprocal])


def sensors(root, rows, marks, missing):
    mats, tables = motion.inputs(root, False)
    motion.labels(tables, "S19A")
    bad = m.y.src.disputed(list(marks.values())) | missing
    focal = [e for e in rows if e["roles"][1] == "1" and marks[e["line"]] not in bad]
    observed = []
    for tag, g in m.split(focal, lambda e: e["rec"][:6]).items():
        trace = motion.trace(mats[tag], tag)
        for e in g:
            first = m.clicks(marks[e["a"]])[0]
            x, y = [motion.sensors(trace, t // 2) for t in (first, e["issue"])]
            if x and y:
                observed.append(
                    dict(e, before=float(np.exp(x[1][0])), now=float(np.exp(y[1][0])))
                )
    print(
        "focal, usable, median motion",
        len(focal),
        len(observed),
        *[round(median(e[k] for e in observed), 6) for k in ("before", "now")],
    )
    m.show("focal motion", observed)
    m.show(
        "motion within factor 1.5",
        [e for e in observed if 1 / 1.5 <= e["before"] / e["now"] <= 1.5],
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


def remeasure(samples, r, delta):
    # Sensitivity only. Keep the labels and center each search on a sheet mark.
    peaks = []
    for t in m.clicks(r):
        center = round(t * 60000 / m.S) + 60 * delta
        lo, hi = max(1, center - 240), min(len(samples), center + 240)
        assert lo < hi
        ix = int(np.argmax(np.abs(np.diff(samples[lo - 1 : hi]))))
        peaks.append((lo + ix) / 60000)
    return replace(
        r, start=peaks[0], end=peaks[-1], gaps=tuple(np.diff(peaks).tolist())
    )


def audio(root, groups, rows, banks):
    measured = {d: {} for d in (0, 24)}
    checked = []
    counts = Counter()
    by_rec = m.split(rows, lambda e: e["rec"])
    for rec, group in sorted(groups.items()):
        if rec in m.y.src.OMIT:
            continue
        g = by_rec[rec]
        samples, hz = sf.read(
            root / "S04" / (rec + ".flac"), dtype="int16", always_2d=True
        )
        assert hz == 60000 and samples.shape[1] == 1
        samples = samples[:, 0].astype(np.int32)
        for delta, book in measured.items():
            book[rec] = [remeasure(samples, r, delta) for r in group]
        times = {r.line: m.clicks(r) for r in groups[rec]}
        cache = {}
        for e in g:
            a, b = e["a"], e["line"]
            tests = [(a, t) for t in times[a][:3]] + [
                (b, t) for t in sorted(set(times[b][:3] + times[b][-1:]))
            ]
            for i, t in tests:
                if (i, t) in cache:
                    continue
                cache[i, t] = False
                counts["unique"] += 1
                if any(
                    abs(u - t) <= 8 * MS for j, c in times.items() if i != j for u in c
                ):
                    counts["busy"] += 1
                    continue
                hits = [bool(support(samples, t // 2, d)) for d in (-24, 0, 24)]
                for d, v in zip((-24, 0, 24), hits):
                    counts[d] += int(v)
                cache[i, t] = hits[1]
            if all(cache[k] for k in tests):
                checked.append(e)
    print("May peak screen", dict(counts))
    m.show("all supported", checked)
    for delta, book in measured.items():
        revised = m.score(m.collect(book)[0], banks)
        keys = {(q["rec"], q["a"], q["line"]) for q in rows}
        print(
            "same May pairs",
            sum((e["rec"], e["a"], e["line"]) in keys for e in revised),
        )
        m.show(f"peak {delta} ms", revised)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("log", type=Path)
    for switch in ("other", "sensors", "coverage"):
        parser.add_argument("--" + switch, action="store_true")
    args = parser.parse_args()
    saved = json.loads(args.log.read_text())
    sets = m.y.sources(args.data, args.other)
    groups, _, missing = sets["S19A"]
    marks = {r.line: r for g in groups.values() for r in g}
    rows = saved["S19A"]
    compare(groups, missing, rows, marks)
    twins(m.later(rows), marks, missing)
    if args.sensors:
        sensors(args.data, m.later(rows), marks, missing)
    if args.other:
        may = sets["S04"][0]
        assert (
            m.score(m.collect(may)[0], m.models(*m.collect(groups)[:2])) == saved["S04"]
        )
        audio(args.data, may, saved["S04"], m.models(*m.collect(groups)[:2]))
    if args.coverage:
        m.y.coverage(args.data)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
