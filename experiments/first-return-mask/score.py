"""Audit the #359 first-return control. No packages or network required."""

import argparse
import csv
import hashlib
import itertools
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = ["106a", "114b", "119a", "061b", "078a", "085a", "090a"]
K = 200
S = K * 10**9
H = 7 * S // 2
BANDS = ((S // 4, 2 * S), (5 * S // 2, H))
REASONS = ("join", "early", "edge", "alone", "ok")


def ticks(x):
    return K * round(float(x) * 10**9)


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S01 release")
    groups = defaultdict(list)
    loss = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            rec = row["REC"]
            if rec[2:6] not in TAGS:
                loss["outside"] += 1
                continue
            start = ticks(row["TsTo"])
            n = int(row["nClicks"])
            duration = sum(max(0, ticks(row[f"ICI{i}"])) for i in range(1, n))
            if duration:
                groups[rec].append(
                    (start, start + duration, int(row["Whale"]), line, n)
                )
            else:
                loss["zero"] += 1
    for rec, calls in sorted(groups.items()):
        stop = max(x[1] for x in calls)
        roles = sorted({x[2] for x in calls})
        if len(roles) < 2 or stop - min(calls)[0] < 28 * S:
            loss.update({"excluded_rec": 1, "excluded_rows": len(calls)})
            continue
        loss.update({"rec": 1, "rows": len(calls), "clicks": sum(x[4] for x in calls)})
        for b in roles:
            own = sorted(x[0] for x in calls if x[2] == b)
            if len(set(own)) != len(own):
                raise ValueError("Tied starts")
            yield rec, calls, own, b, stop
    print("inventory", dict(loss))


def history(b, t):
    """Only starts at or before t contribute to B's age."""
    j = bisect_right(b, t) - 1
    return j, t - b[j] if j >= 0 else None


def status(b, t, stop):
    """Apply the retrospective follow-up screen separately from age."""
    j, u = history(b, t)
    if j < 0:
        return "early", ()
    if j == len(b) - 1:
        return "join", ()
    if t + H > stop:
        return "edge", ()
    return "candidate", (j, u)


def hits(b, t):
    i = bisect_right(b, t)
    return tuple(int(i < len(b) and a < b[i] - t <= z) for a, z in BANDS)


def audit(calls, b, role, stop, total, details):
    low = min(calls)[0] - S
    span = stop + S - low
    offsets = [5 * S + k * ((span - 10 * S) // K) for k in range(K)]
    rotated = [sorted(low + (x - low + d) % span for x in b) for d in offsets]
    # The longest allowable ages (in integer ticks) for each linear interval.
    caps = sorted(
        (
            (min(y - x - 1, stop - H - x), i)
            for i, (x, y) in enumerate(itertools.pairwise(b))
        ),
        reverse=True,
    )
    for _, e, a, line, _ in calls:
        if a == role:
            continue
        total["anchors"] += 1
        why, state = status(b, e, stop)
        if state:
            j, u = state
            donors = [b[i] + u for cap, i in caps if cap >= u and i != j]
            why = "ok" if donors else "alone"
        if why != "ok":
            total["exclude_" + why] += 1
            if details:
                print("excluded", line, role, why)
            continue
        # Replace all later marks and insert the earliest possible future start.
        assert history([*b[: j + 1], e + 1], e) == (j, u)
        total["matched"] += 1
        total["pairs"] += bisect_right(b, e + H) - bisect_right(b, e + 5 * S // 2)
        total["age_pairs"] += sum(
            bisect_right(b, t + H) - bisect_right(b, t + 5 * S // 2) for t in donors
        ) / len(donors)
        counts = Counter()
        for k, (d, shifted) in enumerate(zip(offsets, rotated)):
            t = low + (e - low - d) % span
            group, state = status(b, t, stop)
            if state:
                i, v = state
                cap = caps[0] if caps[0][1] != i else caps[1]
                group = "ok" if v <= cap[0] else "alone"
            mark = hits(shifted, e)
            if group == "ok":
                assert mark == hits(b, t)
            counts[group] += 1
            total["pair_draws"] += bisect_right(shifted, e + H) - bisect_right(
                shifted, e + 5 * S // 2
            )
            for w, h in enumerate(mark):
                if h:
                    counts[f"{group}{w}"] += 1
                    if group == "join" and span - b[-1] + b[0] < min(
                        y - x for x, y in itertools.pairwise(b)
                    ):
                        counts[f"short{w}"] += 1
                    if details and group == "join" and counts[f"join{w}"] == 1:
                        print("join-hit", line, role, w, k)
        assert sum(counts[g] for g in REASONS) == K
        if not counts["ok"]:
            total["abstain"] += 1
            if details:
                print("abstain", line, role)
            continue
        total.update(counts)
        total["common"] += 1
        observed = hits(b, e)
        nearest = hits(b, min(donors, key=lambda t: (abs(e - t), t)))
        ages = list(zip(*(hits(b, t) for t in donors)))
        for w in range(2):
            n = sum(counts[f"{g}{w}"] for g in REASONS)
            estimates = (
                observed[w],
                n / K,
                (n - counts[f"join{w}"]) / (K - counts["join"]),
                counts[f"ok{w}"] / counts["ok"],
                sum(ages[w]) / len(donors),
                nearest[w],
            )
            for name, value in zip("ORJCAN", estimates):
                total[name + str(w)] += value
            if details:
                print("case", line, role, w, *estimates, *(counts[g] for g in REASONS))


def report(by_day):
    for name, days in [(k, [k]) for k in TAGS] + [
        ("replay", TAGS),
        ("primary", [k for k in TAGS if k != "061b"]),
    ]:
        c = sum((by_day[k] for k in days), Counter())
        assert c["anchors"] == c["matched"] + sum(
            c["exclude_" + g] for g in REASONS[:-1]
        )
        assert c["matched"] == c["common"] + c["abstain"]
        assert sum(c[g] for g in REASONS) == K * c["common"]
        print(
            name,
            *(
                f"{k}={c[k]}"
                for k in [
                    "anchors",
                    "exclude_early",
                    "exclude_join",
                    "exclude_edge",
                    "exclude_alone",
                    "matched",
                    "abstain",
                    "common",
                    "pairs",
                ]
            ),
            f"rotated={c['pair_draws'] / K:.3f} age={c['age_pairs']:.4f}",
        )
        for w in "01":
            print(
                "  window",
                w,
                "O R J C age nearest",
                *(f"{c[x + w]:.6f}" for x in "ORJCAN"),
                "draws/hits",
                *(f"{g}={c[g]}/{c[g + w]}" for g in REASONS),
                "short",
                c["short" + w],
            )
    for omit in ["none", *[k for k in TAGS if k != "061b"]]:
        c = sum((v for k, v in by_day.items() if k != omit and k != "061b"), Counter())
        deficit = c["R0"] - c["O0"]
        delta = c["R0"] - c["J0"]
        print(
            "omit",
            omit,
            "R-O",
            round(deficit, 5),
            "R-J",
            round(delta, 5),
            "share",
            round(delta / deficit, 6) if deficit > 0 else "undefined",
        )


def test_boundaries():
    b = [0, 4 * S, 8 * S]
    assert status(b, -1, 10 * S)[0] == "early"
    assert status(b, 8 * S, 10 * S)[0] == "join"
    assert status(b, 10 * S - H + 1, 10 * S)[0] == "edge"
    assert status(b, 10 * S - H, 10 * S)[0] == "candidate"
    assert hits(b, 4 * S) == (0, 0)
    for i, (start, end) in enumerate(BANDS):
        assert [hits(b, 4 * S - x)[i] for x in (start, start + 1, end, end + 1)] == [
            0,
            1,
            1,
            0,
        ]
    assert hits([S // 4, S], 0) == (0, 0)  # second start cannot rescue the first


def main():
    test_boundaries()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    totals = {tag: Counter() for tag in TAGS}
    for rec, calls, b, role, stop in read(args.file):
        audit(calls, b, role, stop, totals[rec[2:6]], args.details)
    report(totals)


if __name__ == "__main__":
    main()
