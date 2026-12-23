"""Recount using the published #1383 program and a separate, rational click clock."""

import csv
import runpy
import sys
from collections import defaultdict
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import certificate
from query import edges, recover, scores, verify

HERE = Path(__file__).resolve().parent

PIN = "c291a7d8e8c071a2ca6d039d33085da8a36cfc5746186d25d16bc4da525cf8fb"


def clock(path):
    timelines = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            xs = [F(r["TsTo"])]
            for k in range(1, int(r["nClicks"])):
                xs.append(xs[-1] + F(r["ICI" + str(k)]))
            timelines[i] = xs
    return timelines


def overlaps(p, a, b, width):
    """Pairwise sweep, inclusive at the cutoff. Input lists are ordered."""
    found = []
    for pair, (left, right) in enumerate([(p, a), (a, b)]):
        j = 0
        for k, t in enumerate(left):
            if t > b[1]:
                break
            while j < len(right) and right[j] < t - width:
                j += 1
            for h in range(j, len(right)):
                if right[h] > min(b[1], t + width):
                    break
                found.append((("pa", "ab")[pair], k + 1, h + 1, abs(t - right[h])))
    return sorted(found)


def guards():
    p, a, b = [F(0)], [F(1), F(3)], [F(2), F(3), F(4)]
    width = F(1, 500)
    verify(overlaps(p, a, b, width) == [("ab", 2, 2, F(0))], "equal deadline")
    verify(not overlaps(p, [F(3) + width / 2], b, width), "future collision")
    verify(len(overlaps(p, [F(2) - width], b, width)) == 1, "inclusive width")
    verify(not overlaps(p, [F(2) - width - F(1, 10**7)], b, width), "one tick outside")


def check(path):
    if not __debug__:
        raise RuntimeError("Keep reference checks enabled")
    guards()
    ref = HERE.parent / "shape-risk" / "run.py"
    verify(sha256(ref.read_bytes()).hexdigest() == PIN, "review the changed shape-risk code")
    lib = runpy.run_path(str(ref))
    cases, failures = lib["collect"](list(lib["s01"](path)))
    verify(not failures, "unscored reference cases")
    train = [q for q in cases if q.b.rec[:6] in lib["DEV"]]
    calls = clock(path)
    db, sql, probs, ids = recover(path)
    reference = {}
    for q in cases:
        i = q.b.loc
        r = sql[i]
        verify(
            (r["pid"], r["aid"], r["rec"]) == (q.previous.loc, q.a.loc, q.b.rec), "different triple"
        )
        if q.b.rec[:6] in lib["DEV"]:
            continue
        v = lib["predict"](q, train)
        y, p, c, z = (v[name] for name in ("Y", "p", "P", "PS_unless_M"))
        # The next gap may change the label. It must not change any probability.
        future = 600000 if q.b.gaps[1] < 300000 else 15000
        altered = replace(
            q, b=replace(q.b, gaps=(q.b.gaps[0], future), raw=(q.b.raw[0], F(future, 1000000)))
        )
        w = lib["predict"](altered, train)
        verify((p, c, z) == (w["p"], w["P"], w["PS_unless_M"]), "future gap leaked")
        verify(tuple(probs[i]) == (q.b.rec[:6], y, p, c, z), "different predictions")
        reference[i] = (q.b.date, y, p, c, z, q.previous.loc, q.a.loc)
    verify(len(cases) == len(sql) and set(reference) == set(probs), "missing rows")
    selected = {q.b.loc for q in cases if q.b.rec[:6] in lib["LATE"]}
    verify(ids == selected, "main panel")
    print("All 686 triples, 177 labels and 531 probabilities agree")
    byday = defaultdict(list)
    for i in sorted(selected):
        byday[reference[i][0]].append(i)
    for ticks in (1000, 5000, 10000, 20000, 50000):
        width = F(ticks, 10**7)
        sql_pairs = defaultdict(list)
        for e in edges(db, probs, ticks):
            sql_pairs[e["bid"]].append((e["kind"], e["k1"], e["k2"], F(e["delta"], 10**7)))
        contacts = {}
        for i, (_, _, _, _, _, left, middle) in reference.items():
            times = [calls[j] for j in (left, middle, i)]
            hits = overlaps(*times, width)
            trimmed = [[t for t in ts if t <= times[-1][1]] for ts in times]
            verify(
                hits == overlaps(*trimmed, width) == sorted(sql_pairs[i]),
                "time or endpoint mismatch",
            )
            if hits:
                contacts[i] = hits
        # Recompute the averages by subtracting losses after summation.
        for mode in ("none", "pa", "ab", "both", "fallback"):
            drop = {
                i
                for i in selected
                if any(mode in (kind, "both", "fallback") for kind, *_ in contacts.get(i, []))
            }
            fallback = mode == "fallback"
            report = list(
                scores(probs, ids if fallback else ids - drop, drop if fallback else set())
            )
            verify(len(report) == 6, "lost evaluation date")
            for d, n, miss, changed, x, y in report:
                batch = [i for i in byday[d] if fallback or i not in drop]
                actual = [reference[i][1] for i in batch]

                def loss(k):
                    return mean(
                        (reference[i][2 if i in drop else k] - v) ** 2
                        for i, v in zip(batch, actual, strict=True)
                    )

                count = sum(reference[i][3] != reference[i][4] for i in batch if i not in drop)
                verify(
                    (len(batch), sum(actual), count, loss(2) - loss(3), loss(2) - loss(4))
                    == (n, miss, changed, x, y),
                    "bad daily table",
                )
        if ticks == 20000:
            drop = set(contacts) & selected
            verify(drop == {2823, 2824, 3016, 3017, 3096, 3097}, "membership")
            # Independent April table from the reference probabilities and the
            # rational sweep. Check all 37 single deletions against the SQL path.
            b = set(byday["2015-04-01"])
            a = {i for i in reference if probs[i].tag == "sw091a"}

            def direct(keep):
                def saving(i, j):
                    row = reference[i]
                    return (row[2] - row[1]) ** 2 - (row[j] - row[1]) ** 2

                return tuple(mean(saving(i, j) for i in keep) for j in (3, 4))

            leave_one = {i: direct(b - {i}) for i in b}
            verify(len(leave_one) == 37, "April single omissions")
            for i, result in leave_one.items():
                verify(next(scores(probs, b - {i}))[4:] == result, "single omission")
            for j in (0, 1):
                verify({i for i in b if leave_one[i][j] < F(1, 200)} == {2824}, "April exception")
            verify(all(len(contacts.get(i, [])) < 2 for i in b), "two matches on 091b")
            verify(a & contacts.keys() == {2679}, "091a single match")
            other = direct(a - contacts.keys())
            verify(other == next(scores(probs, a - contacts.keys()))[4:], "091a values")
            verify(other[0] < F(1, 200) <= other[1], "091a floor")
            print("April: 37 single omissions, two-match 091b and one-match 091a agree.")
            apr = set(byday["2015-04-01"]) - drop

            def best(key):
                _, y, p, c, z, _, _ = reference[key]
                return (p - y) ** 2 - min((w - y) ** 2 for w in (p, c, z))

            table = (HERE / "Bound.lean").read_text()
            verify(mean(map(best, apr)) == certificate(probs, apr, table), "oracle")
            try:
                certificate(probs, apr, table.replace("⟨42, 50, 50⟩", "⟨42, 49, 50⟩"))
            except ValueError as err:
                verify("Lean input" in str(err), "wrong failure")
            else:
                raise AssertionError("corrupt table accepted")
    print("PASS: five widths x five scoring policies x six dates. Prefix and corruption checks OK.")

    # Another interpretation of a shared mark: suppose only the later tail mark
    # of 2822 is extraneous. Keep the rest of the absolute times and labels.
    altered_calls = dict(calls)
    altered_calls[2822] = calls[2822][:5] + calls[2822][6:]
    verify(all(calls[i][:3] == altered_calls[i][:3] for i in calls), "changed opening")
    remaining = set()
    for i in selected:
        left, middle = reference[i][-2:]
        if overlaps(*(altered_calls[k] for k in (left, middle, i)), F(1, 500)):
            remaining.add(i)
    verify(remaining == {3016, 3017, 3096, 3097}, "tail-only removal")
    table = list(scores(probs, ids - remaining))
    verify(len(table) == 6 and min(d[-1] for d in table) >= F(1, 200), "tail-only floor")
    print("Ignore only click six on 2822: four flags, all six dates pass")
    db.close()


if __name__ == "__main__":
    check(Path(sys.argv[1]))
