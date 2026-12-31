"""Verify the counts-only certificate offline. Python 3.11+, no third-party packages.
These checks start from published aggregate costs, not from raw recordings.
"""

from fractions import Fraction
import csv
import json
from pathlib import Path
from itertools import pairwise
from math import isclose

ROOT = Path(__file__).resolve().parent
E = ROOT / "evidence"


def load(name):
    return json.loads((E / (name + ".json")).read_text())


def records(name):
    with (E / (name + ".csv")).open() as f:
        return list(csv.reader(f))[1:]


def prices(table):
    """Price[k] for at least k covered windows, starting at the right end."""
    options = [[0]]
    for i in range(len(table) - 1, -1, -1):
        assert len(table[i]) == i + 1
        v = options[0].copy()
        for j in range(i, len(table)):
            fee = table[j][i]
            if fee is None:
                continue
            assert type(fee) is int and fee >= 0
            for n, c in enumerate(options[j - i]):
                k = j - i + 1 + n
                while len(v) <= k:
                    v.append(10**30)
                v[k] = min(v[k], fee + c)
        for k in range(len(v) - 1, 0, -1):
            v[k - 1] = min(v[k - 1], v[k])
        options.insert(0, v)
    return options[0]


def total(parts):
    cur = [0]
    for q in parts:
        cur = [
            min(cur[k - i] + q[i] for i in range(max(0, k - len(cur) + 1), min(len(q), k + 1)))
            for k in range(len(cur) + len(q) - 1)
        ]
    assert cur[0] == 0 and all(a <= b for a, b in pairwise(cur))
    return cur


def check_dates(groups, rows):
    """Recount actual protections from the challenge diagonal. Neither direction is a date."""
    totals = {}
    fees = {}
    for g in groups:
        day = g["tag"][:-1]
        r = totals.setdefault(day, [0, 0, 0, 0])
        r[0] += g["n"]
        for cover, loss in zip(g["margin"], g["challenge"], strict=True):
            fee, exposed = cover[-1], loss[-1]
            assert fee is None or fee >= 6
            assert exposed in (0, 1) and (not exposed or fee == 6)
            if fee is not None:
                fees.setdefault(day, []).append(fee)
            r[1] += fee is not None
            r[2] += fee == 6
            r[3] += exposed
    assert len(totals) == len(rows) == 7
    assert sum(v[0] for v in totals.values()) == 55
    # Reconstruct the uncapped minimum: ties in the old combine() prefer later dates.
    before = {}
    needed = 35
    for day in sorted(totals, reverse=True):
        before[day] = min(needed, totals[day][2])
        needed -= before[day]
    assert needed == 0 and max(before.values()) == 9
    assert sum(v[3] for v in totals.values()) == 35
    for day, line in zip(sorted(totals), rows, strict=True):
        n, available, six, selected = totals[day]
        assert line[0] == day
        assert list(map(int, line[1:])) == [
            n,
            available,
            six,
            before[day],
            selected,
            35 - selected,
            20 + selected,
        ]
        assert 35 - selected >= 28
    # Optional design: survive a whole date and one more lost group, one cover per target.
    for n in range(29, 37):
        assert sum(min(v[1], n - 29) for v in totals.values()) < n
    allocation = [min(v[1], 8) for day, v in sorted(totals.items())]
    assert allocation == [2, 7, 5, 8, 5, 8, 2] and sum(allocation) == 37
    combined = sum(
        sum(sorted(fees[day])[:k]) for day, k in zip(sorted(totals), allocation, strict=True)
    )
    assert combined == 223 < 38 * 6
    print("One lost date plus one more group, 37 covers:", combined, "marks")
    # Include the seventh-mark candidate in the capacity, even if we ignore its extra cost.
    assert sum(sorted(v[1] for v in totals.values())[:4]) == 14
    # Fewer than 35 chains cannot work.
    for n in range(28, 35):
        assert sum(min(v[1], n - 28) for v in totals.values()) < n
    print(
        "One lost date, all 55 outcomes: worst protected",
        35 - max(before.values()),
        "->",
        35 - max(v[3] for v in totals.values()),
    )


def check_retained(data, panel, groups, costs):
    # Each excluded target already fits. Deletions cannot close any of its windows.
    streams = data["streams"]
    assert set(streams) == {g["tag"] for g in groups}
    key = "terminal10" if panel == "terminal" else "local"
    dropped = 0
    for g in groups:
        tag = g["tag"]
        row = streams[tag][key]
        assert row["n"] == g["n"]
        assert row["fit"] == sum(v[-1] == 0 for v in g["erase"])
        assert 0 <= row["excluded"] <= row["fit"]
        if tag == "sw14_119b":
            assert row["by_dive"] == ([1, 1] if key == "terminal10" else [5, 5])
            assert row["excluded"] == sum(row["by_dive"])
        else:
            assert row["excluded"] == 0
        dropped += row["excluded"]
    retained = data["retained"][key]
    assert retained == costs[dropped:]
    n = len(retained) - 1
    k = (n + 1) // 2
    possible = retained.count(0) - 1
    if panel == "terminal":
        assert (possible, n, k, retained[k], retained[28]) == (15, 53, 27, 329, 362)
    else:
        assert (possible, n, k, retained[k]) == (51, 219, 110, 1344)
    print(
        f"{panel} excluding affected windows {possible}/{n}, min removals for {k} = {retained[k]}"
    )
    if panel == "terminal":
        print("Min removals for the original 28 =", retained[28])


def check_returns(data):
    before = after = Fraction(0)
    for tag, row in data["streams"].items():
        t, s = row["terminal10"], row["seconds"]
        if tag == "sw14_119b":
            assert s["n"] - s["kept"] == s["fit"] - s["kept_fit"] == 4147
        else:
            assert (s["n"], s["fit"]) == (s["kept"], s["kept_fit"])
        assert 0 < s["kept"] <= s["n"] and 0 <= s["kept_fit"] <= s["kept"]
        assert s["kept_fit"] <= s["fit"] <= s["n"]
        assert s["fit"] - s["kept_fit"] <= s["n"] - s["kept"]
        before += t["n"] * Fraction(s["fit"], s["n"])
        after += (t["n"] - t["excluded"]) * Fraction(s["kept_fit"], s["kept"])
    assert (round(before * 100), round(after * 100)) == (1537, 1350)
    for seconds, hits, brackets, crosses, deep, same, witnesses in (
        ("30", 17, 15, 15, 14, 0, 17),
        ("10", 35, 33, 16, 32, 17, 44),
    ):
        r = data["gaps"][seconds]
        assert r["possible"] == hits and r["bracketed"] == brackets
        assert r["crossing"] == crosses and r["next_deep"] == deep
        assert r["same_80m"] == r["same_spell"] == r["same_120m"] == same
        assert r["left_edge"] == 0 and r["right_edge"] == r["shallow_by_edge"] == 2
        assert r["witnesses"] == witnesses and r["has_missing"] == 1
        assert r["shortest_right_us"] == 3168756625
        assert r["shortest_bracket_us"] == (875348283 if seconds == "30" else 10035492)
        print(seconds, "s gaps", hits, "bracketed", brackets, "same deep spell", same, "/ 55")
    print(
        f"Direction-weighted reference {float(before):.2f}/55, after exclusions {float(after):.2f}/53"
    )


def interval_costs(c):
    sensitivity = load("interruptions")
    raw = (E / "intervals.jsonl").read_text().splitlines()
    records_by_stream = [json.loads(line) for line in raw]
    assert len(records_by_stream) == 28
    with (E / "budgets.csv").open() as f:
        schedule = list(csv.DictReader(f))
    assert [int(x["k"]) for x in schedule] == list(range(230))
    for name, n, cost, check, budget in [
        ("terminal", 55, 296, 168, 210),
        ("local", 229, 1204, 652, 742),
    ]:
        k = (n + 1) // 2
        groups = [t for t in records_by_stream if t["panel"] == name]
        assert (
            len(groups) == len({t["tag"] for t in groups}) == 14
            and sum(t["n"] for t in groups) == n
        )
        solutions = {}
        for label, col in [
            ("erase", "erase"),
            ("trust", "trust"),
            ("margin", "trust_1s"),
            ("challenge", None),
        ]:
            assert all(len(t[label]) == t["n"] for t in groups)
            v = total(prices(t[label]) for t in groups)
            solutions[label] = v
            if col:
                for i, row in enumerate(schedule):
                    assert row[name + "_" + col] == (str(v[i]) if i < len(v) else "")
        erase = solutions["erase"]
        assert len(erase) == n + 1
        check_retained(sensitivity, name, groups, erase)
        m = c["panels"]["terminal10" if n == 55 else "local"]["free"]
        assert erase.count(0) - 1 == m["upper"] == m["fit"]
        assert erase[k - 1] < cost and erase[k] == cost == m["price_half"]
        assert solutions["trust"][k] == m["protect"][0]
        assert solutions["margin"][k] == m["protect"][1] == check
        r = 35 if n == 55 else 130
        trials = solutions["challenge"]
        saved = c[name + "_audit"]["cautious"][str(r)]
        assert saved["verify"] == solutions["margin"][r] == budget
        assert len(trials) == n + 1 and trials.count(0) - 1 == n - r
        assert trials[k] == 8 and saved["can_fail"] == 7
        upper = max(i for i, cost0 in enumerate(trials) if cost0 <= 7)
        assert upper == (27 if n == 55 else 113)
        single = sorted(row[-1] for b in groups for row in b["erase"])
        if n == 55:
            check_dates(groups, records("date-loss"))
            shape = c["chain"]
            listing = (
                (ROOT / "Terminal.lean")
                .read_text()
                .split("def fees : List Nat := ", 1)[1]
                .split("def debt", 1)[0]
            )
            assert single == json.loads(listing)
            assert shape["minimum_same_tag_start_separation_s"] > 180
            assert (
                sum(single[:28]) == 296
                and sum(max(0, 31 - v) for v in single) == shape["discount"] == 572
            )
            assert shape["covered"] == 35 and shape["probes_per_target"] == 6
            assert shape["confirmed_if_accepted"] == 210
        else:
            assert single[114] == 32 and sum(single[:115]) == 1469
            assert sum(single[:120]) == 1634  # The ten excluded starts cost zero individually.
        print(
            name,
            "possible",
            m["fit"],
            "/",
            n,
            "min removals",
            cost,
            "selected",
            budget,
            "after 7 failures <=",
            upper,
        )

    check_returns(sensitivity)


def alerts(c):
    bands = [list(map(int, row)) for row in records("bands")]
    assert len(bands) == 12 and bands[0][0] == 3 and bands[-1][1] == 480
    assert all(x[1] == y[0] for x, y in pairwise(bands))
    lean = (ROOT / "RiseWarning.lean").read_text()
    for i, (lo, hi, f, m, k, miss, slack) in enumerate(bands):
        assert lo < hi and 0 <= k <= min(f, m) and 0 < f and miss == f - k
        assert 5 * f - 6 * m - 5 * k == slack >= 0
        assert f"(c{i} : {lo} ≤ u → u ≤ {hi} → Counts n h {f} {m} {k})" in lean
    witness = records("attained")
    assert len(witness) == len({day for day, *_ in witness}) == 7
    assert all(abs(int(t)) == 5 and 0 <= int(h) <= int(n) for d, t, n, h, b in witness)
    assert tuple(sum(int(r[i]) for r in witness) for i in (2, 3, 4)) == (11, 5, 229)
    a = c["warnings"]["totals"]
    assert (a["wait30_hits_0"], a["wait30_alerts"]) == (4, 14)
    assert (a["issue_guard_hits_0"], a["issue_guard_alerts"]) == (1, 1)
    assert a["wait30_hits_0"] == c["endpoint_counts"]["warnings_to_local"]
    print("Compulsory warning precision: 4/14 at 30 s, ceiling 5/11 over 3..480 s")


def audit():
    c = load("counts")
    interval_costs(c)
    alerts(c)
    g = c["grid"]["base"]
    assert (g["all"], g["n"], g["missing"], g["unique_times"]) == (6494, 6455, 39, 6139)
    row = next(t for t in g["thresholds"] if t["wait"] == 30)
    assert tuple(row[k] for k in ("n", "hits", "hit_starts", "lost")) == (371, 116, 19, 13)
    for name in ("own", "context", "plus", "earlier"):
        value = float(Fraction(g["exact"][name]))
        assert isclose(value, g["loss"][name], abs_tol=1e-11)
        assert abs(value - g["unrounded"][name]) < 1e-8
    assert all(b["omit_gain"]["context"] < 0 for b in g["groups"])
    assert g["loss"]["context_gain"] < 0
    assert row["inc"] < 0.005 < row["inc_missing"]
    assert 0 < Fraction(c["increment_bound"]["all"]["max_gain"]) < Fraction(4071, 10**6)
    for panel, n, v in [
        ("all10", 83, 41),
        ("all20", 83, 41),
        ("terminal10", 55, 17),
        ("local", 229, 61),
    ]:
        q = c["panels"][panel]["free"]
        assert sum(k["n"] for k in q["by_day"].values()) == q["n"] == n
        assert sum(k["fit"] + k["unknown"] for k in q["by_day"].values()) == v == q["upper"]
        assert all(
            [v - k["fit"] - k["unknown"], n - k["n"]] == q["omit"][day]
            for day, k in q["by_day"].items()
        )
    assert c["panels"]["all10"]["stress"]["upper"] == 42
    print("PASS. Conditional on published counts. Use replay.py to verify the measurements.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    audit()
