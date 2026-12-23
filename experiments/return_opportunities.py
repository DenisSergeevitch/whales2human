"""Independent check of the reviewer’s questions on #606 at 34fa10b5.
Run with Python 3.11+ and the path to the S19A CSV. No third-party packages.
"""

import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import groupby
from pathlib import Path


def check(path):
    if (
        sha256(path.read_bytes()).hexdigest()
        != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    ):
        raise ValueError("Wrong S19A file")
    day, tag, rec, gaps, time, role = {}, {}, {}, {}, {}, {}
    bytag, bins = defaultdict(list), defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            day[i] = r["Date"].replace("מרץ", "03").replace("מאי", "05")
            tag[i] = day[i], r["Tag"]
            rec[i] = tag[i], r["REC"]
            role[i] = {"0.0": 0, "1.0": 1, "": None}[r["Focal"]]
            time[i] = D(r["TsTo"])
            n = int(r["nClicks"])
            gaps[i] = tuple(D(r[f"ICI{j}"] or "0") for j in range(1, min(n, 41)))
            bytag[tag[i]].append(i)
            if n >= 4 and len(gaps[i]) == n - 1 and min(gaps[i]) > 0:
                bins[day[i], n].append(i)
    # The first interval is a sorted filter. Check every interval before linking.
    hits = defaultdict(set)
    disputed = set()
    for ids in bins.values():
        order = sorted(ids, key=lambda i: gaps[i][0])
        for j, a in enumerate(order):
            for b in order[j + 1 :]:
                if gaps[b][0] - gaps[a][0] > D(".002"):
                    break
                if tag[b] == tag[a] or any(
                    abs(x - y) > D(".002") for x, y in zip(gaps[a], gaps[b])
                ):
                    continue
                hits[a, tag[b]].add(b)
                hits[b, tag[a]].add(a)
                if role[a] == role[b] == 1:
                    disputed.update([a, b])
    links = {
        (a, b)
        for (a, _), h in hits.items()
        if len(h) == 1
        for b in h
        if hits[b, tag[a]] == {a}
    }
    options = defaultdict(list)
    for a, b in links:
        if a in disputed or (role[a], role[b]) != (1, 0):
            continue
        if any(
            tag[i] == tag[a]
            and tag[j] == tag[b]
            and 0 < time[a] - time[i] <= 60
            and 0 < time[b] - time[j] <= 60
            and abs(time[b] - time[j] - time[a] + time[i]) <= D(".1")
            for i, j in links
        ):
            options[a].append(b)

    def pick(i):
        # Opposite focal class, including an unknown label as a possible obstruction.
        eligible = [
            j
            for j in bytag[tag[i]]
            if role[j] != role[i] and 0 <= time[j] - time[i] <= 8
        ]
        if not eligible:
            return
        t = min(time[j] for j in eligible)
        earliest = [j for j in eligible if time[j] == t]
        if len(earliest) == 1 and t != time[i] and role[earliest[0]] is not None:
            return earliest[0]

    paired, one = [], []
    for a, bs in sorted(options.items()):
        if len(bs) != 1:
            continue
        (b,) = bs
        x, y = pick(a), pick(b)
        if x:
            (paired if y else one).append((a, b, x, y))
    if (len(links) // 2, len(options), len(paired), len(one)) != (308, 128, 34, 34):
        raise ValueError("Selection mismatch")
    print("paired A-only", len(paired), len(one))
    waits, same, close = [], 0, 0
    for a, b, x, y in paired:
        u, v = time[x] - time[a], time[y] - time[b]
        waits.append(abs(u - v))
        count = len(gaps[x]) == len(gaps[y])
        ok = count and max(abs(m - n) for m, n in zip(gaps[x], gaps[y])) <= D(".010")
        same += count
        close += ok
        if not ok:
            print(
                "check", a, b, x, y, u, v, "clicks", len(gaps[x]) + 1, len(gaps[y]) + 1
            )
    print(
        "distinct",
        *[len({e[k] for e in paired}) for k in (2, 3)],
        "count",
        same,
        "gaps",
        close,
    )
    print(
        "mean, maximum ms",
        1000 * sum(waits) / len(waits),
        1000 * max(waits),
        "eligible for 100 ms either side",
        sum(w >= D(".2") for w in waits),
    )
    non = [
        e
        for e in one
        if any(
            i == e[2]
            and tag[j] == tag[e[1]]
            and role[j] == 0
            and abs(time[j] - time[e[1]] - time[i] + time[e[0]]) <= D(".1")
            for i, j in links
        )
    ]
    for name, cases in [("paired", paired), ("A-only", one), ("linked subset", non)]:
        for label, subset in [
            ("all", cases),
            (
                "omit March 31",
                [e for e in cases if day[e[0]].split("-")[:2] != ["31", "03"]],
            ),
        ] + [
            (d, list(rows))
            for d, rows in groupby(
                sorted(cases, key=lambda e: day[e[0]]), lambda e: day[e[0]]
            )
        ]:
            has, prior = set(), set()
            for _, b, _, _ in subset:
                focal = [
                    time[j] for j in bytag[tag[b]] if rec[j] == rec[b] and role[j] == 1
                ]
                if focal:
                    has.add(b)
                    if min(focal) < time[b]:
                        prior.add(b)
            print(
                name,
                label,
                "cues, focal anywhere, earlier",
                len(subset),
                len(has),
                len(prior),
                "REC counts",
                len({rec[b] for a, b, x, y in subset}),
                len({rec[b] for b in has}),
                len({rec[b] for b in prior}),
            )
        print("marks per REC", sorted(Counter(rec[b] for a, b, x, y in cases).values()))
    print(
        "B REC shared by both categories",
        len({rec[b] for a, b, x, y in paired} & {rec[b] for a, b, x, y in one}),
    )

    # See return-review-plan.md.
    # Review sensitivity. Broader screen is deliberately not anchor-conditioned.
    tag_counts = Counter(d for d, t in bytag)
    other = defaultdict(list)
    for i, j in links:
        other[i].append(j)
    focal_rec = {rec[i] for i in role if role[i] == 1}
    for strict in (True, False):
        selected = []
        for i, focal_flag in role.items():
            if focal_flag != 1 or tag_counts[day[i]] < 2:
                continue
            later = [
                j for j in bytag[tag[i]] if role[j] == 0 and 0 < time[j] - time[i] <= 8
            ]
            x = (
                pick(i)
                if strict
                else min(later, key=lambda j: (time[j], j), default=None)
            )
            if x is not None:
                selected.append((i, x))
        linked = [(a, x, other[x][0]) for a, x in selected if len(other[x]) == 1]
        print(
            "wider",
            "screened" if strict else "next later",
            "cues",
            len(selected),
            "distinct targets",
            len({x for a, x in selected}),
            "distinct linked targets",
            len({x for a, x, y in linked}),
            "multiple",
            sum(len(other[x]) > 1 for a, x in selected),
        )
        if strict:
            first_screen = set(selected)
        else:
            print("extra cue rows", sorted(a for a, x in set(selected) - first_screen))
        for label, rows in [
            ("all", linked),
            ("focal present", [e for e in linked if rec[e[2]] in focal_rec]),
            ("omit March 31", [e for e in linked if day[e[0]] != "31-03-2015"]),
        ] + [
            (d, [e for e in linked if day[e[0]] == d])
            for d in sorted({day[a] for a, x in selected})
        ]:
            print(
                label,
                "linked, other focal, nonfocal",
                len(rows),
                sum(role[y] == 1 for a, x, y in rows),
                sum(role[y] == 0 for a, x, y in rows),
            )

    def previous(i):
        seq = sorted(
            (time[i] - time[j], j)
            for j in bytag[tag[i]]
            if role[j] != role[i] and 0 <= time[i] - time[j] <= 15
        )
        if len(seq) < 2 or any(
            age == 0 or role[j] is None or sum(t == age for t, k in seq) > 1
            for age, j in seq[:2]
        ):
            return
        age, older = [v[0] for v in seq[:2]]
        # Next start <= cue + 2, relative to the previous selected start.
        if (4 - age <= 2) != (age >= 2):
            raise ValueError("Elapsed-time predictions differ")
        return age, older, older - age <= age + 2, age >= 2

    histories = []
    for a, bs in options.items():
        if len(bs) == 1:
            b = bs[0]
            left, right = previous(a), previous(b)
            if left and right:
                histories.append((a, b, left, right))
    print(
        "histories, aligned both starts, pace predictions agree",
        len(histories),
        sum(
            max(abs(l[i] - r[i]) for i in (0, 1)) <= D(".1") for a, b, l, r in histories
        ),
        sum(l[2] == r[2] for a, b, l, r in histories),
    )
    for k in (0, 1):
        for omit in (False, True):
            cases = []
            for a, b, x, y in paired:
                if (omit and day[a] == "01-04-2015") or not (
                    previous(a) and previous(b)
                ):
                    continue
                i, j = ((a, x), (b, y))[k]
                _, _, pace, elapsed = previous(i)
                early = time[j] - time[i] <= 2
                cases.append((pace == early, elapsed == early, not early))
            print(
                "AB"[k],
                "omit April 1",
                omit,
                "cases, pace, elapsed, late",
                len(cases),
                *map(sum, zip(*cases)),
            )
    print(
        "near deadline",
        [
            (a, b, time[x] - time[a], time[y] - time[b])
            for a, b, x, y in paired
            if min(abs(time[x] - time[a] - 2), abs(time[y] - time[b] - 2)) <= D(".1")
        ],
    )
    later = [
        min(
            (
                time[j] - time[b]
                for j in bytag[tag[b]]
                if role[j] == 1 and time[j] > time[b]
            ),
            default=None,
        )
        for a, b, x, y in one
    ]
    print(
        "A-only later B focal, within 100 seconds, minimum wait",
        sum(t is not None for t in later),
        sum(t is not None and t <= 100 for t in later),
        min((t for t in later if t is not None), default=None),
    )


if __name__ == "__main__":
    check(Path(sys.argv[1]))
