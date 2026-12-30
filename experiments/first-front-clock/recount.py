"""Recount the decision rules and rival totals without reading any audio."""

import csv
from pathlib import Path


def load(table):
    with (Path(__file__).parent / "results" / (table + ".tsv")).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def total(rows, field):
    return sum(int(r[field]) for r in rows)


def extra(rows):
    return 2 * total(rows, "center") - total(rows, "left") - total(rows, "right")


def recount():
    attr = load("attrition")
    scores = load("original-replayed")
    diag = load("diagnostics")
    clocks = load("held-baselines")
    assert len(attr) == 20 and len(scores) == 5 and len(diag) == 80
    for s in scores:
        code = s["code"]
        subset = [r for r in attr if r["code"] == code]
        assert len(subset) == 4 and {r["rec"] for r in subset} == set("ABCD")
        for r in subset:
            assert int(r["coherent"]) == int(r["issued"]) + sum(
                int(r[k]) for k in ("negative", "short", "long")
            )
            assert int(r["issued"]) == int(r["tail"]) + int(r["scored"])
        n = total(subset, "scored")
        hit = total(subset, "center")
        oracle = total(subset, "constant")
        assert (n, hit, oracle) == tuple(int(s[k]) for k in ("n", "hit", "constant"))
        covered = n >= 40 and sum(int(r["scored"]) >= 10 for r in subset) >= 2
        passing = (
            100 * hit >= 15 * n
            and 5 * extra(subset) >= n
            and 20 * (hit - oracle) >= n
            and hit > total(subset, "same")
            and all(extra([r for r in subset if r["rec"] != site]) > 0 for site in "ABCD")
        )
        result = "few" if not covered else "pass" if passing else "fail"
        assert result == s["result"]
        print(code, hit, "of", n, "best fitted constant", oracle, result)
    held = [r for r in clocks if r["code"] == "D29"]
    assert len(held) == 88
    assert [total(held, k) for k in ("fixed_hit", "online_hit", "mid_hit")] == [7, 6, 0]
    for name in ("all", "next-only", "disjoint", "isolated"):
        rows = [r for r in diag if r["code"] == "D29" and r["subset"] == name]
        assert len(rows) == 4
        print(
            "D29",
            name,
            *[total(rows, k) for k in ("issues", "center", "constant", "fixed", "online")],
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    recount()
