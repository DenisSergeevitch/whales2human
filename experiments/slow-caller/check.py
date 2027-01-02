#!/usr/bin/env python3
"""Recount the published plant tables. No sound."""
import csv, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent


def mean(key, seq):
    v = [float(r[key]) for r in seq if r[key] not in ("nan", "")]
    return sum(v) / len(v) if v else float("nan")


def summarize(path):
    R = list(csv.DictReader(open(path)))
    print(path.name, "rows", len(R))
    for sea in ("gulf", "pacific"):
        S = [r for r in R if r["sea"] == sea]
        skip = sum(int(r["skip"]) for r in S)
        used = [r for r in S if r["skip"] == "0"]
        found = [r for r in used if r["b_found"] == "1"]
        changed = sum(r["b_tail"] != r["n_tail"] or r["b_n"] != r["n_n"] or r["b_precision"] != r["n_precision"] for r in used)
        print(f"  {sea}: plants {len(S)} skipped {skip} found {len(found)} tail {mean('b_tail', used):.3f}/{mean('n_tail', used):.3f} precision {mean('b_precision', found):.3f}/{mean('n_precision', found):.3f} changed {changed}")
    return R


def main():
    d = summarize(HERE / "develop.csv")
    i = summarize(HERE / "independent.csv")
    live = (HERE / "live.txt").read_text()
    ok = (
        len(d) == 80 and len(i) == 80
        and sum(int(r["skip"]) for r in d if r["sea"] == "gulf") == 12
        and sum(int(r["skip"]) for r in d if r["sea"] == "pacific") == 40
        and sum(int(r["skip"]) for r in i if r["sea"] == "gulf") == 35
        and sum(int(r["skip"]) for r in i if r["sea"] == "pacific") == 6
        and all(r["b_tail"] == r["n_tail"] and r["b_n"] == r["n_n"] for r in d + i if r["skip"] == "0")
        and "recovered by new walk 1" in live
        and "recovered by new walk 0" in live
    )
    print("CHECK", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
