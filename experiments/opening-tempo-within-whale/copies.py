#!/usr/bin/env python3
"""#3181 again, with codas that two tags recorded counted once. Rules: copies-plan.md.

Everything but the choice of rows comes from score.py. Python 3.11+, standard library only.

    python3 -I experiments/opening-tempo-within-whale/copies.py S19A.csv DominicaCodas.csv [--out copies.json]
"""
import argparse
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "tools")]
import coda_pairs  # noqa: E402
import score  # noqa: E402

LAST_EARLY_YEAR = "2012"
DATES = "2014-04-29", "2015-04-01"  # looked at after the score: what moves the gain of `whole_list` in S19A


def line(row):
    return row.row_idx + 1  # the list counts the header as line 1


def pairs_here(rows, table):
    """The pairs of the list with both rows among these"""
    here = {line(r) for r in rows}
    return [p for p in coda_pairs.listed(table) if {p["line"], p["other_line"]} <= here]


def leave_out(rows, table, reading, both=False):
    """The rows without copies. `once`: only pairs with both rows here. `whole_list`: every pair of the list"""
    pairs = pairs_here(rows, table) if reading == "once" else coda_pairs.listed(table)
    out = {n for p in pairs for n in ((p["line"], p["other_line"]) if both else (coda_pairs.behind(p),))}
    return [r for r in rows if line(r) not in out]


def choose(reading, s19a, s01):
    """The rows of every subset under one reading"""
    if reading == "published":
        one, both, _ = score.dedup_s19a_cross_tag(s19a)
    else:
        one, both = (leave_out(s19a, "S19A", reading, b) for b in (False, True))
    named = [r for r in s01 if r.idn > 0]
    clans = {c: [r for r in s01 if r.clan == c] for c in ("EC1", "EC2")}
    if reading != "published":
        named_both = leave_out(named, "DominicaCodas", reading, both=True)
        named = leave_out(named, "DominicaCodas", reading)
        clans = {c: leave_out(rows, "DominicaCodas", reading) for c, rows in clans.items()}
    subsets = {
        "S19A_FOCAL_BY_IDN_TYPE": [r for r in one if r.idn > 0],
        "S19A_FOCAL_DROP_BOTH_DUPS": [r for r in both if r.idn > 0],
        "S19A_FOCAL_NO_SW133B": [r for r in one if r.idn > 0 and r.tag.lower() != "sw133b"],  # no such row is the wearer's
        "S01_NAMED_BY_IDN_TYPE": named,
        "S01_EC1_BY_TYPE": clans["EC1"],
        "S01_EC2_BY_TYPE": clans["EC2"],
        "S01_NAMED_2005_2012": [r for r in named if r.date[:4] <= LAST_EARLY_YEAR],
    }
    if reading != "published":
        subsets["S01_NAMED_DROP_BOTH"] = named_both
    return subsets


def shared_rows(s19a_path, s01_path, s19a_rows, named):
    """How many rows of S19A are the same coda of the same whale among the named rows of S01"""
    with s19a_path.open(encoding="utf-8-sig", newline="") as f:
        number = [r["codaNUM2018"].split(".")[0] for r in csv.DictReader(f)]
    with s01_path.open(encoding="utf-8-sig", newline="") as f:
        place = {r["codaNUM2018"]: i for i, r in enumerate(csv.DictReader(f), 1)}
    named = {r.row_idx: r for r in named}
    same = 0
    for r in s19a_rows:
        q = named.get(place.get(number[r.row_idx - 1]))
        same += bool(
            q
            and q.idn == r.idn
            and len(q.gaps) == len(r.gaps)
            and all(abs(a - b) <= score.DUP_TOL_S for a, b in zip(q.gaps, r.gaps))
        )
    return same


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("s19a_csv", type=Path)
    ap.add_argument("s01_csv", type=Path)
    ap.add_argument("--out", type=Path, default=HERE / "copies.json")
    args = ap.parse_args()
    for key, path in (("S19A", args.s19a_csv), ("S01", args.s01_csv)):
        if score.sha256_file(path) != score.EXPECTED_SHAS[key]:
            raise SystemExit(f"{path.name} is not the pinned version of {key}")

    s19a = score.load_s19a(args.s19a_csv)[0]
    s01 = score.load_s01(args.s01_csv)[0]
    old = json.loads((HERE / "results.json").read_text(encoding="utf-8"))["subsets"]

    readings, by_date = {}, {}
    for reading in ("published", "once", "whole_list"):
        full = {}
        for name, rows in choose(reading, s19a, s01).items():
            cell = (lambda r: r.coda_type) if name.endswith("_BY_TYPE") else (lambda r: f"{r.idn}|{r.coda_type}")
            if name == "S19A_FOCAL_BY_IDN_TYPE" and reading != "published":
                days = score.evaluate_lodo([(r.date, cell(r), r.x_open, r.y_close) for r in rows])["per_date"]
                days = {q["date"]: (q["n_scored"], round(q["delta_mae"], 6)) for q in days}
                by_date[reading] = {
                    d: dict(zip(("rows", "scored", "gain"), (sum(r.date == d for r in rows), *days.get(d, (0, None)))))
                    for d in DATES
                }
            full[name] = score.analyze_subset(name, "", "", "", rows, cell)
            if reading == "published" and name in old:  # the frozen scorer still gives the published numbers
                for key in ("n_rows", "lodo_delta_mae", "pooled_beta"):
                    assert abs(full[name][key] - old[name][key]) < 1e-9, (name, key)
        readings[reading] = {
            "verdict": score.evaluate_verdict(full)["verdict"],
            "subsets": {
                name: {
                    "rows": s["n_rows"],
                    "rows_scored": s["n_rows_scored"],
                    "dates": s["n_dates"],
                    "dates_scored": s["n_dates_scored"],
                    "dates_won": s["dates_won"],
                    "mae_0": round(s["lodo_mae_0"], 6),
                    "mae_1": round(s["lodo_mae_1"], 6),
                    "delta_mae": round(s["lodo_delta_mae"], 6),
                    "delta_mae_ci95": [round(v, 6) for v in s["delta_mae_ci95"]],
                    "beta": round(s["pooled_beta"], 6),
                    "beta_ci95": [round(v, 6) for v in s["beta_cluster_refit_ci95"]],
                    "null_mean": round(s["shuffle_null"]["null_mean"], 6),
                    "p_null": s["shuffle_null"]["p_null"],
                    "cells": s["cell_heterogeneity"]["n_qualifying_cells"],
                    "cells_positive": s["cell_heterogeneity"]["n_pos_beta"],
                }
                for name, s in full.items()
            },
        }

    subsets = choose("published", s19a, s01)
    named = subsets["S01_NAMED_BY_IDN_TYPE"]
    counts = {}
    for name, table, rows in (
        ("S19A, rows before copies are removed", "S19A", s19a),
        ("S01_NAMED_BY_IDN_TYPE", "DominicaCodas", named),
        ("S01_EC1_BY_TYPE", "DominicaCodas", subsets["S01_EC1_BY_TYPE"]),
        ("S01_EC2_BY_TYPE", "DominicaCodas", subsets["S01_EC2_BY_TYPE"]),
    ):
        whale = {line(r): r.idn for r in rows}
        pairs = pairs_here(rows, table)
        counts[name] = {
            "rows": len(rows),
            "to_leave_out_by_the_list": len(coda_pairs.second(table) & set(whale)),
            "pairs_with_both_rows_here": len(pairs),
            "of_these_naming_two_whales": sum(0 < whale[p["line"]] != whale[p["other_line"]] > 0 for p in pairs),
        }
    s19a_rows = subsets["S19A_FOCAL_BY_IDN_TYPE"]
    result = {
        "copies": counts,
        "one_body": {
            "s19a_rows": len(s19a_rows),
            "same_coda_and_whale_in_s01_named": shared_rows(args.s19a_csv, args.s01_csv, s19a_rows, named),
            "s01_named_rows_2005_2012": sum(r.date[:4] <= LAST_EARLY_YEAR for r in named),
            "whales_s01_2005_2012": len({r.idn for r in named if r.date[:4] <= LAST_EARLY_YEAR}),
            "whales_in_both": len({r.idn for r in s19a_rows} & {r.idn for r in named if r.date[:4] <= LAST_EARLY_YEAR}),
        },
        "s19a_dates": by_date,
        "readings": readings,
    }
    args.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("copies", "one_body")}, indent=1))
    for reading, r in readings.items():
        print(f"{reading}: {r['verdict']}")
        for name, s in r["subsets"].items():
            print(
                f"  {name:26s} rows {s['rows']:5d}  dates won {s['dates_won']}/{s['dates_scored']}"
                f"  gain {s['delta_mae']:+.6f} {s['delta_mae_ci95']}  beta {s['beta']:+.6f} {s['beta_ci95']}  p {s['p_null']:.4f}"
            )


if __name__ == "__main__":
    main()
