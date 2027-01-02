#!/usr/bin/env python3
"""Run three published scorers again with each coda counted once. Rules: plan.md.

  python3 -I experiments/coda-copies-recount/recount.py run --inputs-dir "$D" --work WORK
  python3 -I experiments/coda-copies-recount/recount.py table --work WORK

`run` starts the unchanged score.py of each study three times: with all rows, with each coda
once (`once`), and without every row that the list names (`list`). The full results go to WORK,
outside the repository. `table` writes numbers.json and numbers.md here. Standard library only.
"""

import argparse
import concurrent.futures
import csv
import importlib.util
import json
import pathlib
import sys
import types

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools"))
import coda_pairs  # noqa: E402

TABLES = {"DominicaCodas.csv": "DominicaCodas", "dswp-2014-2016-retagged-maor-2025.csv": "S19A"}
S01, S19A = TABLES
FOLDER = {"3182": "coda-profile-transfer-cross-ocean", "3551": "gap-entropy-scaling", "3594": "within-type-tempo-bimodality"}
USES = {"3182": [S01], "3551": [S01, S19A], "3594": [S01]}
MODES = "all", "once", "list"


def load(study, name="score"):
    folder = ROOT / "experiments" / FOLDER[study]
    if name == "controls":
        sys.path.insert(0, str(folder))
    spec = importlib.util.spec_from_file_location(f"{name}_{study}", folder / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def reader(leave_out=None, only=None):
    """Takes the place of the csv module in a scorer. The header is line 1.
    leave_out: {file name: lines to skip}. only: (file name, row), every other table is empty"""

    def rows(f, *args, **kwargs):
        name = pathlib.Path(getattr(f, "name", "")).name
        if only:
            return iter([only[1]] if name == only[0] else [])
        skip = (leave_out or {}).get(name, ())
        return (r for line, r in enumerate(csv.DictReader(f, *args, **kwargs), 2) if line not in skip)

    return types.SimpleNamespace(DictReader=rows)


def paths(inputs):
    return {
        "s02": inputs / "S02/pacific_coda_data.csv",
        "s782m": inputs / "S782M/data_MedSpermWhales_AnalysedCodas.csv",
        "s01": inputs / "S01" / S01,
    }


def keeps(study, score, table, row, inputs):
    """Does the loader of the study keep this row, when it is the only one?"""
    score.csv = reader(only=(table, row))
    if study == "3551":
        return any(score.load_all_cohorts(inputs)[2].values())
    return bool(score.load_s01(paths(inputs)["s01"])[0])


def rows_to_leave_out(study, mode, inputs):
    if mode == "all":
        return {}
    if mode == "list":
        return {t: coda_pairs.second(TABLES[t]) for t in USES[study]}
    score, out = load(study), {}
    for t in USES[study]:
        pairs = coda_pairs.listed(TABLES[t])
        lines = {n for r in pairs for n in (r["line"], r["other_line"])}
        with (inputs / ("S01" if t == S01 else "S19A") / t).open(encoding="utf-8-sig", newline="") as f:
            kept = {n: keeps(study, score, t, row, inputs) for n, row in enumerate(csv.DictReader(f), 2) if n in lines}
        out[t] = {coda_pairs.behind(r) for r in pairs if kept[r["line"]] and kept[r["other_line"]]}
    return out


def extra_controls(leave_out, inputs):
    """T-3551: the rows of controls.py for the groups that use one of the two tables"""
    c = load("3551", "controls")
    c.check.csv = reader(leave_out)
    data = c.check.load_cohorts({"S01": inputs / "S01" / S01, "S19A": inputs / "S19A" / S19A})
    out = {}
    for k, name in enumerate(c.check.COHORTS):
        rows = sorted(data[name], key=lambda r: (r[0], r[1], r[3]))
        if rows:
            long = [r for r in rows if r[1] >= 5]
            out[name] = c.rounded(
                {
                    "full_n5": c.with_ci(c.variant(long, 0, c.BASE + 60000, k)[1], c.BASE + 90000 + k),
                    "no_last_n4": c.with_ci(c.variant(rows, 1, c.BASE + 70000, k)[1], c.BASE + 92000 + k),
                    "four_click": sum(r[1] == 4 for r in rows),
                }
            )

    def key(r):
        return r[0], r[1], tuple(round(g, 3) for g in r[2])

    s01 = {key(r) for g in ("S01_EC1", "S01_EC2") for r in data[g]}
    out["S19A_also_in_S01"] = sum(key(r) in s01 for r in data["S19A_FOCAL"])
    return out


def run(study, mode, inputs, work):
    leave_out = rows_to_leave_out(study, mode, inputs)
    score = load(study)
    score.csv = reader(leave_out)
    p, target = paths(inputs), work / f"{study}-{mode}.json"
    argv = ["--inputs-dir", inputs] if study == "3551" else [x for k in p if (study, k) != ("3182", "s02") for x in (f"--{k}", p[k])]
    sys.argv = ["score.py", *map(str, argv), "--out", str(target)]
    more = {"left_out": {TABLES[t]: sorted(v) for t, v in leave_out.items()}}
    if study == "3594":
        more["seeds_by_group"], test = {}, score.silverman_test

        def noted(xs, key, *args, **kwargs):
            """Added after the review of #4056: with how many of the 20 other seeds does each single date pass"""
            result = test(xs, key, *args, **kwargs)
            if ":seed" in key:
                group = key.removeprefix("PRIMARY:SD:").rsplit(":seed", 1)[0]
                more["seeds_by_group"][group] = more["seeds_by_group"].get(group, 0) + (result["p_unimodal"] < 0.05)
            return result

        score.silverman_test = noted
    with (work / f"{study}-{mode}.log").open("w", encoding="utf-8") as sys.stdout:
        score.main()
    sys.stdout = sys.__stdout__
    if study == "3551":
        more["controls"] = extra_controls(leave_out, inputs)
    (work / f"{study}-{mode}.extra.json").write_text(json.dumps(more), encoding="utf-8")
    return f"{study} {mode} done"


def same(a, b, where=""):
    """Stop unless two results agree within 1e-9"""
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        for k in a:
            same(a[k], b[k], f"{where}/{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            same(x, y, f"{where}/{i}")
    elif a != b and not (isinstance(a, float) and isinstance(b, float) and abs(a - b) <= 1e-9):
        sys.exit(f"STOP, not the published value at {where}: {a} against {b}")


SETS = "S01_ALL", "S01_CROSS_CLAN"
GROUPS = "S01_EC1", "S01_EC2", "S19A_FOCAL"
PLANTED = "added_after_scoring/planted_two_modes"
SAVED = {  # what numbers.json takes from the full results
    "3182": [
        "overall_verdict",
        "subsets/S01_ALL/load_counts/rows",
        *(f"subsets/{s}/{x}" for s in SETS for x in ("eligible_cells", "eligible_dates", "loss_mae_equal_date", "paired_gain", "date_bootstrap_ci95")),
        *(f"subsets/{s}/{x}" for s in SETS for x in ("permutation_null/p_null", "permutation_null/exceed_count_vs_count", "permutation_null/draws", "verdict")),
        "posthoc/circularity_random_centroids/datasets/S01_ALL",
        "posthoc/day_shuffle_exploratory/datasets/S01_ALL",
        "posthoc/ec1_donor_size_subsampling",
    ],
    "3551": [
        "verdict",
        *(f"cohorts/{g}/{x}" for g in GROUPS for x in ("n_unique_codas", "primary_Delta_E", "primary_raw_E", "guard_Delta_E_no_last", "guard_raw_E_no_last")),
        "cross_cohort_12/primary_Delta_E",
        "cross_cohort_12/guard_Delta_E_no_last",
        "controls",
    ],
    "3594": [
        "verdict",
        "hygiene_stats/S01",
        "overall",
        "per_ocean/S01",
        "added_after_scoring/by_whale_ec1_113",
        "added_after_scoring/seed_counts_single_date",
        "added_after_scoring/p_4000_resamples",
        PLANTED,
        "seeds_by_group",
        "added_after_scoring/planted_ec1_113",
    ],
}


def at(full, path):
    for step in path.split("/"):
        full = full[int(step)] if isinstance(full, list) else full[step]
    return full


def ci(pair, digits=6):
    return "[" + ", ".join(f"{x:+.{digits}f}" for x in pair) + "]"


def slope(b):
    b = b if "slope" in b else {"slope": b["equal_date_slope"], "ci": [b["boot_ci_low"], b["boot_ci_high"]], "p": b["p_sign_flip"], "dates": b["n_qualifying_dates"]}
    return f"{b['slope']:+.5f} {ci(b['ci'], 5)}, p {b['p']:.4f}, {b['dates']} dates"


def count(b, what, of):
    return f"{b[what]} of {b[of]} ({100 * b[what] / b[of]:.2f}%)"


def cells(full, kind):
    """T-3594, Dominica: {(clan, type, date if single): (where it stands in the results, the cell)}"""
    return {
        tuple(c[k] for k in ("cohort", "coda_type", "iso_date") if k in c): (f"{kind}/{i}", c)
        for i, c in enumerate(full[kind])
        if c["catalogue"] == "S01"
    }


def changed(full, kind):
    """Groups in which any of the three runs differs from the others"""
    runs = [cells(full[m], kind) for m in MODES]
    return [k for k in runs[0] if any(k not in r or r[k][1] != runs[0][k][1] for r in runs)]


def fit(m):
    return f"{m['n']} calls, {m['delta_bic']:+.1f}, {m['ashman_d']:.2f}, {m['pi_min']:.3f}, {m['p_unimodal']:.4f}, {'passes' if m['is_bimodal'] else 'fails'}"


def table(work):
    full = {s: {m: json.loads((work / f"{s}-{m}.json").read_text(encoding="utf-8")) for m in MODES} for s in FOLDER}
    saved, left = {}, {}
    for s in FOLDER:
        published = json.loads((ROOT / "experiments" / FOLDER[s] / "results.json").read_text(encoding="utf-8"))
        same(full[s]["all"], published, s)
        for m in MODES:
            more = json.loads((work / f"{s}-{m}.extra.json").read_text(encoding="utf-8"))
            left[s, m] = {t: len(v) for t, v in more.pop("left_out").items()}
            full[s][m] |= more
        saved[s] = {m: {p: at(full[s][m], p) for p in SAVED[s]} for m in MODES}
        for kind in ("primary_cells", "single_date_cells") if s == "3594" else ():
            for k in changed(full[s], kind):
                for m in MODES:
                    if k in cells(full[s][m], kind):
                        path, cell = cells(full[s][m], kind)[k]
                        saved[s][m][path] = cell
    blocks = [
        ",\n".join(f"  {json.dumps(m)}: {{\n" + ",\n".join(f"   {json.dumps(p)}: {json.dumps(v)}" for p, v in saved[s][m].items()) + "\n  }" for m in MODES)
        for s in FOLDER
    ]
    text = "{\n" + ",\n".join(f" {json.dumps(s)}: {{\n{b}\n }}" for s, b in zip(FOLDER, blocks)) + "\n}\n"
    (HERE / "numbers.json").write_text(text, encoding="utf-8")

    out = [
        "# Three studies with each coda counted once: all numbers",
        "",
        "Written by [recount.py](recount.py) from the results. [Plan](plan.md) · [Values to full precision](numbers.json).",
        "",
        "- **As published:** every row, as on the pages. The programs gave the published results again within 1e-9.",
        "- **Each coda once:** the main count of the plan.",
        "- **Without all listed rows:** the second count. It also loses codas whose other row the study had dropped.",
    ]

    def section(title, study, rows):
        out.extend(["", f"## {title}", "", "| | As published | Each coda once | Without all listed rows |", "| --- | --- | --- | --- |"])
        gone = [", ".join(f"{n} of {t}" for t, n in left[study, m].items()) or "none" for m in MODES]
        out.append("| Rows left out | " + " | ".join(gone) + " |")
        for label, f in rows:
            out.append(f"| {label} | " + " | ".join(str(f(full[study][m])) for m in MODES) + " |")

    rows = []
    for name in SETS:
        path = f"subsets/{name}"
        rows += [
            (f"`{name}`: rule of the plan", lambda r, p=path: f"`{at(r, p)['verdict']}`"),
            (f"`{name}`: cells / dates", lambda r, p=path: f"{at(r, p)['eligible_cells']} / {at(r, p)['eligible_dates']}"),
            (f"`{name}`: error by form, by click count, zero", lambda r, p=path: "{exact_form:.6f}, {count_only:.6f}, {zero:.6f}".format(**at(r, p)["loss_mae_equal_date"])),
            (f"`{name}`: less error than click count / zero", lambda r, p=path: "{pct_reduction_vs_count:+.1f}% / {pct_reduction_vs_zero:+.1f}%".format(**at(r, p)["paired_gain"])),
            (f"`{name}`: 95% interval against click count", lambda r, p=path: ci(at(r, p)["date_bootstrap_ci95"]["count_only_minus_exact"])),
            (f"`{name}`: 95% interval against zero", lambda r, p=path: ci(at(r, p)["date_bootstrap_ci95"]["zero_minus_exact"])),
            (f"`{name}`: p of the shuffled labels", lambda r, p=path: "{p_null:.4f} ({exceed_count_vs_count} of {draws})".format(**at(r, p)["permutation_null"])),
        ]
    day, circ, ec1 = SAVED["3182"][-2], SAVED["3182"][-3], SAVED["3182"][-1]
    rows += [
        ("Day-to-day variation: true days", lambda r: f"{at(r, day)['true_days_mae_exact']:.6f}"),
        ("Day-to-day variation: shuffled days", lambda r: "{shuffled_days_mae_exact_mean:.6f} ({shuffled_days_mae_exact_min:.6f} to {shuffled_days_mae_exact_max:.6f})".format(**at(r, day))),
        ("Day-to-day variation: difference", lambda r: f"{at(r, day)['diff_true_minus_shuffled_mean']:+.6f}"),
        ("Day-to-day variation: shuffles that reach the true value, p", lambda r: "{n_shuffled_ge_true} of {draws}, {p_day_variation:.4f}".format(**at(r, day))),
    ]
    for mode, label in (("real_codas", "Random labels on real codas"), ("typeless_shuffled_icis", "Random labels on shuffled gaps")):
        rows.append((f"{label}: less error than click count, trials that pass", lambda r, m=mode: "{pct_reduction_vs_count_mean:+.1f}% ({pct_reduction_vs_count_min:+.1f}% to {pct_reduction_vs_count_max:+.1f}%), {n_pass_5pct_and_p005} of {trials}".format(**at(r, circ)[m])))
    rows += [
        ("`EC1` cells with 2 to 6 donor codas on 2 or 3 days", lambda r: "{ec1_cells_with_small_ec2_donors_2to6_codas_2to3_days} of {ec1_target_cells}".format(**at(r, ec1))),
        ("Small samples inside `EC1`: draws that pass", lambda r: f"{at(r, ec1)['subsampled_ec1_matched_to_ec2']['n_pass_5pct_both']} of {at(r, ec1)['draws']}"),
    ]
    section("#3182: profile of a coda, forecast from other days", "3182", rows)

    rows = [("Verdict", lambda r: f"`{r['verdict']}`")]
    for g in GROUPS:
        rows += [
            (f"`{g}`: codas", lambda r, g=g: r["cohorts"][g]["n_unique_codas"]),
            *((f"`{g}`: {label}", lambda r, g=g, k=k: f"{slope(r['cohorts'][g][k])}, `{r['cohorts'][g][k]['classification']}`") for k, label in (("primary_Delta_E", "whole coda"), ("guard_Delta_E_no_last", "last gap dropped, 5 clicks or more"))),
            *((f"`{g}`: equal gaps, {label}", lambda r, g=g, a=a, b=b: f"{r['cohorts'][g][a]['equal_date_slope'] - r['cohorts'][g][b]['equal_date_slope']:+.5f}") for a, b, label in (("primary_Delta_E", "primary_raw_E", "whole coda"), ("guard_Delta_E_no_last", "guard_raw_E_no_last", "last gap dropped"))),
            *((f"`{g}`: evenness itself, no baseline, {label}", lambda r, g=g, k=k: f"{r['cohorts'][g][k]['equal_date_slope']:+.5f}") for k, label in (("primary_raw_E", "whole coda"), ("guard_raw_E_no_last", "last gap dropped"))),
            *((f"`{g}`: {label}", lambda r, g=g, k=k: slope(r["controls"][g][k])) for k, label in (("full_n5", "whole coda, 5 clicks or more"), ("no_last_n4", "last gap dropped, 4-click codas kept"))),
            (f"`{g}`: 4-click codas", lambda r, g=g: r["controls"][g]["four_click"]),
        ]
    for key, label in (("primary_Delta_E", "whole coda"), ("guard_Delta_E_no_last", "last gap dropped")):
        rows.append((f"12 groups, {label}: slopes below zero, `NEGATIVE`, `POSITIVE`, mean", lambda r, k=key: "{n_negative_slope}, {n_sig_negative}, {n_sig_positive}, {equal_cohort_mean:+.5f}".format(**r["cross_cohort_12"][k])))
    rows.append(("`S19A_FOCAL` codas that also stand in S01", lambda r: r["controls"]["S19A_also_in_S01"]))
    section("T-3551: evenness and number of clicks", "3551", rows)

    rows = [("Verdict", lambda r: f"`{r['verdict']}`"), ("Dominica rows kept", lambda r: r["hygiene_stats"]["S01"]["kept_rows"])]
    parts = (("day averages removed", "n_bimodal_demeaned", "n_primary_cells"), ("dates pooled", "n_bimodal_pooled_raw", "n_primary_cells"), ("single dates", "n_bimodal_single_date", "n_single_date_cells"))
    for where, label in (("per_ocean/S01", "Dominica"), ("overall", "All three seas")):
        rows += [(f"{label}: {name}", lambda r, w=where, a=a, b=b: count(at(r, w), a, b)) for name, a, b in parts]
    seeds = "added_after_scoring/seed_counts_single_date"
    n = "n_single_date_cells"
    rows += [
        ("Single dates, 20 other seeds", lambda r: f"{min(at(r, seeds))} to {max(at(r, seeds))}"),
        ("Seeds of the 20 that give 10% or more", lambda r: sum(k / r["overall"][n] >= 0.10 for k in at(r, seeds))),
        ("Single dates that pass with some of the 20 seeds only (added after review)", lambda r: ", ".join(f"`{k.replace(':', ' ')}` {v}" for k, v in r["seeds_by_group"].items() if 0 < v < 20)),
        ("Single dates, 4,000 resamples", lambda r: f"{sum(c['p_unimodal'] < 0.05 for c in at(r, 'added_after_scoring/p_4000_resamples'))} of {r['overall'][n]}"),
        ("`EC1 1+1+3`: single dates that pass", lambda r: "{} of {}".format(*(sum(x) for x in zip(*((c["metrics"]["is_bimodal"], 1) for k, (_, c) in cells(r, "single_date_cells").items() if k[:2] == ("EC1", "1+1+3")))))),
        ("Dominica groups that pass with dates pooled", lambda r: ", ".join(f"`{' '.join(k)}`" for k, (_, c) in cells(r, "primary_cells").items() if c["pooled_raw"]["is_bimodal"])),
        ("Day averages removed, groups that reach `Delta_BIC`, `D`, the 10% share, `p`", lambda r: ", ".join(str(sum(f(c["within_date_demeaned"]) for c in r["primary_cells"])) for f in (lambda m: m["delta_bic"] >= 10, lambda m: m["ashman_d"] >= 2, lambda m: m["pi_min"] >= 0.1, lambda m: m["p_unimodal"] < 0.05))),
        ("Variance held by the day averages, median", lambda r: f"{100 * r['overall']['median_r2_date']:.2f}%"),
        ("One whale on one date, groups that pass", lambda r: "{} of {}".format(sum(w["metrics"]["is_bimodal"] for w in at(r, SAVED["3594"][4])), len(at(r, SAVED["3594"][4])))),
    ]
    for i, row in enumerate(at(full["3594"]["all"], PLANTED)):
        rows.append((f"Planted modes {row['d']:g} widths apart, share {row['mix']}: found with day averages removed, on single dates", lambda r, i=i: f"{at(r, PLANTED)[i]['demeaned']} of {r['overall']['n_primary_cells']}, {at(r, PLANTED)[i]['single_date']} of {r['overall'][n]}"))
    rows.append(("Planted modes 5 widths apart in `EC1 1+1+3`, share 0 to 1: draws found with day averages removed, with dates pooled", lambda r: "{} and {} of 4".format(*(sum(d[k] for d in at(r, SAVED["3594"][-1])["draws"] if d["mix"] == "0 to 1") for k in ("demeaned", "pooled_raw")))))
    section("T-3594: two tempos inside one coda type", "3594", rows)

    for title, kind, field in (
        ("Dominica groups that changed, dates pooled", "primary_cells", "pooled_raw"),
        ("Dominica groups that changed, day averages removed", "primary_cells", "within_date_demeaned"),
        ("Single dates in Dominica that changed", "single_date_cells", "metrics"),
    ):
        out += ["", f"### {title}", "", "Calls, `Delta_BIC`, `D`, share of the smaller mode, `p`, result.", ""]
        out += ["| Group | As published | Each coda once | Without all listed rows |", "| --- | --- | --- | --- |"]
        runs = [cells(full["3594"][m], kind) for m in MODES]
        for k in changed(full["3594"], kind):
            out.append(f"| `{k[0]} {k[1]}` {' '.join(k[2:])}".rstrip() + " | " + " | ".join(fit(r[k][1][field]) if k in r else "fewer than 30 calls" for r in runs) + " |")
    (HERE / "numbers.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("numbers.json and numbers.md written, the published results came out again")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=["run", "table"])
    ap.add_argument("--inputs-dir", type=pathlib.Path)
    ap.add_argument("--work", type=pathlib.Path, required=True)
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args()
    if args.do == "run":
        args.work.mkdir(parents=True, exist_ok=True)
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs, max_tasks_per_child=1) as pool:
            jobs = [pool.submit(run, s, m, args.inputs_dir.resolve(), args.work.resolve()) for s in FOLDER for m in MODES]
            for j in concurrent.futures.as_completed(jobs):
                print(j.result(), flush=True)
    else:
        table(args.work)


if __name__ == "__main__":
    main()
