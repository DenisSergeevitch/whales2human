"""POST HOC diagnostics for experiments/hear-med (written after the planned result was seen).

D1 in-sample ceiling: templates fitted on the same rows they score (all rows; test years only).
   If in-sample accuracy is also far below 0.90, most of the shortfall is not a change between
   years. (Corrected 2026-12-26: this line also blamed the feature space. hear_med_rules.py shows
   that other rules on the same features recover 92-93%.)
D2 absolute-interval templates (ICI_i in seconds, no division by duration), time split.
D3 mean codamax of test codas (the source model's average probability of the assigned type; not a
   ceiling on agreement with the label).
Usage: python3 -I experiments/hear_med_posthoc.py --codas PATH/mediterranean_codas.csv
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hear_med  # noqa: E402

_orig = hear_med.feats


def feats_abs(r, mode, use_col=False):
    if mode == "full":
        return list(r["icis"])
    return _orig(r, mode, use_col)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codas", required=True)
    a = ap.parse_args()
    rows, _, _ = hear_med.load(a.codas)
    train = [r for r in rows if r["year"] <= 2009]
    test = [r for r in rows if r["year"] >= 2013]
    hear_med.NBOOT = 999
    hear_med.run(rows, rows, "D1a in-sample, all rows", detail=False)
    print()
    hear_med.run(test, test, "D1b in-sample, test years only", detail=False)
    print()
    hear_med.run(train, train, "D1c in-sample, training years only", detail=False)
    print()
    print("D3 mean codamax: test %.4f, train %.4f" % (
        sum(r["cmax"] for r in test) / len(test), sum(r["cmax"] for r in train) / len(train)))
    print()
    hear_med.feats = feats_abs
    hear_med.run(train, test, "D2 absolute ICIs as the 'full' features, time split", detail=False)


if __name__ == "__main__":
    main()
