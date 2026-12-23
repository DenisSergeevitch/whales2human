"""Independent S19A reconstruction for #1413 and descriptive diagnostics."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import median, mean

D = 10**7  # raw timing in 100 ns units
S = 2 * D  # double when computing the forecasts


def raw(root):
    paths = {}
    for manifest in ("inputs", "audience-identity"):
        for line in (
            Path(__file__).with_name(manifest + ".sha256").read_text().splitlines()
        ):
            h, k = line.split()
            if k == "S01/sperm-whale-dialogues.csv" or k.startswith("S19A/"):
                p = root / k
                assert sha256(p.read_bytes()).hexdigest() == h
                paths[k[:3]] = p
    with paths["S01"].open(encoding="utf-8-sig", newline="") as s:
        part = [
            (Decimal(r["TsTo"]), r["REC"][6:9])
            for r in csv.DictReader(s)
            if r["REC"].startswith("sw061b")
        ]
    groups = defaultdict(list)
    icis = {}
    with paths["S19"].open(encoding="utf-8-sig", newline="") as s:
        for i, r in enumerate(csv.DictReader(s), 2):
            t = Decimal(r["TsTo"])
            rec = r["REC"]
            if rec == "sw061b00":
                (key,) = {k for u, k in part if abs(u - t) <= Decimal(".0001")}
                rec += "-" + key
            g = [Decimal(r.get(f"ICI{j}") or 0) for j in range(1, int(r["nClicks"]))]
            ok = min(g, default=0) > 0 and abs(
                sum(g) - Decimal(r["Duration"])
            ) <= Decimal(".0005")
            icis[i] = tuple(round(v * D) for v in g)
            groups[rec].append(
                (round(t * D), str(int(r["Whale"])), i, ok, sum(icis[i]))
            )
    return groups, icis


def forecasts(rows):
    # No endpoints, no future rows, no quality or coverage fields in prediction.
    hist = defaultdict(list)
    for u, w in rows:
        k = u // D
        for second in range(k + 1, k + 16):
            hist[second * D].append((u, w))
    prev = None
    for t, h in sorted(hist.items()):
        h.sort()
        if h[-1] == prev or len(set(u for u, w in h)) != len(h):
            continue
        tracks = defaultdict(list)
        for u, w in reversed(h):
            tracks[w].append(u)
        if len(tracks) != 2 or min(map(len, tracks.values())) < 2:
            continue
        due = []
        for series in tracks.values():
            gaps = sorted(u - v for u, v in zip(series[:3], series[1:4]))
            twice = gaps[len(gaps) // 2] + gaps[(len(gaps) - 1) // 2]
            due.append(2 * (series[0] - t) + twice)
        if S // 4 <= min(due) < 5 * S // 4 and max(due) - min(due) <= S // 4:
            yield t, list(tracks), due
            prev = h[-1]


def verify(data, log):
    remaining = {(e["rec"], e["t"]): e for e in log}
    assert len(remaining) == len(log)
    counted = Counter()
    pairs = []
    for rec, rows in sorted(data.items()):
        rows.sort()
        end = max(u + d for u, w, i, ok, d in rows)
        for t, roles, due in forecasts([(u, w) for u, w, *_ in rows]):
            if t > end:
                continue
            assert [(t, roles, due)] == list(
                forecasts([(u, w) for u, w, *_ in rows if u < t])
            )[-1:]
            counted["issued"] += 1
            right = t + 35 * D // 10
            if end < right:
                counted["edge"] += 1
                continue
            win = [r for r in rows if t - 15 * D <= r[0] < right]
            old = [r for r in win if r[0] < t]
            if not all(r[3] for r in win) or len(set(r[0] for r in win)) != len(win):
                counted["bad"] += 1
                continue
            assert max(r[0] + r[4] for r in old) < t
            new = win[len(old) :][:2]
            who = {r[1] for r in new}
            if who == set(roles):
                flag = "pair"
            elif who - set(roles):
                flag = "other"
            else:
                flag = ("none", "one", "repeat")[len(new)]
            counted[flag] += 1
            e = remaining.pop((rec, 2 * t))
            assert [roles, due, flag, [r[2] for r in new]] == [
                e[k] for k in ("roles", "due", "status", "lines")
            ]
            if flag == "one":
                u, w, _, _, length = new[0]
                lead = due[1 - roles.index(w)] - 2 * (u - t)
                if S // 20 <= lead <= 2 * length:
                    counted["one_spans_due"] += 1
                    counted["one_with_1s_after"] += u + length + D < right
            if flag != "pair":
                assert not e["tracks"]
                continue

            def values(r):
                return [
                    2 * (r[0] - t),
                    2 * r[4],
                    [2 * z[4] for z in old if z[1] == r[1]],
                ]

            assert e["tracks"] == [
                values(r) for r in sorted(new, key=lambda r: roles.index(r[1]))
            ]
            (a, w, ia, _, da), (b, z, ib, _, db) = new
            lag = 2 * (b - a)
            late = 2 * (b - t) - due[roles.index(z)]
            lead = lag - late
            diff = lag - 2 * da
            span = S // 20 <= lead <= 2 * da
            lasts = [2 * da] + [2 * r[4] for r in old if r[1] == w]
            # Solve all the handoff inequalities as one feasible duration interval.
            lower = max(lead, lag - S)
            upper = lag - S // 20
            if lead < S // 20 or late < S // 10:
                upper = -1
            h = [int(lower <= v <= upper) for v in lasts]
            separate = [int(v <= lag) for v in lasts]
            counted["span"] += span
            counted["span_late"] += span and late >= S // 10
            counted["span_overlap"] += span and diff < 0
            counted["actual"] += h[0]
            counted["expected"] += mean(h[1:])
            counted["changes"] += len(set(h)) > 1
            pairs.append(
                dict(
                    e,
                    gap=diff,
                    lag=lag,
                    lead=lead,
                    late=late,
                    span=span,
                    separate=separate,
                )
            )
    assert not remaining
    print("verified", len(log), dict(counted))
    assert (
        counted["issued"],
        len(log),
        len(pairs),
        sum(e["gap"] < 0 for e in pairs),
        counted["span"],
    ) == (127, 118, 80, 75, 38)
    assert counted["actual"] == counted["expected"] == counted["changes"] == 0
    return pairs


def copies(pairs, gaps):
    same = 0
    for a, b in combinations(pairs, 2):
        if a["rec"][:5] != b["rec"][:5] or a["rec"][:6] == b["rec"][:6]:
            continue

        def match(i, j):
            x, y = gaps[i], gaps[j]
            return len(x) == len(y) and all(
                abs(u - v) <= D // 500 for u, v in zip(x, y)
            )

        if all(match(i, j) for i, j in zip(a["lines"], b["lines"])):
            same += 1
            if a["gap"] >= 0 or b["gap"] >= 0:
                print("possible repeated separation", a["lines"], b["lines"])
    print("same-day cross-tag links matching both ICI trains in order", same)


def substitutions(pairs):
    obs = expected = delta = 0
    for e in pairs:
        actual, *control = e["separate"]
        obs += actual
        expected += Fraction(sum(control), len(control))
        delta += any(p != actual for p in control)
    return obs, float(expected), delta


def rotate(pairs):
    groups = defaultdict(list)
    for e in pairs:
        groups[e["rec"], tuple(e["roles"])].append(e)
    offsets = Counter()
    for g in groups.values():
        n = len(g)
        for k in range(n):
            for a, b in zip(g, g[k:] + g[:k]):
                x, dx, _ = a["tracks"][0]
                y, dy, _ = b["tracks"][1]
                for label, v in [("time", y), ("error", y + a["due"][1] - b["due"][1])]:
                    offsets[label + " near"] += Fraction(abs(x - v) <= S // 4, n)
                    offsets[label + " overlap"] += Fraction(
                        max(x, v) < min(x + dx, v + dy), n
                    )
                    offsets[label + " outside"] += Fraction(v < 0 or v >= 7 * D, n)
    return offsets


def diagnostic(name, pairs):
    days = defaultdict(list)
    for e in pairs:
        days[e["rec"][:5]].append(e)
    c = rotate(pairs)
    print(
        name,
        len(pairs),
        "near",
        sum(e["lag"] <= S // 4 for e in pairs),
        "overlap",
        sum(e["gap"] < 0 for e in pairs),
        "separate vs earlier and changed",
        *substitutions(pairs),
        "gap median ms",
        median(e["gap"] for e in pairs) * 1000 / S,
    )
    print("rotation", {k: float(v) for k, v in c.items()})
    contrasts = defaultdict(list)
    for day, g in sorted(days.items()):
        r = rotate(g)
        for key in ["time near", "error near", "time overlap", "error overlap"]:
            n = sum(
                e["gap"] < 0 if key.endswith("overlap") else e["lag"] <= S // 4
                for e in g
            )
            contrasts[key].append((n - r[key]) / len(g))
        if name == "all":
            print(
                day,
                "actual near",
                sum(e["lag"] <= S // 4 for e in g),
                "separate",
                *substitutions(g),
            )
    for k, v in contrasts.items():
        drop = [float((sum(v) - d) / (len(v) - 1)) for d in v]
        print(
            k,
            "dates",
            len(v),
            "mean difference, leave one out",
            float(mean(v)),
            min(drop),
            max(drop),
        )


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("data", type=Path)
    args.add_argument("log", type=Path)
    parsed = args.parse_args()
    groups, gaps = raw(parsed.data)
    events = [json.loads(line) for line in parsed.log.read_text().splitlines()]
    pairs = verify(groups, events)
    for e in pairs:
        if e["gap"] >= 0:
            print(
                "separate",
                e["rec"],
                e["lines"],
                "lead, late, gap (ms)",
                *[e[k] * 1000 / S for k in ("lead", "late", "gap")],
            )
    copies(pairs, gaps)
    diagnostic("all", pairs)
    diagnostic("strict from log", [e for e in pairs if e["strict"]])
    for name, g in [("all", pairs), ("strict", [e for e in pairs if e["strict"]])]:
        z = [e for e in g if e["span"]]
        print(
            name,
            "span, already started by due, at least 100ms late, overlap",
            len(z),
            sum(e["late"] <= 0 for e in z),
            sum(e["late"] >= S // 10 for e in z),
            sum(e["gap"] < 0 for e in z),
        )
        print(
            "at least 100ms late with overlap",
            next(
                (e["rec"], e["lines"], e["gap"] * 1000 / S, e["late"] * 1000 / S)
                for e in z
                if e["late"] >= S // 10 and e["gap"] < 0
            ),
        )


if __name__ == "__main__":
    main()
