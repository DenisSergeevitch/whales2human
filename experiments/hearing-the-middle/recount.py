"""Recount the headline comparisons from the public summaries. No audio or external packages."""

import csv
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / (name + ".tsv")).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def contrast(row):
    score = float(row["hit"]) - (float(row["left"]) + float(row["right"])) / 2
    assert abs(score - float(row["score"])) < 2e-9
    return score


def gain(rows):
    assert set(rows) == {"O", "M"}
    return contrast(rows["O"]) - contrast(rows["M"])


def main():
    scores = read("results/score")
    online = read("results/online-score")
    totals = {"May": 647, "Remote": 971}
    for panel, expected, streamed in (
        ("May", 0.044795, -0.002961),
        ("Remote", 0.027806, -0.006639),
    ):
        groups = ["2018-05-20", "2018-05-23"] if panel == "May" else ["Remote"]
        anchored = [
            {r["model"]: r for r in scores if r["sample"] == g and r["model"] in ("O", "M")}
            for g in groups
        ]
        assert sum(int(pair["O"]["n"]) for pair in anchored) == totals[panel]
        a = mean(gain(pair) for pair in anchored)
        s = gain(
            {
                r["model"]: r
                for r in online
                if r["panel"] == panel
                and r["phone"] == "1"
                and r["subset"] == "both"
                and r["model"] in ("O", "M")
                and r["vs"] == "0"
            }
        )
        assert (round(a, 6), round(s, 6)) == (expected, streamed)
        print(panel, "O minus M, anchored and consecutive", round(a, 6), round(s, 6))

    for panel, total, n, matched, other in [
        ("May", 25729, 110, 0.101045, -0.003382),
        ("Remote", 18076, 208, -0.014423, -0.006548),
    ]:
        for tag, count, value in [("triple", n, matched), ("off-triple", total - n, other)]:
            pair = {
                r["model"]: r for r in online
                if r["panel"] == panel and r["phone"] == "1"
                and r["subset"] == tag and r["model"] in ("O", "M") and r["vs"] == "0"
            }
            assert all(int(r["n"]) == count for r in pair.values())
            assert round(gain(pair), 6) == value
            print(panel, tag, count, value)
    joined = read("results/online-join")
    assert sum(int(r["issues"]) for r in joined) == 43900
    assert sum(int(r["rows_triple"]) for r in joined) == 318
    tests = {(r["method"], r["mode"]): r for r in read("launch/tests") if r["cmp"] == "OM"}
    policies = read("launch/policies")
    assert len(tests) == 20 and len(policies) == 40
    for key, test in tests.items():
        pair = [r for r in policies if (r["method"], r["mode"]) == key]
        assert len(pair) == 2 and {r["panel"] for r in pair} == set(totals)
        detects = all(
            int(r["matched"]) / totals[r["panel"]] >= 0.25 and float(r["unmatched_h"]) <= 223.496
            for r in pair
        )
        passed = all(float(test[k]) >= 0.05 for k in totals) and all(
            float(test[k]) > 0
            for k in ("May20", "May23", "May_net", "Remote_net", "min_remote_omit")
        )
        assert int(test["alarm_target"]) == int(detects) == 0
        assert int(test["pressure_pass"]) == int(passed) == 0
        if key == ("within", "strict"):
            matches = sum(int(r["matched"]) for r in pair)
            issued = sum(int(r["issued"]) for r in pair)
            missed = sum(totals.values()) - matches
            assert (matches, issued, missed) == (173, 190, 1445)
            print("Within .99", matches, "matched of", issued, "alarms,", missed, "missed")
    print("20 policies, no two-panel detection pass, no O minus M pass")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
