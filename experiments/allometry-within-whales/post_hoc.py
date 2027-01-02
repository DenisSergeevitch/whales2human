#!/usr/bin/env python3
"""Added after the score (post hoc): the 7 whales without the 1+1+3 type, and power with the observed group spread.

python3 -I post_hoc.py --s01 DominicaCodas.csv --s02 pacific_coda_data.csv --out DIR
"""
import argparse, collections, csv, json, math, sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", required=True)
    ap.add_argument("--s02", required=True)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    score.check_sha(args.s01, "s01")
    score.check_sha(args.s02, "s02")
    score.check_sha(score.coda_pairs.LIST, "pairs")
    args.out.mkdir(parents=True, exist_ok=True)
    s01, _ = score.load_s01(args.s01)
    flat = lambda c: max(c["gaps"]) / min(c["gaps"]) <= 1.5 + 1e-9

    named = score.cells_of([c for c in s01 if c["whale"]], "whale")
    table = score.group_summary(named)
    whales = sorted(w for w, r in table.items() if r["enters"])
    usable = {k for k, cell in named.items() if k[0] in whales and score.moments(cell)[0] > 0}
    used = [c for c in s01 if (c["whale"], c["date"]) in usable]

    kinds = {"1+1+3": lambda c: c["label"] == "1+1+3",
             "other_5_clicks": lambda c: c["label"] != "1+1+3" and len(c["gaps"]) == 4,
             "6_or_more_clicks": lambda c: c["label"] != "1+1+3" and len(c["gaps"]) >= 5}
    medians = {}
    for name, test in kinds.items():
        d = [sum(c["gaps"]) for c in used if test(c)]
        medians[name] = {"codas": len(d), "median_s": median(d)}

    cells = score.cells_of([c for c in used if c["label"] != "1+1+3"], "whale")
    without = score.combine(cells, whales)
    without["groups"] = score.group_summary(cells)
    ec1 = collections.Counter(c["label"] for c in s01 if c["clan"] == "EC1" and flat(c))
    res = {"whales": whales, "codas_used": len(used), "duration_by_kind": medians, "without_113": without,
           "ec1_regular_codas": sum(ec1.values()), "ec1_regular_labels": dict(ec1.most_common(3))}
    (args.out / "post_hoc.json").write_text(json.dumps(score.rounded(res), indent=1) + "\n")

    regular = score.cells_of([c for c in s01 + score.load_s02(args.s02) if flat(c)], "clan")
    rows = []
    for q, data in (("A", named), ("B", regular)):
        summary = score.group_summary(data)
        groups = sorted(g for g, r in summary.items() if r["enters"])
        tau = math.sqrt(score.combine(data, groups)["tau2"])
        rows += score.power(q, data, groups, alphas=(1, 0.5, 0), tau_groups=(round(float(tau), 4),))
    with open(args.out / "power_post_hoc.csv", "w", newline="") as f:
        out = csv.DictWriter(f, rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    print(json.dumps(score.rounded(res)))
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
