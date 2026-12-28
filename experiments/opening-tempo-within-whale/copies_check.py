#!/usr/bin/env python3
"""A second count for copies.json. Imports neither copies.py nor score.py: the readers and the plain loops come from check.py,
the list is read here. Python 3.11+, standard library only.

    python3 -I experiments/opening-tempo-within-whale/copies_check.py S19A.csv DominicaCodas.csv
"""
import csv
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check  # noqa: E402

s19a_path, s01_path = map(Path, sys.argv[1:3])
assert check.file_sha256(s19a_path) == check.SHA_S19A and check.file_sha256(s01_path) == check.SHA_S01
saved = json.loads((HERE / "copies.json").read_text(encoding="utf-8"))

PAIRS = {"S19A": [], "DominicaCodas": []}
with (HERE.parents[1] / "tools" / "coda-pairs.csv").open(encoding="utf-8") as f:
    for p in csv.DictReader(f):
        if p["table"] in PAIRS:
            a, b = int(p["line"]), int(p["other_line"])
            PAIRS[p["table"]].append((a, b, int(p["click_twice"] or max(a, b))))

# The pairs of DominicaCodas must be those of S19A, joined by the number of the coda
with s19a_path.open(encoding="utf-8-sig", newline="") as f:
    raw_a = dict(enumerate(csv.DictReader(f), 2))
with s01_path.open(encoding="utf-8-sig", newline="") as f:
    raw_b = dict(enumerate(csv.DictReader(f), 2))
number = {n: r["codaNUM2018"].split(".")[0] for n, r in raw_a.items()}
place = {r["codaNUM2018"]: n for n, r in raw_b.items()}
joined = {frozenset((place.get(number[a]), place.get(number[b]))) for a, b, _ in PAIRS["S19A"]}
assert {frozenset(p[:2]) for p in PAIRS["DominicaCodas"]} == {p for p in joined if None not in p}


def without(rows, table, reading, both):
    lines = {r["idx"] + 1 for r in rows}
    gone = set()
    for a, b, late in PAIRS[table]:
        if reading == "whole_list" or {a, b} <= lines:
            gone |= {a, b} if both else {late}
    return [r for r in rows if r["idx"] + 1 not in gone]


a_all, a_no133b = check.read_s19a(s19a_path), check.read_s19a(s19a_path, skip_tag="sw133b")
b_all = check.read_s01(s01_path)
named = [r for r in b_all if r["idn"] > 0]
clan = {c: [r for r in b_all if r["clan"] == c] for c in ("EC1", "EC2")}
largest = widest = shuffled = 0.0
compared = 0

# How many copies, and how much of S19A is in S01
for name, table, rows in (
    ("S19A, rows before copies are removed", "S19A", a_all),
    ("S01_NAMED_BY_IDN_TYPE", "DominicaCodas", named),
    ("S01_EC1_BY_TYPE", "DominicaCodas", clan["EC1"]),
    ("S01_EC2_BY_TYPE", "DominicaCodas", clan["EC2"]),
):
    whale = {r["idx"] + 1: r["idn"] for r in rows}
    twice = [(whale[a], whale[b]) for a, b, _ in PAIRS[table] if a in whale and b in whale]
    got = {
        "rows": len(rows),
        "to_leave_out_by_the_list": len({late for *_, late in PAIRS[table]}.intersection(whale)),
        "pairs_with_both_rows_here": len(twice),
        "of_these_naming_two_whales": sum(a > 0 and b > 0 and a != b for a, b in twice),
    }
    assert got == saved["copies"][name], (name, got)
    compared += len(got)


def same_coda(r):
    """Is this row of S19A a named row of S01, with the same whale and every gap within 2 ms?"""
    n = place.get(number[r["idx"] + 1])
    if whale_of.get(n) != r["idn"]:
        return False
    a, b = raw_a[r["idx"] + 1], raw_b[n]
    return float(a["nClicks"]) == float(b["nClicks"]) and all(
        abs(float(a[f"ICI{k}"]) - float(b[f"ICI{k}"])) <= 0.002 for k in range(1, r["nc"])
    )


whale_of = {r["idx"] + 1: r["idn"] for r in named}
primary = [r for r in check.dedup_s19a(a_all)[0] if r["idn"] > 0]
early = [r for r in named if int(r["date"][:4]) <= 2012]
got = {
    "s19a_rows": len(primary),
    "same_coda_and_whale_in_s01_named": sum(map(same_coda, primary)),
    "s01_named_rows_2005_2012": len(early),
    "whales_s01_2005_2012": len({r["idn"] for r in early}),
    "whales_in_both": len({r["idn"] for r in early} & {r["idn"] for r in primary}),
}
assert got == saved["one_body"], got
assert not {r["date"] for r in early} & {r["date"] for r in primary}
compared += len(got)
for reading, block in saved["readings"].items():
    if reading == "published":
        one, both = check.dedup_s19a(a_all)
        rows = {
            "S19A_FOCAL_BY_IDN_TYPE": one,
            "S19A_FOCAL_DROP_BOTH_DUPS": both,
            "S19A_FOCAL_NO_SW133B": check.dedup_s19a(a_no133b)[0],
            "S01_NAMED_BY_IDN_TYPE": named,
            "S01_EC1_BY_TYPE": clan["EC1"],
            "S01_EC2_BY_TYPE": clan["EC2"],
        }
    else:
        rows = {
            "S19A_FOCAL_BY_IDN_TYPE": without(a_all, "S19A", reading, False),
            "S19A_FOCAL_DROP_BOTH_DUPS": without(a_all, "S19A", reading, True),
            "S19A_FOCAL_NO_SW133B": without(a_no133b, "S19A", reading, False),
            "S01_NAMED_BY_IDN_TYPE": without(named, "DominicaCodas", reading, False),
            "S01_NAMED_DROP_BOTH": without(named, "DominicaCodas", reading, True),
            "S01_EC1_BY_TYPE": without(clan["EC1"], "DominicaCodas", reading, False),
            "S01_EC2_BY_TYPE": without(clan["EC2"], "DominicaCodas", reading, False),
        }
    rows["S01_NAMED_2005_2012"] = [r for r in rows["S01_NAMED_BY_IDN_TYPE"] if int(r["date"][:4]) <= 2012]
    assert rows.keys() == block["subsets"].keys()
    passes = {}
    for name, chosen in rows.items():
        s = block["subsets"][name]
        by_type = name.endswith("_BY_TYPE")
        items = [
            (r["date"], r["ctype"] if by_type else f"{r['idn']}|{r['ctype']}", r["x"], r["y"])
            for r in chosen
            if by_type or r["idn"] > 0
        ]
        got, cells = check.naive_lodo(items), check.indep_het(items)
        for mine, theirs in (
            (got["n_rows"], "rows"),
            (got["n_rows_scored"], "rows_scored"),
            (got["n_dates"], "dates"),
            (got["n_dates_scored"], "dates_scored"),
            (got["dates_won"], "dates_won"),
            (cells["n_qualifying_cells"], "cells"),
            (cells["n_pos_beta"], "cells_positive"),
        ):
            assert mine == s[theirs], (reading, name, theirs, mine, s[theirs])
            compared += 1
        for mine, theirs in (("lodo_mae_0", "mae_0"), ("lodo_mae_1", "mae_1"), ("lodo_delta_mae", "delta_mae"), ("pooled_beta", "beta")):
            largest = max(largest, abs(got[mine] - s[theirs]))
            compared += 1
        rng = random.Random(27)
        days = got["delta_list"]
        means = [sum(rng.choices(days, k=len(days))) / len(days) for _ in range(1000)]
        gain = [check.lin_pct(means, q) for q in (0.025, 0.975)]
        beta = check.indep_cluster_refit_ci(items, 1000, 28)
        p, mean = check.indep_shuffle_p(items, got["lodo_delta_mae"], 199, 29)
        shuffled = max(shuffled, abs(mean - s["null_mean"]))
        if name == "S19A_FOCAL_BY_IDN_TYPE" and reading != "published":
            cell = [i[0] for i in items if i[1] == "5759|1+1+3"]  # the page: 13 codas of 1 April, an average over 19 codas or over 2
            sizes = cell.count("2015-04-01"), len(cell) - cell.count("2015-04-01"), cell.count("2014-04-29")
            assert sizes == {"once": (13, 19, 17), "whole_list": (13, 2, 0)}[reading], sizes
            compared += 3
            for day, d in saved["s19a_dates"][reading].items():
                slope, middle = check.naive_pooled_ols([i[1:] for i in items if i[0] != day])
                here = [i for i in items if i[0] == day]
                gains = [
                    abs(y - middle[c][1]) - abs(y - middle[c][1] - slope * (x - middle[c][0])) for _, c, x, y in here if c in middle
                ]
                assert (len(here), len(gains)) == (d["rows"], d["scored"]), (reading, day)
                assert (d["gain"] is None) if not gains else abs(sum(gains) / len(gains) - d["gain"]) <= 5.1e-7, (reading, day)
                compared += 3
        widest = max([widest] + [abs(x - y) for x, y in zip([*gain, *beta], [*s["delta_mae_ci95"], *s["beta_ci95"]])])
        passes[name] = got["lodo_delta_mae"] > 0 and gain[0] > 0 and got["pooled_beta"] > 0 and beta[0] > 0 and p <= 0.025
        assert passes[name], (reading, name)
    assert block["verdict"] == "REPLICATED_BOTH"
assert largest <= 5.1e-7, largest
assert shuffled < 0.001, shuffled
print(f"CHECK PASS: {compared} counts, errors and slopes agree (largest difference {largest:.1e}, saved to 6 digits).")
print(f"With other seeds every subset meets the conditions for a primary subset in all three readings. Ends of intervals move by at most {widest:.3f}, the mean of the shuffles by at most {shuffled:.4f}.")
