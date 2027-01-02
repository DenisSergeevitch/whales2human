#!/usr/bin/env python3
"""Programmatically render report.md and the verdict theory doc from results.json.

Supports --check to verify zero drift on disk.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def fmt(x: float, signed: bool = True, digits: int = 6) -> str:
    return f"{x:+.{digits}f}" if signed else f"{x:.{digits}f}"


def fmt_p(p: float) -> str:
    return f"{p:.4f}"


def fmt_ci(ci: list[float], digits: int = 6) -> str:
    return f"`[{fmt(ci[0], digits=digits)}, {fmt(ci[1], digits=digits)}]`"


def make_model_row(label: str, b: dict[str, Any]) -> str:
    lo = b["lodo"]
    return (
        f"| {label} | {b['n_obs']:,} | {b['n_strata']} | {b['n_dates']} | "
        f"`{fmt(b['beta'])}` | {fmt_ci(b['ci95'])} | "
        f"`{fmt_p(b['p_perm_pos'])}` | `{fmt_p(b['p_perm_two'])}` | "
        f"`{fmt(b['beta_prev'], digits=4)}` | "
        f"`{fmt(lo['pooled_delta_mse'])}` | `{fmt(lo['date_mean_delta_mse'])}` | "
        f"{lo['dates_won']}/{lo['n_dates']} ({'Yes' if lo['sign_preserved_pos'] else 'No'}) |"
    )


def render_report(res: dict[str, Any]) -> str:
    p = res["s19a_primary"]
    pc = res["parse_counts"]
    cnt = p["counts"]
    sens = res["s19a_sensitivities"]
    s01 = res["s01"]
    prm = res["parameters"]
    sha = res["inputs_sha256"]
    gd = res["verdict_gates"]["duration"]
    gc = res["verdict_gates"]["nclicks"]

    primary_rows = "\n".join([
        make_model_row("`M1_DUR`: `ln(Duration_t)` + `ln(gap_before_t)` + `FE(Date, Tag)`", p["m1_dur"]),
        make_model_row("`M1_CLK`: `nClicks_t` + `ln(gap_before_t)` + `FE(Date, Tag)`", p["m1_clk"]),
        make_model_row("`M2_DUR_TYPE`: `ln(Duration_t)` + `ln(gap_before_t)` + `FE(Date, Tag, CodaType_t)`", p["m2_dur_type"]),
        make_model_row("`M2_CLK_TYPE`: `nClicks_t` + `ln(gap_before_t)` + `FE(Date, Tag, CodaType_t)`", p["m2_clk_type"]),
    ])

    sens_rows = "\n".join([
        make_model_row("`drop_both` (`51` dual-focal pairs dropped): `ln(Duration_t)`", sens["drop_both"]["dur"]),
        make_model_row("`drop_both` (`51` dual-focal pairs dropped): `nClicks_t`", sens["drop_both"]["clk"]),
        make_model_row("`drop_both` within-`CodaType_t`: `ln(Duration_t)`", sens["drop_both"]["dur_type"]),
        make_model_row("`drop_all_second_tag` (`454` rows): `ln(Duration_t)`", sens["drop_all_second_tag"]["dur"]),
        make_model_row("`drop_all_second_tag` (`454` rows): `nClicks_t`", sens["drop_all_second_tag"]["clk"]),
        make_model_row("`drop_all_second_tag` within-`CodaType_t`: `ln(Duration_t)`", sens["drop_all_second_tag"]["dur_type"]),
        make_model_row("`no_intervening_partner` (pure silence, no `Focal==0`): `ln(Duration_t)`", sens["no_intervening_partner"]["dur"]),
        make_model_row("`no_intervening_partner` (pure silence, no `Focal==0`): `nClicks_t`", sens["no_intervening_partner"]["clk"]),
        make_model_row("`no_intervening_partner` within-`CodaType_t`: `ln(Duration_t)`", sens["no_intervening_partner"]["dur_type"]),
        make_model_row("`no_intervening_partner` within-`CodaType_t`: `nClicks_t`", sens["no_intervening_partner"]["clk_type"]),
        make_model_row("`clean_rows` (excl. `76` `s19a-rows` lines): `ln(Duration_t)`", sens["clean_rows"]["dur"]),
        make_model_row("`clean_rows` (excl. `76` `s19a-rows` lines): `nClicks_t`", sens["clean_rows"]["clk"]),
        make_model_row("`clean_rows` within-`CodaType_t`: `ln(Duration_t)`", sens["clean_rows"]["dur_type"]),
        make_model_row("`clean_rows` within-`CodaType_t`: `nClicks_t`", sens["clean_rows"]["clk_type"]),
        make_model_row("`no_skip_tags` (excl. `sw091a`, `sw078c`): `ln(Duration_t)`", sens["no_skip_tags"]["dur"]),
        make_model_row("`no_skip_tags` (excl. `sw091a`, `sw078c`): `nClicks_t`", sens["no_skip_tags"]["clk"]),
        make_model_row("`cap_10s` (`0 < gap <= 10 s`): `ln(Duration_t)`", sens["cap_10s"]["dur"]),
        make_model_row("`cap_10s` (`0 < gap <= 10 s`): `nClicks_t`", sens["cap_10s"]["clk"]),
        make_model_row("`no_prev_cap` (incl. bout-initial, no `gap_before` ctrl): `ln(Duration_t)`", sens["no_prev_cap"]["dur"]),
        make_model_row("`no_prev_cap` (incl. bout-initial, no `gap_before` ctrl): `nClicks_t`", sens["no_prev_cap"]["clk"]),
    ])

    s01_rows = "\n".join([
        make_model_row("`S01_WHALE1` (`Whale == 1`, `FE(Date, Tag)`): `ln(Duration_t)`", s01["whale1"]["dur"]),
        make_model_row("`S01_WHALE1` (`Whale == 1`, `FE(Date, Tag)`): `nClicks_t`", s01["whale1"]["clk"]),
        make_model_row("`S01_ALL_WHALES` (all `Whale`, `FE(REC, Whale)`): `ln(Duration_t)`", s01["all_whales"]["dur"]),
        make_model_row("`S01_ALL_WHALES` (all `Whale`, `FE(REC, Whale)`): `nClicks_t`", s01["all_whales"]["clk"]),
        make_model_row("`S01_CLEAN_REC` (excl. 4 multi-conv `REC`s & fault lines): `ln(Duration_t)`", s01["clean_rec"]["dur"]),
        make_model_row("`S01_CLEAN_REC` (excl. 4 multi-conv `REC`s & fault lines): `nClicks_t`", s01["clean_rec"]["clk"]),
    ])

    lodo_dur_rows = "\n".join(
        f"| `{row['date']}` | {row['n_obs']} | `{fmt(row['beta_train'])}` | `{fmt(row['mse0'], signed=False)}` | `{fmt(row['mse1'], signed=False)}` | `{fmt(row['delta_mse'])}` |"
        for row in p["m1_dur"]["lodo"]["per_date"]
    )

    m3_tag = p["m3_joint_tag"]
    m3_typ = p["m3_joint_type"]

    gate_rows = "\n".join([
        f"| 1. Primary `beta > 0`, boot CI > 0, `p_perm_pos < 0.0125` | {'PASS' if gd['gate1_primary_ci_perm'] else 'FAIL'} | {'PASS' if gc['gate1_primary_ci_perm'] else 'FAIL'} |",
        f"| 2. LODO pooled & date-mean `Delta_MSE > 0`, 14/14 positive | {'PASS' if gd['gate2_lodo'] else 'FAIL'} | {'PASS' if gc['gate2_lodo'] else 'FAIL'} |",
        f"| 3. Within-`CodaType_t` `beta > 0`, CI > 0, `p_perm_pos < 0.025` | {'PASS' if gd['gate3_within_type'] else 'FAIL'} | {'PASS' if gc['gate3_within_type'] else 'FAIL'} |",
        f"| 4. `drop_both`, `drop_all_second_tag`, `clean_rows` all positive & `p < 0.05` | {'PASS' if gd['gate4_dedup_and_clean'] else 'FAIL'} | {'PASS' if gc['gate4_dedup_and_clean'] else 'FAIL'} |",
        f"| 5. `no_intervening_partner` `beta > 0` & `p_perm_pos < 0.05` | {'PASS' if gd['gate5_no_intervening_partner'] else 'FAIL'} | {'PASS' if gc['gate5_no_intervening_partner'] else 'FAIL'} |",
        f"| 6. `S01` (`whale1` & `all_whales`) `beta > 0` & `p_perm_pos < 0.05` | {'PASS' if gd['gate6_s01_consistency'] else 'FAIL'} | {'PASS' if gc['gate6_s01_consistency'] else 'FAIL'} |",
    ])

    return f"""# Post-Coda Recovery Pause vs. Preceding Coda Duration and Click Count (`S19A` & `S01`)

**Verdict:** `{res['verdict']}`  
**Destination:** [`{res['destination']}`](../../{res['destination']})  
**Frozen plan:** [`plan.md`](plan.md) (commit `{res['frozen_plan_commit'][:10]}`)  
**Framing:** Stage 2 within-voice timing exploratory reanalysis on familiar Dominica catalogues (`S19A`, Assayag, Gero, Paradise & Diamant 2026; `S01`, Sharma et al. 2024 / Project CETI / DSWP). `Focal == 1` and `Whale` labels are treated strictly as table-level annotation roles, not independently verified biological caller identities, with **zero** listener-response claims. No discovery-table (`README.md`) or progress-bar (`assets/progress.json`) checks change.

---

## 1. Dataset Counts and Known-Fault Screening

| Catalogue | Raw rows | `sw106a >= 30,625 s` dropped | Clock/other invalid dropped | Valid rows | Canonical tags / dates | SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `S19A` (`dswp-2014-2016-retagged-maor-2025.csv`) | {pc['s19a']['raw_rows']:,} | {pc['s19a']['sw106a_tag_off_dropped']:,} | {pc['s19a']['invalid_fields_dropped']:,} | {pc['s19a']['valid_focal1_rows']:,} (`Focal==1`) / {pc['s19a']['valid_focal0_rows']:,} (`Focal==0`) | {pc['s19a']['n_tags_all']} tags -> {pc['s19a']['n_dates_all']} ISO dates | `{sha['S19A/dswp-2014-2016-retagged-maor-2025.csv'][:12]}...` |
| `S01` (`sperm-whale-dialogues.csv`) | {pc['s01']['raw_rows']:,} | {pc['s01']['sw106a_tag_off_dropped']:,} | {pc['s01']['invalid_fields_dropped']:,} (`sw133a` shifted: {pc['s01']['sw133a_clock_shifted']}) | {pc['s01']['valid_rows']:,} (all `Whale`) | 22 tags -> 13 ISO dates | `{sha['S01/sperm-whale-dialogues.csv'][:12]}...` |

In `S19A` primary (`0 < gap_before <= {prm['max_gap_primary_s']:.0f} s` and `0 < gap_after <= {prm['max_gap_primary_s']:.0f} s` within `(Date, Tag, Bout)`):
- Eligible focal triples before cross-tag deduplication: **{cnt['total_focal_pairs_after_positive']:,}**
- Dual-focal pairs matched via `tools/coda-pairs.csv`: **{cnt['dual_focal_pairs_matched']}** (`{cnt['excluded_dedup']}` triples excluded under `keep_one_dual_focal`)
- Retained `S19A_PRIMARY` observations: **{cnt['retained_obs']:,}** ({p['n_without_intervening_partner']:,} with zero intervening `Focal == 0` codas in `(offset_t, onset_{{t+1}})`; {p['n_with_intervening_partner']:,} with at least one intervening `Focal == 0` coda).

---

## 2. Primary `S19A` Fixed-Effects Results

All models control for local bout tempo `ln(gap_before_t)` and fixed effects (`FE`), using `B = {prm['n_boot']:,}` date-cluster refit bootstrap draws (`seed={prm['boot_seed']}`), `P = {prm['n_perm']:,}` Freedman-Lane within-session residual permutations (`seed={prm['perm_seed']}`), and 14-fold leave-one-date-out (LODO) evaluation.

| Model | `n` | Strata | Dates | `beta` | Bootstrap 95% CI | `p_perm_pos` | `p_perm_two` | `beta_prev` | LODO pooled `Delta_MSE` | LODO date-mean `Delta_MSE` | LODO dates won (pos sign) |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
{primary_rows}

**Joint `3 x 3` FE-OLS diagnostic (`ln(Duration_t)` + `nClicks_t` + `ln(gap_before_t)`):**
- `FE(Date, Tag)` (`n = {m3_tag['n_obs']:,}`, `{m3_tag['n_strata']}` strata): `beta_dur = {fmt(m3_tag['beta_dur'])}` ({fmt_ci(m3_tag['ci95_dur'])}), `beta_clk = {fmt(m3_tag['beta_clk'])}` ({fmt_ci(m3_tag['ci95_clk'])}), `beta_prev = {fmt(m3_tag['beta_prev'], digits=4)}`.
- `FE(Date, Tag, CodaType_t)` (`n = {m3_typ['n_obs']:,}`, `{m3_typ['n_strata']}` strata): `beta_dur = {fmt(m3_typ['beta_dur'])}` ({fmt_ci(m3_typ['ci95_dur'])}), `beta_clk = {fmt(m3_typ['beta_clk'])}` ({fmt_ci(m3_typ['ci95_clk'])}), `beta_prev = {fmt(m3_typ['beta_prev'], digits=4)}`.

**Key scientific finding:** Neither `ln(Duration_t)` (`beta = {fmt(p['m1_dur']['beta'])}`, `p_perm_pos = {fmt_p(p['m1_dur']['p_perm_pos'])}`, `p_perm_two = {fmt_p(p['m1_dur']['p_perm_two'])}`) nor `nClicks_t` (`beta = {fmt(p['m1_clk']['beta'])}`, `p_perm_pos = {fmt_p(p['m1_clk']['p_perm_pos'])}`, `p_perm_two = {fmt_p(p['m1_clk']['p_perm_two'])}`) shows a positive post-coda recovery pause. On the contrary, within `(Date, Tag)` both slopes are **negative** (longer codas are followed by slightly shorter gaps before controlling for coda type), and once `CodaType_t` is absorbed via `FE(Date, Tag, CodaType_t)` (`M2_DUR_TYPE`: `beta = {fmt(p['m2_dur_type']['beta'])}`, `p_perm_two = {fmt_p(p['m2_dur_type']['p_perm_two'])}`, LODO `Delta_MSE = {fmt(p['m2_dur_type']['lodo']['pooled_delta_mse'])}`), the duration effect vanishes into noise. Meanwhile, local bout tempo `ln(gap_before_t)` remains strongly positive (`beta_prev ~ +0.20` to `+0.26`) throughout.

---

## 3. `S19A` Sensitivity Analyses & Turn-Taking Separation

| Sensitivity | `n` | Strata | Dates | `beta` | Bootstrap 95% CI | `p_perm_pos` | `p_perm_two` | `beta_prev` | LODO pooled `Delta_MSE` | LODO date-mean `Delta_MSE` | LODO dates won (pos sign) |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
{sens_rows}

Excluding pairs with an intervening `Focal == 0` coda (`no_intervening_partner`, `n = {sens['no_intervening_partner']['dur']['n_obs']:,}`) keeps the `(Date, Tag)` duration slope negative (`beta = {fmt(sens['no_intervening_partner']['dur']['beta'])}`, `p_perm_two = {fmt_p(sens['no_intervening_partner']['dur']['p_perm_two'])}`), confirming that the absence of a positive recovery pause is not masked by partner turn-taking.

---

## 4. Cross-Catalogue Consistency Check (`S01` Dialogues)

`S01/sperm-whale-dialogues.csv` shares ~96% of Dominica 2014–2016 codas with `S19A` and is audited here with `sw106a < 30,625 s`, `sw133a - 7,446.3355 s`, `coda-pairs.csv` deduplication, and `(REC, Whale)` scoping (`coda-numbers-restart`, `coda-borders-inside-recording`).

| `S01` Variant | `n` | Strata | Dates | `beta` | Bootstrap 95% CI | `p_perm_pos` | `p_perm_two` | `beta_prev` | LODO pooled `Delta_MSE` | LODO date-mean `Delta_MSE` | LODO dates won (pos sign) |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
{s01_rows}

---

## 5. Per-Date LODO Breakdown (`M1_DUR`, `S19A_PRIMARY`)

| Date | `n_obs` | `beta_train` | `MSE_0` | `MSE_1` | `Delta_MSE` |
| --- | ---: | ---: | ---: | ---: | ---: |
{lodo_dur_rows}

---

## 6. Pre-Registered Verdict Gates

| Gate | `ln(Duration_t)` | `nClicks_t` |
| --- | --- | --- |
{gate_rows}
| **Final Verdict** | **`{res['verdict']}`** | **`{res['verdict']}`** |

---

## 7. Exact Replay Commands

Set `$D` to the external dataset directory containing `S19A/` and `S01/`:

```sh
python3 -I experiments/post-coda-recovery-pause/score.py --self-test
python3 -I experiments/post-coda-recovery-pause/score.py --data-dir "$D"
python3 -I experiments/post-coda-recovery-pause/check.py --data-dir "$D"
python3 -I experiments/post-coda-recovery-pause/render_docs.py --check
```
"""


def render_theory(res: dict[str, Any]) -> str:
    p = res["s19a_primary"]
    sens = res["s19a_sensitivities"]
    s01 = res["s01"]
    m1d = p["m1_dur"]
    m1c = p["m1_clk"]
    m2d = p["m2_dur_type"]
    m2c = p["m2_clk_type"]
    nip_d = sens["no_intervening_partner"]["dur"]
    nip_dt = sens["no_intervening_partner"]["dur_type"]
    db_d = sens["drop_both"]["dur"]
    das_d = sens["drop_all_second_tag"]["dur"]
    cr_d = sens["clean_rows"]["dur"]
    s01_w1_d = s01["whale1"]["dur"]
    s01_w1_c = s01["whale1"]["clk"]
    s01_all_d = s01["all_whales"]["dur"]
    s01_all_c = s01["all_whales"]["clk"]

    return f"""# Post-coda recovery pause vs. preceding coda duration and click count (`S19A` & `S01`)

@lebedevilya · 2027-01-02 · [Frozen plan](../../experiments/post-coda-recovery-pause/plan.md) (`{res['frozen_plan_commit'][:10]}`) · [Full report](../../experiments/post-coda-recovery-pause/report.md) · [Results](../../experiments/post-coda-recovery-pause/results.json)

**Verdict: `{res['verdict']}`.** Within same-annotation-role Dominica sperm whale coda bouts (`0 < gap_after <= 20 s`), neither preceding coda duration (`ln(Duration_t)`) nor click count (`nClicks_t`) predicts a **longer** subsequent silence (`ln(gap_after_t)`) after controlling for `(Date, Tag)` fixed effects, local bout tempo (`ln(gap_before_t)`), and `CodaType_t`. Instead, raw within-`(Date, Tag)` slopes are **negative** (`beta_dur = {fmt(m1d['beta'])}`, `beta_clk = {fmt(m1c['beta'])}`) and vanish or fail out-of-sample LODO once `CodaType_t` is controlled (`M2_DUR_TYPE`: `beta = {fmt(m2d['beta'])}`, `p_perm_two = {fmt_p(m2d['p_perm_two'])}`, LODO `Delta_MSE = {fmt(m2d['lodo']['pooled_delta_mse'])}`). This Stage 2 within-voice timing reanalysis changes no discovery-table entry (`README.md`) or progress-bar stage (`assets/progress.json`).

## Why the prediction failed

| Model / Check | `n` | `beta` | Date-cluster 95% CI | `p_perm_pos` | `p_perm_two` | LODO `Delta_MSE` |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| `S19A` `M1_DUR` (`FE(Date, Tag)`) | {m1d['n_obs']:,} | `{fmt(m1d['beta'])}` | {fmt_ci(m1d['ci95'])} | `{fmt_p(m1d['p_perm_pos'])}` | `{fmt_p(m1d['p_perm_two'])}` | `{fmt(m1d['lodo']['pooled_delta_mse'])}` |
| `S19A` `M1_CLK` (`FE(Date, Tag)`) | {m1c['n_obs']:,} | `{fmt(m1c['beta'])}` | {fmt_ci(m1c['ci95'])} | `{fmt_p(m1c['p_perm_pos'])}` | `{fmt_p(m1c['p_perm_two'])}` | `{fmt(m1c['lodo']['pooled_delta_mse'])}` |
| `S19A` `M2_DUR_TYPE` (`FE(Date, Tag, CodaType_t)`) | {m2d['n_obs']:,} | `{fmt(m2d['beta'])}` | {fmt_ci(m2d['ci95'])} | `{fmt_p(m2d['p_perm_pos'])}` | `{fmt_p(m2d['p_perm_two'])}` | `{fmt(m2d['lodo']['pooled_delta_mse'])}` |
| `S19A` `M2_CLK_TYPE` (`FE(Date, Tag, CodaType_t)`) | {m2c['n_obs']:,} | `{fmt(m2c['beta'])}` | {fmt_ci(m2c['ci95'])} | `{fmt_p(m2c['p_perm_pos'])}` | `{fmt_p(m2c['p_perm_two'])}` | `{fmt(m2c['lodo']['pooled_delta_mse'])}` |
| `S19A` `no_intervening_partner` (`ln(Dur)`) | {nip_d['n_obs']:,} | `{fmt(nip_d['beta'])}` | {fmt_ci(nip_d['ci95'])} | `{fmt_p(nip_d['p_perm_pos'])}` | `{fmt_p(nip_d['p_perm_two'])}` | `{fmt(nip_d['lodo']['pooled_delta_mse'])}` |
| `S19A` `no_intervening_partner` within-type (`ln(Dur)`) | {nip_dt['n_obs']:,} | `{fmt(nip_dt['beta'])}` | {fmt_ci(nip_dt['ci95'])} | `{fmt_p(nip_dt['p_perm_pos'])}` | `{fmt_p(nip_dt['p_perm_two'])}` | `{fmt(nip_dt['lodo']['pooled_delta_mse'])}` |
| `S19A` `drop_both` (`51` dual-focal pairs, `ln(Dur)`) | {db_d['n_obs']:,} | `{fmt(db_d['beta'])}` | {fmt_ci(db_d['ci95'])} | `{fmt_p(db_d['p_perm_pos'])}` | `{fmt_p(db_d['p_perm_two'])}` | `{fmt(db_d['lodo']['pooled_delta_mse'])}` |
| `S19A` `drop_all_second_tag` (`ln(Dur)`) | {das_d['n_obs']:,} | `{fmt(das_d['beta'])}` | {fmt_ci(das_d['ci95'])} | `{fmt_p(das_d['p_perm_pos'])}` | `{fmt_p(das_d['p_perm_two'])}` | `{fmt(das_d['lodo']['pooled_delta_mse'])}` |
| `S19A` `clean_rows` (`ln(Dur)`) | {cr_d['n_obs']:,} | `{fmt(cr_d['beta'])}` | {fmt_ci(cr_d['ci95'])} | `{fmt_p(cr_d['p_perm_pos'])}` | `{fmt_p(cr_d['p_perm_two'])}` | `{fmt(cr_d['lodo']['pooled_delta_mse'])}` |
| `S01_WHALE1` (`ln(Duration_t)`) | {s01_w1_d['n_obs']:,} | `{fmt(s01_w1_d['beta'])}` | {fmt_ci(s01_w1_d['ci95'])} | `{fmt_p(s01_w1_d['p_perm_pos'])}` | `{fmt_p(s01_w1_d['p_perm_two'])}` | `{fmt(s01_w1_d['lodo']['pooled_delta_mse'])}` |
| `S01_WHALE1` (`nClicks_t`) | {s01_w1_c['n_obs']:,} | `{fmt(s01_w1_c['beta'])}` | {fmt_ci(s01_w1_c['ci95'])} | `{fmt_p(s01_w1_c['p_perm_pos'])}` | `{fmt_p(s01_w1_c['p_perm_two'])}` | `{fmt(s01_w1_c['lodo']['pooled_delta_mse'])}` |
| `S01_ALL_WHALES` (`ln(Duration_t)`, `FE(REC, Whale)`) | {s01_all_d['n_obs']:,} | `{fmt(s01_all_d['beta'])}` | {fmt_ci(s01_all_d['ci95'])} | `{fmt_p(s01_all_d['p_perm_pos'])}` | `{fmt_p(s01_all_d['p_perm_two'])}` | `{fmt(s01_all_d['lodo']['pooled_delta_mse'])}` |
| `S01_ALL_WHALES` (`nClicks_t`, `FE(REC, Whale)`) | {s01_all_c['n_obs']:,} | `{fmt(s01_all_c['beta'])}` | {fmt_ci(s01_all_c['ci95'])} | `{fmt_p(s01_all_c['p_perm_pos'])}` | `{fmt_p(s01_all_c['p_perm_two'])}` | `{fmt(s01_all_c['lodo']['pooled_delta_mse'])}` |

## What to preserve

1. **No post-coda refractory/recovery pause scaling:** Contrary to a biomechanical or breath-recovery model, longer codas do not force longer post-coda pauses in Dominica focal-role bouts (`0/6` pre-registered gates passed for both `ln(Duration_t)` and `nClicks_t`), complementing [T-3593 (`pre-post-pause-asymmetry`)](pre-post-pause-asymmetry.md).
2. **Coda-type mixture explains the raw negative association:** Within `(Date, Tag)`, longer codas coincide with slightly shorter subsequent silences (`beta_dur = {fmt(m1d['beta'])}`), even when excluding gaps with intervening `Focal == 0` partner codas (`beta_dur = {fmt(nip_d['beta'])}`), consistent with bout regimes where multi-click/long codas occur in rapid exchanges. Controlling for `CodaType_t` eliminates the duration slope (`beta_dur_type = {fmt(m2d['beta'])}`, `p_perm_two = {fmt_p(m2d['p_perm_two'])}`, negative LODO `Delta_MSE`).
3. **Strong local bout-tempo persistence:** Across all models, `ln(gap_before_t)` strongly predicts `ln(gap_after_t)` (`beta_prev = {fmt(m1d['beta_prev'], digits=4)}` in `M1_DUR`, `{fmt(m2d['beta_prev'], digits=4)}` in `M2_DUR_TYPE`).
4. **Methodological caveats & attribution:** `S19A` (Maor Assayag, Shane Gero, Orr Paradise & Roee Diamant, 2026; [S19A](../../SOURCES.md#s19a-retagged-deployment)) and `S01` (Sharma et al., 2024 / Project CETI / DSWP; [S01](../../SOURCES.md#s01-dominica-dialogues)) share ~96% of Dominica 2014–2016 codas. `Focal == 1` and `Whale` labels are table-level annotation roles (`coda-loudness-label`, `coda-two-wearers`, `coda-numbers-restart`), not verified biological caller identities, and surface bouts (< 2 m) can omit calls (`coda-surface-gap`).
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render report.md and theory doc from results.json.")
    parser.add_argument("--check", action="store_true", help="Verify generated docs match disk without writing")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[2]
    exp_dir = Path(__file__).resolve().parent
    res = json.loads((exp_dir / "results.json").read_text(encoding="utf-8"))

    targets = [
        (exp_dir / "report.md", render_report(res)),
        (repo_root / res["destination"], render_theory(res)),
    ]

    if args.check:
        out_of_sync = []
        for path, expected in targets:
            if not path.exists() or path.read_text(encoding="utf-8") != expected:
                out_of_sync.append(str(path.relative_to(repo_root)))
        if out_of_sync:
            print(f"RENDER CHECK FAIL: out of sync: {', '.join(out_of_sync)}", file=sys.stderr)
            return 1
        print("RENDER CHECK PASS: report.md and theory doc match results.json.")
        return 0

    for path, content in targets:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path.relative_to(repo_root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
