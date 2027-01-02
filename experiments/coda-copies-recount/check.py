#!/usr/bin/env python3
"""Second program for the recount. It does not import recount.py.

  python3 -I experiments/coda-copies-recount/check.py --inputs-dir "$D" --work WORK

It reads tools/coda-pairs.csv and the two tables itself, decides by its own code which rows each
study keeps (the rules as its plan states them), and makes both sets of rows to leave out. Then
the second program of each study recomputes its results in WORK from the remaining rows. At the
end every value of numbers.json is matched to the result files in WORK.

Some values are only matched and not recomputed, mainly:
  T-3182  whether a set is SUPPORTED or FAILED_NULL by its plan, the number of rows read,
          the percentages (from checked errors) and two mean errors of the small-sample control
  T-3551  everything under "controls": two controls, 4-click codas, codas that also stand in S01
  T-3594  the medians in "overall", and for single groups the mean, the spread, where
          the modes lie and how wide they are, skewness, kurtosis and the count of resamples
"""

import argparse
import concurrent.futures
import csv
import importlib.util
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
S01, S19A = "S01/DominicaCodas.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"
NAMES = {S01: "DominicaCodas", S19A: "S19A"}
FOLDER = {"3182": "coda-profile-transfer-cross-ocean", "3551": "gap-entropy-scaling", "3594": "within-type-tempo-bimodality"}


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return math.nan


def kept(study, table, row):
    n = int(number(row["nClicks"]))
    gaps = [number(row.get(f"ICI{k}")) for k in range(1, n)]
    if table == S19A:
        rest = [row.get(f"ICI{k}") for k in range(n, 41)]
        return number(row["Focal"]) == 1 and 4 <= n <= 12 and all(g >= 0.015 for g in gaps) and not any(number(x) for x in rest if x)
    kind = row["CodaType"].strip().upper()
    if row["Clan"].strip() not in ("EC1", "EC2") or kind in ("", "NA", "#N/A", "NAN", "?", "UNK") or "NOISE" in kind:
        return False
    if study == "3182":
        return 3 <= n <= 10 and all(g > 0 for g in gaps)
    if study == "3551":
        rest = [row.get(f"ICI{k}") for k in range(n, 10)]
        return 4 <= n <= 10 and all(g >= 0.015 for g in gaps) and not any(number(x) for x in rest if x)
    return n >= 3 and all(g >= 0.015 for g in gaps) and abs(sum(gaps) - number(row["Duration"])) <= 0.010


def leave_out(study, mode, table, inputs):
    with (inputs / table).open(encoding="utf-8-sig", newline="") as f:
        rows = [None, None, *csv.DictReader(f)]  # rows[2] is line 2
    with (ROOT / "tools/coda-pairs.csv").open(encoding="utf-8", newline="") as f:
        pairs = [r for r in csv.DictReader(f) if r["table"] == NAMES[table]]
    out = set()
    for r in pairs:
        a, b = int(r["line"]), int(r["other_line"])
        if mode == "list" or kept(study, table, rows[a]) and kept(study, table, rows[b]):
            out.add(int(r["click_twice"]) if r["click_twice"] else max(a, b))
    return out


class Reader:
    """In place of csv in the second programs"""

    def __init__(self, skip):
        self.skip = skip

    def DictReader(self, f):
        skip = next((v for t, v in self.skip.items() if getattr(f, "name", "").endswith(t)), set())
        return [r for line, r in enumerate(csv.DictReader(f), 2) if line not in skip]


def check(study, mode, inputs, work):
    tables = [S01, S19A] if study == "3551" else [S01]
    skip = {} if mode == "all" else {t: leave_out(study, mode, t, inputs) for t in tables}
    extra = json.loads((work / f"{study}-{mode}.extra.json").read_text())
    claimed = extra["left_out"]
    assert {NAMES[t]: sorted(v) for t, v in skip.items()} == claimed, f"{study} {mode}: other rows left out"
    spec = importlib.util.spec_from_file_location(f"second_{study}", ROOT / "experiments" / FOLDER[study] / "check.py")
    second = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(second)
    second.csv = Reader(skip)
    files = {"--s02": "S02/pacific_coda_data.csv", "--s782m": "S782M/data_MedSpermWhales_AnalysedCodas.csv", "--s01": S01}
    if study == "3182":
        del files["--s02"]
    where = ["--inputs-dir", str(inputs)] if study == "3551" else [x for k, v in files.items() for x in (k, str(inputs / v))]
    sys.argv = ["check.py", *where, "--results", str(work / f"{study}-{mode}.json")]
    seeds = {}
    if study == "3594":
        test = second.silverman_p

        def noted(xs, key, *more):
            result = test(xs, key, *more)
            name, _, seed = key.rpartition(":seed")
            if seed.isdigit():
                seeds[name.removeprefix("PRIMARY:SD:")] = seeds.get(name.removeprefix("PRIMARY:SD:"), 0) + (result[1] < 0.05)
            return result

        second.silverman_p = noted
    log = work / f"{study}-{mode}.check.log"
    with log.open("w", encoding="utf-8") as sys.stdout:
        second.main()
    sys.stdout = sys.__stdout__
    said = [s for s in log.read_text(encoding="utf-8").splitlines() if "PASS" in s]
    assert len(said) == 1 and "PARTIAL" not in said[0], f"{study} {mode}: no PASS"
    assert seeds == extra.get("seeds_by_group", {}), f"{study} {mode}: other groups pass with the 20 seeds"
    return study, mode, {t: len(v) for t, v in claimed.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inputs-dir", type=pathlib.Path, required=True)
    ap.add_argument("--work", type=pathlib.Path, required=True)
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args()
    inputs, work = args.inputs_dir.resolve(), args.work.resolve()
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs, max_tasks_per_child=1) as pool:
        jobs = [pool.submit(check, s, m, inputs, work) for s in FOLDER for m in ("all", "once", "list")]
        for study, mode, rows in sorted(j.result() for j in jobs):
            print(f"{study} {mode}: the second program of the study agrees. Rows left out: {rows or 'none'}")
    values = 0
    for study, modes in json.loads((HERE / "numbers.json").read_text(encoding="utf-8")).items():
        for mode, table in modes.items():
            full = json.loads((work / f"{study}-{mode}.json").read_text()) | json.loads((work / f"{study}-{mode}.extra.json").read_text())
            for path, value in table.items():
                at = full
                for step in path.split("/"):
                    at = at[int(step)] if isinstance(at, list) else at[step]
                assert at == value, f"numbers.json {study} {mode} {path}: {value}, not {at}"
                values += 1
    print(f"CHECK PASS: 9 of 9 runs, {values} values of numbers.json")


if __name__ == "__main__":
    main()
