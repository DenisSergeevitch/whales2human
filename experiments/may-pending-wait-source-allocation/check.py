"""Recount the May bounds by choosing a joint allocation for each pair."""

import itertools
import json
import runpy
import subprocess
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
scorer = runpy.run_path(str(HERE / "score.py"))


def table(name):
    # Reuse byte verification only. The joint choices are rebuilt independently.
    return list(scorer["records"](name))


def local_choices(case, rows):
    c, b = int(case["C"]), int(case["B"])
    choices = []
    for label, x, y in (
        ("original", c, b), ("swap", b, c), ("both B", b, b), ("both C", c, c)
    ):
        included = True
        for column, chosen, original in (("C_margin", x, c), ("B_margin", y, b)):
            signs = [
                Decimal(r[column]) if r and r["status"] == "ok" and r[column] else Decimal(0)
                for r in rows
            ]
            if all(v > 0 for v in signs) and chosen != original:
                included = False
            if all(v < 0 for v in signs) and chosen == original:
                included = False
        if included:
            choices.append((label, x, y))
    return choices


def independent(cases, measurements, guard):
    groups = defaultdict(list)
    for c in cases:
        groups[c["name"]].append(c)
    legal = defaultdict(set)
    extremes = {}
    for name, group in groups.items():
        choices = []
        for c in group:
            clips = [
                r for r in measurements
                if r["source"] == "May" and r["C"] == c["C"] and r["B"] == c["B"]
                and int(r["k"]) == int(c["k"]) + 1 and r["j"] == "1" and r["phone"] == "0"
                and r["guard"] == str(guard) and int(r["width"]) in (30, 75)
            ]
            clips += [None] * (2 - len(clips))
            choices.append(local_choices(c, clips))
        totals = []
        for assignment in itertools.product(*choices):
            owners = defaultdict(set)
            for c, (_, x, y) in zip(group, assignment):
                owners[c["C"], str(int(c["k"]) + 1)].add(x)
                owners[c["B"], "1"].add(y)
            if any(len(owners_at_mark) > 1 for owners_at_mark in owners.values()):
                continue
            total = Decimal(0)
            for c, (label, _, _) in zip(group, assignment):
                legal[name, int(c["C"]), int(c["k"]) + 1, int(c["B"])].add(label)
                if label == "original":
                    total += Decimal(c["delta"])
            totals.append(total)
        assert totals, f"No consistent assignment in {name}"
        extremes[name] = (min(totals), max(totals), len(totals))
    return legal, extremes, groups


def main():
    scored = json.loads(subprocess.check_output([sys.executable, "-I", str(HERE / "score.py")]))
    measurements = table("sound_order")
    cases = [r for r in table("transfer_cases") if r["panel"] == "core_wearer" and r["controls"]]
    n = len(cases)
    assert n == scored["n"] == 12
    assert sum(Decimal(c["delta"]) for c in cases) / n == Decimal(scored["original"])
    print(f"{n} matched sets, all-listed {Decimal(scored['original']):+.2f} ms")
    for guard in (9, 12):
        legal, extremes, groups = independent(cases, measurements, guard)
        result = scored[str(guard)]
        assert legal == {tuple(r[:4]): set(r[-1]) for r in result["cases"]}
        assert {key: [str(lo), str(hi), n] for key, (lo, hi, n) in extremes.items()} == result["sheets"]
        low = sum(e[0] for e in extremes.values())
        high = sum(e[1] for e in extremes.values())
        assert (low / n, high / n) == tuple(map(Decimal, result["range"]))
        for name, (lo, hi, _) in extremes.items():
            if n != len(groups[name]):
                count = n - len(groups[name])
                expected = ((low - lo) / count, (high - hi) / count)
                assert expected == tuple(map(Decimal, result["without"][name]))
        for label, count in result["counts"].items():
            assert count == sum(label in labels for labels in legal.values())
        assert result["unresolved"] == sum(len(labels) > 1 for labels in legal.values())
        print(f"guard {guard} ms: {low / n:+.2f} to {high / n:+.2f} ms, "
              f"{result['unresolved']}/{n} ambiguous sets")
    print("PASS independent joint-allocation recount")


if __name__ == "__main__":
    main()
