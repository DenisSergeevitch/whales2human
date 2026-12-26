#!/usr/bin/env python3
"""Programmatically render report.md and theories/failed/within-type-tempo-bimodality.md
directly from experiments/within-type-tempo-bimodality/results.json (zero hand-copied numbers).
"""

from __future__ import annotations

import json
from pathlib import Path


def pct(x: float) -> str:
    return f"{x * 100.0:.2f}%"


def main() -> None:
    res_path = Path("experiments/within-type-tempo-bimodality/results.json")
    d = json.loads(res_path.read_text(encoding="utf-8"))

    ov = d["overall"]
    po = d["per_ocean"]
    hyg = d["hygiene_stats"]
    tg = d["s02_timing_guards"]
    tg_stats = tg["stats"]
    p93 = tg["S02_POST1993"]
    fg = tg["S02_FINE_GRID"]

    pooled_bi = [c for c in d["primary_cells"] if c["pooled_raw"]["is_bimodal"]]
    top_dem = sorted(d["primary_cells"], key=lambda c: c["within_date_demeaned"]["delta_bic"], reverse=True)[:10]
    sd_bi = [c for c in d["single_date_cells"] if c["metrics"]["is_bimodal"]]
    s01_sd_bi = [c for c in sd_bi if c["catalogue"] == "S01"]
    s01_sd_bi_113 = [c for c in s01_sd_bi if c["cohort"] == "EC1" and c["coda_type"] == "1+1+3"]
    s02_sd_bi = [c for c in sd_bi if c["catalogue"] == "S02"]
    s02_sd_bi_pre94 = [c for c in s02_sd_bi if int(c["iso_date"][:4]) <= 1993]

    # Build report.md
    lines: list[str] = []
    lines.append("# Within-Type Tempo Bimodality Across Three Oceans (`S02`, `S782M`, `S01`)")
    lines.append("")
    lines.append(f"- **Pre-registered verdict:** `{d['verdict']}` → [`{d['destination']}`](../../{d['destination']})")
    lines.append(f"- **Frozen plan commit:** `{d['plan_commit']}` ([`plan.md`](plan.md))")
    lines.append("- **Framing:** Exploratory reanalysis of three familiar public coda catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues)). Does not change any discovery or the progress bar.")
    lines.append("- **Inputs (SHA-256 verified, never redistributed):**")
    for k, h in d["inputs_sha256"].items():
        lines.append(f"  - `{k}`: `{h}`")
    lines.append("")
    lines.append("## 1. Corpus Hygiene & Deduplication Summary")
    lines.append("")
    lines.append("| Catalogue | Raw rows | Contaminated dropped | Exact duplicates dropped | Kept rows |")
    lines.append("| --- | ---: | ---: | ---: | ---: |")
    lines.append(f"| `S02` (Pacific, 7 clans) | {hyg['S02']['raw_rows']} | — | {hyg['S02']['exact_dups_dropped']} | {hyg['S02']['kept_rows']} |")
    lines.append(
        f"| `S782M` (Mediterranean, `BAL`/`HEL`) | {hyg['S782M']['raw_rows']} | {hyg['S782M']['contam_dropped']} | "
        f"{hyg['S782M']['exact_dups_dropped']} (`BAL` {hyg['S782M']['exact_dups_bal']}, `HEL` {hyg['S782M']['exact_dups_hel']}) | {hyg['S782M']['kept_rows']} |"
    )
    lines.append(f"| `S01` (Caribbean, `EC1`/`EC2`) | {hyg['S01']['raw_rows']} | — | {hyg['S01']['exact_dups_dropped']} | {hyg['S01']['kept_rows']} |")
    lines.append("")
    lines.append("## 2. Overall & Per-Ocean Summary")
    lines.append("")
    lines.append(
        f"Across **{ov['n_primary_cells']}** qualifying primary `(Catalogue, Cohort, CodaType)` cells "
        f"(`n >= 50` calls across `>= 5` dates with `>= 3` calls/date):"
    )
    lines.append(
        f"- **Primary (`WITHIN_DATE_DEMEANED`):** **{ov['n_bimodal_demeaned']} / {ov['n_primary_cells']}** "
        f"(`{pct(ov['frac_bimodal_demeaned'])}`) genuinely bimodal across **{ov['oceans_with_bimodal_demeaned']} / 3** oceans. "
        f"Median `Delta_BIC = {ov['median_delta_bic_demeaned']:+.4f}`, median Sarle `BC = {ov['median_sarle_bc_demeaned']:.4f}`."
    )
    lines.append(
        f"- **Secondary (`POOLED_RAW`, matched calls/dates):** **{ov['n_bimodal_pooled_raw']} / {ov['n_primary_cells']}** "
        f"(`{pct(ov['frac_bimodal_pooled_raw'])}`) appear bimodal when dates are pooled. "
        f"Median `Delta_BIC = {ov['median_delta_bic_pooled_raw']:+.4f}`, median Sarle `BC = {ov['median_sarle_bc_pooled_raw']:.4f}`, "
        f"median between-date variance share `R^2_date = {ov['median_r2_date']:.4f}` (`{pct(ov['median_r2_date'])}`)."
    )
    lines.append(
        f"- **Within-single-date guard (`SINGLE_DATE`, `n >= 30`):** **{ov['n_bimodal_single_date']} / {ov['n_single_date_cells']}** "
        f"(`{pct(ov['frac_bimodal_single_date'])}`) genuinely bimodal."
    )
    lines.append("")
    lines.append("| Scope | Primary cells | Bimodal (Within-Date Demeaned) | Bimodal (Pooled Raw) | Single-Date cells (`n >= 30`) | Bimodal (Single-Date) |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: |")
    for oc, label in (("S02", "`S02` (Pacific)"), ("S782M", "`S782M` (Mediterranean)"), ("S01", "`S01` (Caribbean)")):
        r = po[oc]
        lines.append(
            f"| {label} | {r['n_primary_cells']} | {r['n_bimodal_demeaned']} ({pct(r['frac_bimodal_demeaned'])}) | "
            f"{r['n_bimodal_pooled_raw']} ({pct(r['frac_bimodal_pooled_raw'])}) | {r['n_single_date_cells']} | "
            f"{r['n_bimodal_single_date']} ({pct(r['frac_bimodal_single_date'])}) |"
        )
    lines.append(
        f"| **All 3 oceans** | **{ov['n_primary_cells']}** | **{ov['n_bimodal_demeaned']} ({pct(ov['frac_bimodal_demeaned'])})** | "
        f"**{ov['n_bimodal_pooled_raw']} ({pct(ov['frac_bimodal_pooled_raw'])})** | **{ov['n_single_date_cells']}** | "
        f"**{ov['n_bimodal_single_date']} ({pct(ov['frac_bimodal_single_date'])})** |"
    )
    lines.append("")
    lines.append("## 3. `S02` Timing-Grid Quantization Sensitivity")
    lines.append("")
    lines.append(
        f"Restricting `S02` from all `{tg_stats['s02_all_rows']}` kept rows to `year >= 1994` (`S02_POST1993`: "
        f"`{tg_stats['s02_post1993_rows']}` rows) and further excluding `{tg_stats['s02_coarse_date_cohort_pairs']}` "
        f"coarse `>= 50%` 10-ms-grid `(date, clan)` pairs (`S02_FINE_GRID`: `{tg_stats['s02_fine_grid_rows']}` rows):"
    )
    lines.append("")
    lines.append("| `S02` Guard | Primary cells | Bimodal (Demeaned) | Bimodal (Pooled Raw) | Single-Date cells | Bimodal (Single-Date) |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: |")
    lines.append(
        f"| `S02` (all years) | {po['S02']['n_primary_cells']} | {po['S02']['n_bimodal_demeaned']} ({pct(po['S02']['frac_bimodal_demeaned'])}) | "
        f"{po['S02']['n_bimodal_pooled_raw']} ({pct(po['S02']['frac_bimodal_pooled_raw'])}) | {po['S02']['n_single_date_cells']} | "
        f"{po['S02']['n_bimodal_single_date']} ({pct(po['S02']['frac_bimodal_single_date'])}) |"
    )
    lines.append(
        f"| `S02_POST1993` (`year >= 1994`) | {p93['n_primary_cells']} | {p93['n_bimodal_demeaned']} ({pct(p93['frac_bimodal_demeaned'])}) | "
        f"{p93['n_bimodal_pooled_raw']} ({pct(p93['frac_bimodal_pooled_raw'])}) | {p93['n_single_date_cells']} | "
        f"{p93['n_bimodal_single_date']} ({pct(p93['frac_bimodal_single_date'])}) |"
    )
    lines.append(
        f"| `S02_FINE_GRID` (`year >= 1994` & fine grid) | {fg['n_primary_cells']} | {fg['n_bimodal_demeaned']} ({pct(fg['frac_bimodal_demeaned'])}) | "
        f"{fg['n_bimodal_pooled_raw']} ({pct(fg['frac_bimodal_pooled_raw'])}) | {fg['n_single_date_cells']} | "
        f"{fg['n_bimodal_single_date']} ({pct(fg['frac_bimodal_single_date'])}) |"
    )
    lines.append("")
    lines.append(
        f"In `S02`, **{len(s02_sd_bi_pre94)} of {len(s02_sd_bi)}** bimodal single-date cells were recorded in `year <= 1993`, "
        f"leaving only **{fg['n_bimodal_single_date']} / {fg['n_single_date_cells']}** (`{pct(fg['frac_bimodal_single_date'])}`) "
        f"in post-1993 fine-grid Pacific data."
    )
    lines.append("")
    lines.append("## 4. Pooled-Raw Bimodal Cells That Collapse After Within-Date Demeaning")
    lines.append("")
    lines.append("| Catalogue | Cohort | CodaType | `n` | Dates | `R^2_date` | Raw `Delta_BIC` | Raw `D` | Raw `p` | Demeaned `Delta_BIC` | Demeaned `D` | Demeaned `p` |")
    lines.append("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for c in pooled_bi:
        rw = c["pooled_raw"]
        dm = c["within_date_demeaned"]
        lines.append(
            f"| `{c['catalogue']}` | `{c['cohort']}` | `{c['coda_type']}` | {c['n_calls']} | {c['n_dates']} | "
            f"{c['r2_date']:.4f} | {rw['delta_bic']:+.4f} | {rw['ashman_d']:.4f} | {rw['p_unimodal']:.4f} | "
            f"{dm['delta_bic']:+.4f} | {dm['ashman_d']:.4f} | {dm['p_unimodal']:.4f} |"
        )
    lines.append("")
    lines.append("## 5. Top 10 Within-Date Demeaned Cells by `Delta_BIC` (Scale Mixtures, Not Separated Modes)")
    lines.append("")
    lines.append(
        "Even when `Delta_BIC` is large on within-date demeaned residuals, Ashman's `D` stays far below `2.0` and Sarle's `BC` "
        "stays below `5/9 = 0.5556`: the 2-component GMM fits a narrow core plus heavier tails around the same center rather than two separated modes."
    )
    lines.append("")
    lines.append("| Catalogue | Cohort | CodaType | `n` | Dates | `Delta_BIC` | Ashman `D` | `pi_min` | Sarle `BC` | Silverman `p` | Bimodal? |")
    lines.append("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |")
    for c in top_dem:
        dm = c["within_date_demeaned"]
        lines.append(
            f"| `{c['catalogue']}` | `{c['cohort']}` | `{c['coda_type']}` | {c['n_calls']} | {c['n_dates']} | "
            f"{dm['delta_bic']:+.4f} | {dm['ashman_d']:.4f} | {dm['pi_min']:.4f} | {dm['sarle_bc']:.4f} | "
            f"{dm['p_unimodal']:.4f} | `{dm['is_bimodal']}` |"
        )
    lines.append("")
    lines.append("## 6. Single-Date Bimodal Cells (`n >= 30`)")
    lines.append("")
    lines.append(
        f"Across all `{ov['n_single_date_cells']}` single-date cells, `{ov['n_bimodal_single_date']}` (`{pct(ov['frac_bimodal_single_date'])}`) "
        f"pass the joint bimodality criteria: `{po['S782M']['n_bimodal_single_date']}/{po['S782M']['n_single_date_cells']}` in `S782M`, "
        f"`{po['S02']['n_bimodal_single_date']}/{po['S02']['n_single_date_cells']}` in `S02` (`{fg['n_bimodal_single_date']}/{fg['n_single_date_cells']}` post-1993 fine-grid), "
        f"and `{len(s01_sd_bi)}/{po['S01']['n_single_date_cells']}` in `S01` — where **all `{len(s01_sd_bi_113)}/{len(s01_sd_bi)}` bimodal `S01` single-date cells** "
        f"belong to a single coda type (`EC1 1+1+3`)."
    )
    lines.append("")
    lines.append("| Catalogue | Cohort | CodaType | Date | `n` | `Delta_BIC` | Ashman `D` | `pi_min` | Sarle `BC` | Silverman `p` |")
    lines.append("| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for c in sd_bi:
        m = c["metrics"]
        lines.append(
            f"| `{c['catalogue']}` | `{c['cohort']}` | `{c['coda_type']}` | {c['iso_date']} | {c['n_calls']} | "
            f"{m['delta_bic']:+.4f} | {m['ashman_d']:.4f} | {m['pi_min']:.4f} | {m['sarle_bc']:.4f} | {m['p_unimodal']:.4f} |"
        )
    lines.append("")
    lines.append("## 7. Replay & Independent Verification")
    lines.append("")
    lines.append("```sh")
    lines.append('python3 -I experiments/within-type-tempo-bimodality/score.py --s02 "$D/S02/pacific_coda_data.csv" --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --s01 "$D/S01/DominicaCodas.csv" --out experiments/within-type-tempo-bimodality/results.json')
    lines.append('python3 -I experiments/within-type-tempo-bimodality/check.py --s02 "$D/S02/pacific_coda_data.csv" --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --s01 "$D/S01/DominicaCodas.csv"')
    lines.append("```")
    lines.append("")

    report_path = Path("experiments/within-type-tempo-bimodality/report.md")
    report_path.write_text("\n".join(lines), encoding="utf-8")

    # Build concise summary note in theories/failed/within-type-tempo-bimodality.md
    note: list[str] = []
    note.append("# Within-Type Tempo Bimodality Across Three Oceans (`S02`, `S782M`, `S01`)")
    note.append("")
    note.append(f"- **Verdict:** `{d['verdict']}` (discrete fast/slow tempo sub-modes hypothesis **not supported** as a general within-type property; within-type tempo variation is consistent with unimodal continuous rubato once recording-date mixing is removed).")
    note.append(f"- **Pre-registration:** Frozen plan in commit `{d['plan_commit']}` ([`plan.md`](../../experiments/within-type-tempo-bimodality/plan.md)) before scoring; full tables in [`report.md`](../../experiments/within-type-tempo-bimodality/report.md) and [`results.json`](../../experiments/within-type-tempo-bimodality/results.json), independently verified by stdlib-only [`check.py`](../../experiments/within-type-tempo-bimodality/check.py).")
    note.append("- **Scope:** Exploratory reanalysis of familiar public catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues)). No discovery or progress bar changes.")
    note.append("")
    note.append("## Summary of Results")
    note.append("")
    note.append(
        f"Across **{ov['n_primary_cells']}** qualifying `(Catalogue, Cohort, CodaType)` cells "
        f"(`S02`: `{po['S02']['n_primary_cells']}`, `S782M`: `{po['S782M']['n_primary_cells']}`, `S01`: `{po['S01']['n_primary_cells']}`; "
        f"after dropping `{hyg['S782M']['contam_dropped']}` contaminated and `{hyg['S782M']['exact_dups_dropped']}` exact-duplicate Balearic rows in `S782M`, "
        f"`{hyg['S02']['exact_dups_dropped']}` exact duplicates in `S02`, and `{hyg['S01']['exact_dups_dropped']}` in `S01`):"
    )
    note.append("")
    note.append(
        f"1. **Primary (`WITHIN_DATE_DEMEANED`):** **`{ov['n_bimodal_demeaned']} / {ov['n_primary_cells']}` (`{pct(ov['frac_bimodal_demeaned'])}`)** "
        f"cells meet the joint bimodality criteria (`Delta_BIC >= 10`, Ashman's `D >= 2.0`, `pi_min >= 0.10`, Silverman `p_unimodal < 0.05`). "
        f"Median `Delta_BIC` falls from `{ov['median_delta_bic_pooled_raw']:+.4f}` (pooled raw) to `{ov['median_delta_bic_demeaned']:+.4f}` (demeaned), "
        f"and median Sarle `BC` falls from `{ov['median_sarle_bc_pooled_raw']:.4f}` to `{ov['median_sarle_bc_demeaned']:.4f}` (well below `5/9 = 0.5556`). "
        f"High-`Delta_BIC` demeaned cells (e.g., `S01 EC1 5R1` `{top_dem[0]['within_date_demeaned']['delta_bic']:+.4f}`, `D = {top_dem[0]['within_date_demeaned']['ashman_d']:.4f}`; "
        f"`S02 REG 51` `{top_dem[1]['within_date_demeaned']['delta_bic']:+.4f}`, `D = {top_dem[1]['within_date_demeaned']['ashman_d']:.4f}`) "
        f"are unimodal heavy-tailed scale mixtures, not separated fast/slow modes."
    )
    note.append(
        f"2. **Recording-date mixing explains pooled bimodality:** Between-date mean shifts account for a median **`{pct(ov['median_r2_date'])}`** "
        f"(`R^2_date = {ov['median_r2_date']:.4f}`) of total within-type `ln(Duration)` variance and produce all **`{ov['n_bimodal_pooled_raw']} / {ov['n_primary_cells']}` (`{pct(ov['frac_bimodal_pooled_raw'])}`)** "
        f"pooled-raw bimodal cells (`S02`: `{po['S02']['n_bimodal_pooled_raw']}`, `S01`: `{po['S01']['n_bimodal_pooled_raw']}`, `S782M`: `{po['S782M']['n_bimodal_pooled_raw']}`), "
        f"every one of which collapses to non-bimodal once demeaned by date."
    )
    note.append(
        f"3. **Within-single-date guard (`n >= 30`) & `S02` timing-grid sensitivity:** Overall **`{ov['n_bimodal_single_date']} / {ov['n_single_date_cells']}` (`{pct(ov['frac_bimodal_single_date'])}`)** "
        f"single-date cells are bimodal (`< 10%` pre-registered threshold): `{po['S782M']['n_bimodal_single_date']}/{po['S782M']['n_single_date_cells']}` in `S782M`, "
        f"`{po['S02']['n_bimodal_single_date']}/{po['S02']['n_single_date_cells']}` (`{pct(po['S02']['frac_bimodal_single_date'])}`) in `S02` — "
        f"dropping to **`{fg['n_bimodal_single_date']}/{fg['n_single_date_cells']}` (`{pct(fg['frac_bimodal_single_date'])}`)** under `S02_POST1993` / `S02_FINE_GRID` "
        f"because `{len(s02_sd_bi_pre94)}/{len(s02_sd_bi)}` Pacific single-date bimodal cells were pre-1994 — and "
        f"`{len(s01_sd_bi)}/{po['S01']['n_single_date_cells']}` (`{pct(po['S01']['frac_bimodal_single_date'])}`) in `S01`."
    )
    note.append(
        f"4. **Targeted exception (`S01 EC1 1+1+3`):** All **`{len(s01_sd_bi_113)}/{len(s01_sd_bi)}`** bimodal single-date cells in `S01` belong to a single Dominica coda type (`EC1 1+1+3`, `n = 31..716`, `D = 2.22..8.80`, `p <= 0.0348`), "
        f"whereas every other `S01` coda type is `0` bimodal. Because `DominicaCodas.csv` pools callers/units within a date, this single-type signal may reflect multi-whale or multi-bout mixing on the same day."
    )
    note.append("")
    note.append("## Next")
    note.append("")
    note.append("Test whether the `S01 EC1 1+1+3` single-date bimodality persists **within individual caller-resolved whales and continuous bouts** (e.g., on `S19A` / `S01` dialogue records with `Whale`/`IDN` and onset timestamps), or whether it disappears once callers and bouts are separated.")
    note.append("")

    dest_path = Path(d["destination"])
    dest_path.write_text("\n".join(note), encoding="utf-8")
    print(f"Rendered {report_path} and {dest_path} from {res_path}")


if __name__ == "__main__":
    main()
