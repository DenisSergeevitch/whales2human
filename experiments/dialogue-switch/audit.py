"""One tag, two exports. Line numbers include the header."""

import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple

HASHES = (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
)
DATES = {
    "2014-04-16": "106a 106b",
    "2014-04-24": "114a 114b",
    "2014-04-29": "119a 119b",
    "2015-03-02": "061b",
    "2015-03-19": "078a 078b 078c",
    "2015-03-26": "085a",
    "2015-03-31": "090a 090b",
    "2015-04-01": "091a 091b",
    "2015-04-07": "097a",
    "2015-04-10": "100a 100b",
    "2016-04-24": "115b",
    "2016-05-12": "133a 133b",
    "2016-05-13": "134a",
}
EPS = D(".002")


class Row(NamedTuple):
    start: D
    line: int
    section: tuple
    role: int
    clicks: tuple


def read(path, side):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != HASHES[side]:
        raise ValueError("wrong input version")
    tags = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            t = D(r["TsTo"])
            if not side and tag == "133a":
                t -= D("7446.3355")
            cut = {"091a": 6432, "078c": 16346}.get(tag)
            section = (r["REC"], r.get("Bout"), cut is not None and t >= cut)
            gaps = [D(r.get(f"ICI{k}") or 0) for k in range(1, int(r["nClicks"]))]
            clicks = tuple(accumulate([t, *gaps])) if all(g > 0 for g in gaps) else ()
            tags[tag].append(Row(t, i, section, int(r["Whale"]), clicks))
    return {tag: sorted(rows) for tag, rows in tags.items()}


def near(times, t):
    return range(bisect_left(times, t - EPS), bisect_right(times, t + EPS))


def alike(x, y, shift=0):
    return len(x) == len(y) and all(abs(a - b - shift) <= EPS for a, b in zip(x, y))


def links(a, b, shift=0):
    x = [r.start for r in a]
    y = [r.start + shift for r in b]
    for i, r in enumerate(a):
        js = near(y, r.start)
        if len(js) != 1 or len(r.clicks) < 3:
            continue
        j = js[0]
        if len(near(x, y[j])) == 1 and alike(r.clicks, b[j].clicks, shift):
            yield i, j


def pieces(parts, targets):
    """Find every complete decomposition before requiring exclusivity."""

    def extend(rest, prefix):
        if not rest:
            if len(prefix) >= 2:
                yield prefix
            return
        for p in parts:
            if prefix and (p.section != prefix[0].section or p.start <= prefix[-1].start):
                continue
            n = len(p.clicks)
            if n and alike(rest[:n], p.clicks):
                yield from extend(rest[n:], prefix + [p])

    candidates = [(r, seq) for r in targets for seq in extend(r.clicks, [])]
    uses = Counter(p for _, seq in candidates for p in seq)
    counts = Counter(r for r, _ in candidates)
    return {
        p.line: (seq[0].line, r.line)
        for r, seq in candidates
        if counts[r] == 1 and all(uses[q] == 1 for q in seq)
        for p in seq[1:]
    }


def continuous(rows, i, j):
    return (
        i < j
        and rows[j].start - rows[i].start <= 8
        and all(r.section == rows[i].section for r in rows[i : j + 1])
        and all(rows[k].start < rows[k + 1].start for k in range(i, j))
    )


def runs(a, b, pairs):
    run = []
    for i, j in pairs:
        if run:
            u, v = run[-1]
            if not (continuous(a, u, i) and continuous(b, v, j)):
                yield run
                run = []
        run.append((i, j))
    if run:
        yield run


def predictions(labels):
    forward, reverse = {}, {}
    for x, y in labels:
        conflict = forward.get(x, y) != y or reverse.get(y, x) != x
        yield len(forward), forward.get(x), conflict
        if conflict:
            break
        forward[x], reverse[y] = y, x


def flags(rows, i, j, extra, absent):
    full = rows[i + 1 : j + 1]
    joined = [r for r in full if r.line not in extra]
    retained = [r for r in joined if r.line not in absent]
    return [int(r.role != rows[i].role) for r in (rows[j], full[0], joined[0], retained[0])]


def next_row(rows, i):
    if i + 1 == len(rows) or not continuous(rows, i, i + 1):
        return None
    if i and rows[i - 1].start == rows[i].start:
        return None
    if i + 2 < len(rows) and rows[i + 2].start == rows[i + 1].start:
        return None
    return rows[i + 1]


def audit(tag, a, b):
    pairs = list(links(a, b))
    c = Counter(
        a=len(a),
        b=len(b),
        whole=len(pairs),
        minus=len(list(links(a, b, -1))),
        plus=len(list(links(a, b, 1))),
    )
    c["unequal"] = sum(a[i].role != b[j].role for i, j in pairs)
    unmatched = []
    absent = []
    for side, (rows, other) in enumerate(((a, b), (b, a))):
        used = {p[side] for p in pairs}
        unmatched.append([r for i, r in enumerate(rows) if i not in used])
        times = [r.start for r in other]
        absent.append({r.line for r in rows if not near(times, r.start)})
        c[f"invalid{side}"] = sum(not r.clicks for r in rows)
    extras = [pieces(*unmatched), pieces(*unmatched[::-1])]
    for side, group in enumerate(extras):
        c[f"pieces{side}"] = len(group)
        c[f"joins{side}"] = len(set(group.values()))
    singles = [{r.line for r in rows if len(r.clicks) == 1} for rows in (a, b)]
    for run in runs(a, b, pairs):
        c["runs"] += 1
        labels = [(a[i].role, b[j].role) for i, j in run]
        rotate = []
        conflict = False
        for k, (size, guess, conflict) in enumerate(predictions(labels)):
            if not k:
                continue
            i, j = run[k - 1]
            u, v = run[k]
            _, y = labels[k]
            # Replace every label after the origin (including the current
            # destination), then query the same S01 role on that prefix.
            probe = labels[:k] + [(labels[k][0], -1)] * (len(run) - k)
            assert list(predictions(probe))[k][:2] == (size, guess)
            early = size < 2
            c["early" if early else "edges"] += 1
            if conflict:
                c["early_fail" if early else "fail"] += 1
                print("conflict", tag, a[u].line, b[v].line, labels[: k + 1])
            fa = flags(a, i, u, extras[0], absent[0])
            fb = flags(b, j, v, extras[1], absent[1])
            if fa != fb:
                print("early" if early else "scored", tag, "S01/S19A", fa, fb)
                for rows, lo, hi, extra, missing in (
                    (a, i, u, extras[0], absent[0]),
                    (b, j, v, extras[1], absent[1]),
                ):
                    print(
                        [
                            (
                                r.line,
                                r.role,
                                extra.get(r.line, "only" if r.line in missing else "-"),
                            )
                            for r in rows[lo : hi + 1]
                        ]
                    )
            if early:
                c["early_diff"] += fa[1] != fb[1]
                continue
            if u > i + 1 or v > j + 1:
                c["interior"] += 1
                different = abs(a[i + 1].start - b[j + 1].start) > EPS
                c["different_start"] += different
                c["different_agree"] += different and fa[1] == fb[1]
            sa = flags(a, i, u, singles[0], extras[0])
            sb = flags(b, j, v, singles[1], extras[1])
            c["skip_singles"] += sa[2] != sb[2]
            c["skip_both"] += sa[3] != sb[3]
            if not rotate:
                c["tested"] += 1
            rotate.append((guess, y))
            if guess is not None:
                c["mapped"] += 1
                c["wrong"] += guess != y
                c["copy_wrong"] += labels[k - 1][1] != y
            elif not conflict:
                c["new"] += 1
            clear = (
                min(a[i + 1].start, b[j + 1].start) > max(a[i].clicks[-1], b[j].clicks[-1]) + EPS
            )
            c["clear"] += clear
            c["clear_diff"] += clear and fa[1] != fb[1]
            for name, left, right in zip(("common", "native", "joined", "filtered"), fa, fb):
                c[name + str(left) + str(right)] += 1
                c[name] += left != right
            for side, interior in enumerate((a[i + 1 : u], b[j + 1 : v])):
                for r in interior:
                    kind = (
                        "extra"
                        if r.line in extras[side]
                        else ("only" if r.line in absent[side] else "other")
                    )
                    c[kind + str(side)] += 1
        if len(set(labels)) >= 2 and not conflict:
            i, j = run[-1]
            left, right = next_row(a, i), next_row(b, j)
            c[f"end{int(bool(left))}{int(bool(right))}"] += 1
            if left or right:
                print("end", tag, a[i].line, left and left.line, b[j].line, right and right.line)
            if left and right:
                c["end_diff"] += (a[i].role != left.role) != (b[j].role != right.role)
        if len(rotate) >= 2:
            for (guess, y), (_, shifted) in zip(rotate, rotate[1:] + rotate[:1]):
                if guess is not None:
                    c["rot_n"] += 1
                    c["real"] += guess != y
                    c["rot"] += guess != shifted
    return c


def main(left, right):
    a, b = read(left, 0), read(right, 1)
    print("S19A only", len(b.pop("103a")))
    assert set(a) == set(b) == set(" ".join(DATES.values()).split())
    daily = {}
    first = Counter()
    keys = "a b whole runs tested edges mapped copy_wrong fail common native joined filtered clear clear_diff"
    print("date", keys)
    for date, names in DATES.items():
        counts = [audit(t, a[t], b[t]) for t in names.split()]
        first.update(counts[0])
        daily[date] = sum(counts, Counter())
        print(date, *(daily[date][key] for key in keys.split()))
    total = sum(daily.values(), Counter())
    print("all (omitted keys are zero)", dict(sorted(total.items())))
    print(
        "decoys -1/+1, unequal, conflicts, skip both, end discordances",
        *(total[k] for k in ("minus", "plus", "unequal", "fail", "skip_both", "end_diff")),
    )
    print("first tag", *(first[key] for key in keys.split()))
    for merge in (False, True):
        panel = daily.copy()
        if merge:
            panel["2015-03-31"] += panel.pop("2015-04-01")
        for key in ("fail", "native", "joined", "filtered"):
            rates = [(total[key] - d[key]) / (total["edges"] - d["edges"]) for d in panel.values()]
            print(len(panel), key, min(rates), max(rates))


if __name__ == "__main__":
    main(*sys.argv[1:])
