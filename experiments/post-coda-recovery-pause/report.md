# Post-Coda Recovery Pause vs. Preceding Coda Duration and Click Count (`S19A` & `S01`)

**Verdict:** `NULL_OR_CONFOUNDED`  
**Destination:** [`theories/failed/post-coda-recovery-pause.md`](../../theories/failed/post-coda-recovery-pause.md)  
**Frozen plan:** [`plan.md`](plan.md) (commit `c7031ea9fc`)  
**Framing:** Stage 2 within-voice timing exploratory reanalysis on familiar Dominica catalogues (`S19A`, Assayag, Gero, Paradise & Diamant 2026; `S01`, Sharma et al. 2024 / Project CETI / DSWP). `Focal == 1` and `Whale` labels are treated strictly as table-level annotation roles, not independently verified biological caller identities, with **zero** listener-response claims. No discovery-table (`README.md`) or progress-bar (`assets/progress.json`) checks change.

---

## 1. Dataset Counts and Known-Fault Screening

| Catalogue | Raw rows | `sw106a >= 30,625 s` dropped | Clock/other invalid dropped | Valid rows | Canonical tags / dates | SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `S19A` (`dswp-2014-2016-retagged-maor-2025.csv`) | 3,933 | 59 | 157 | 1,398 (`Focal==1`) / 2,319 (`Focal==0`) | 23 tags -> 14 ISO dates | `17b37605e56a...` |
| `S01` (`sperm-whale-dialogues.csv`) | 3,840 | 59 | 8 (`sw133a` shifted: 52) | 3,773 (all `Whale`) | 22 tags -> 13 ISO dates | `1856c8bf915c...` |

In `S19A` primary (`0 < gap_before <= 20 s` and `0 < gap_after <= 20 s` within `(Date, Tag, Bout)`):
- Eligible focal triples before cross-tag deduplication: **1,038**
- Dual-focal pairs matched via `tools/coda-pairs.csv`: **51** (`35` triples excluded under `keep_one_dual_focal`)
- Retained `S19A_PRIMARY` observations: **1,003** (399 with zero intervening `Focal == 0` codas in `(offset_t, onset_{t+1})`; 604 with at least one intervening `Focal == 0` coda).

---

## 2. Primary `S19A` Fixed-Effects Results

All models control for local bout tempo `ln(gap_before_t)` and fixed effects (`FE`), using `B = 2,000` date-cluster refit bootstrap draws (`seed=20270102`), `P = 2,000` Freedman-Lane within-session residual permutations (`seed=20270103`), and 14-fold leave-one-date-out (LODO) evaluation.

| Model | `n` | Strata | Dates | `beta` | Bootstrap 95% CI | `p_perm_pos` | `p_perm_two` | `beta_prev` | LODO pooled `Delta_MSE` | LODO date-mean `Delta_MSE` | LODO dates won (pos sign) |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `M1_DUR`: `ln(Duration_t)` + `ln(gap_before_t)` + `FE(Date, Tag)` | 1,003 | 21 | 14 | `-0.111811` | `[-0.203750, +0.023896]` | `1.0000` | `0.0005` | `+0.2446` | `+0.000481` | `+0.002712` | 10/14 (No) |
| `M1_CLK`: `nClicks_t` + `ln(gap_before_t)` + `FE(Date, Tag)` | 1,003 | 21 | 14 | `-0.012033` | `[-0.016929, -0.004017]` | `0.9975` | `0.0145` | `+0.2556` | `+0.001190` | `+0.000547` | 10/14 (No) |
| `M2_DUR_TYPE`: `ln(Duration_t)` + `ln(gap_before_t)` + `FE(Date, Tag, CodaType_t)` | 979 | 68 | 14 | `-0.050083` | `[-0.241417, +0.206357]` | `0.7351` | `0.5402` | `+0.2026` | `-0.000938` | `-0.000405` | 6/14 (No) |
| `M2_CLK_TYPE`: `nClicks_t` + `ln(gap_before_t)` + `FE(Date, Tag, CodaType_t)` | 979 | 68 | 14 | `+0.010606` | `[-0.014056, +0.299070]` | `0.1059` | `0.1979` | `+0.2041` | `+0.000175` | `+0.000020` | 9/14 (Yes) |

**Joint `3 x 3` FE-OLS diagnostic (`ln(Duration_t)` + `nClicks_t` + `ln(gap_before_t)`):**
- `FE(Date, Tag)` (`n = 1,003`, `21` strata): `beta_dur = -0.103819` (`[-0.191343, +0.027638]`), `beta_clk = -0.010343` (`[-0.017054, -0.004239]`), `beta_prev = +0.2348`.
- `FE(Date, Tag, CodaType_t)` (`n = 979`, `68` strata): `beta_dur = -0.065713` (`[-0.257804, +0.205942]`), `beta_clk = +0.012335` (`[-0.020049, +0.298676]`), `beta_prev = +0.2062`.

**Key scientific finding:** Neither `ln(Duration_t)` (`beta = -0.111811`, `p_perm_pos = 1.0000`, `p_perm_two = 0.0005`) nor `nClicks_t` (`beta = -0.012033`, `p_perm_pos = 0.9975`, `p_perm_two = 0.0145`) shows a positive post-coda recovery pause. On the contrary, within `(Date, Tag)` both slopes are **negative** (longer codas are followed by slightly shorter gaps before controlling for coda type), and once `CodaType_t` is absorbed via `FE(Date, Tag, CodaType_t)` (`M2_DUR_TYPE`: `beta = -0.050083`, `p_perm_two = 0.5402`, LODO `Delta_MSE = -0.000938`), the duration effect vanishes into noise. Meanwhile, local bout tempo `ln(gap_before_t)` remains strongly positive (`beta_prev ~ +0.20` to `+0.26`) throughout.

---

## 3. `S19A` Sensitivity Analyses & Turn-Taking Separation

| Sensitivity | `n` | Strata | Dates | `beta` | Bootstrap 95% CI | `p_perm_pos` | `p_perm_two` | `beta_prev` | LODO pooled `Delta_MSE` | LODO date-mean `Delta_MSE` | LODO dates won (pos sign) |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `drop_both` (`51` dual-focal pairs dropped): `ln(Duration_t)` | 968 | 21 | 14 | `-0.116919` | `[-0.218736, +0.035555]` | `1.0000` | `0.0005` | `+0.2430` | `+0.000204` | `+0.002809` | 10/14 (No) |
| `drop_both` (`51` dual-focal pairs dropped): `nClicks_t` | 968 | 21 | 14 | `-0.012083` | `[-0.017447, -0.004123]` | `0.9990` | `0.0105` | `+0.2538` | `+0.001251` | `+0.000598` | 10/14 (No) |
| `drop_both` within-`CodaType_t`: `ln(Duration_t)` | 945 | 67 | 14 | `-0.049110` | `[-0.239622, +0.211650]` | `0.7126` | `0.5627` | `+0.2014` | `-0.000990` | `-0.000423` | 6/14 (No) |
| `drop_all_second_tag` (`454` rows): `ln(Duration_t)` | 953 | 20 | 14 | `-0.111449` | `[-0.205857, +0.026044]` | `1.0000` | `0.0005` | `+0.2476` | `+0.000367` | `+0.002780` | 11/14 (No) |
| `drop_all_second_tag` (`454` rows): `nClicks_t` | 953 | 20 | 14 | `-0.012095` | `[-0.017246, -0.004543]` | `0.9960` | `0.0145` | `+0.2581` | `+0.001272` | `+0.000632` | 10/14 (No) |
| `drop_all_second_tag` within-`CodaType_t`: `ln(Duration_t)` | 931 | 63 | 14 | `-0.050722` | `[-0.248861, +0.206243]` | `0.7441` | `0.5557` | `+0.2042` | `-0.000982` | `-0.000413` | 6/14 (No) |
| `no_intervening_partner` (pure silence, no `Focal==0`): `ln(Duration_t)` | 398 | 19 | 12 | `-0.178107` | `[-0.279050, -0.084385]` | `1.0000` | `0.0005` | `+0.2610` | `+0.005077` | `+0.006717` | 9/12 (No) |
| `no_intervening_partner` (pure silence, no `Focal==0`): `nClicks_t` | 398 | 19 | 12 | `-0.009890` | `[-0.015562, +0.037514]` | `0.9490` | `0.1029` | `+0.3182` | `-0.009446` | `-0.003874` | 3/12 (No) |
| `no_intervening_partner` within-`CodaType_t`: `ln(Duration_t)` | 370 | 41 | 12 | `-0.159767` | `[-0.325482, +0.079578]` | `0.9190` | `0.1659` | `+0.2774` | `-0.000236` | `+0.000290` | 7/12 (No) |
| `no_intervening_partner` within-`CodaType_t`: `nClicks_t` | 370 | 41 | 12 | `+0.041251` | `[-0.024339, +0.114536]` | `0.1644` | `0.3088` | `+0.2825` | `-0.001222` | `-0.001289` | 5/12 (No) |
| `clean_rows` (excl. `76` `s19a-rows` lines): `ln(Duration_t)` | 951 | 21 | 14 | `-0.124331` | `[-0.203174, -0.017811]` | `1.0000` | `0.0005` | `+0.2377` | `+0.001595` | `+0.003265` | 10/14 (No) |
| `clean_rows` (excl. `76` `s19a-rows` lines): `nClicks_t` | 951 | 21 | 14 | `-0.016185` | `[-0.018646, +0.007478]` | `0.9990` | `0.0040` | `+0.2526` | `+0.000653` | `+0.000161` | 7/14 (No) |
| `clean_rows` within-`CodaType_t`: `ln(Duration_t)` | 926 | 62 | 14 | `-0.058488` | `[-0.292250, +0.273027]` | `0.7326` | `0.5412` | `+0.1928` | `-0.001430` | `-0.000578` | 6/14 (No) |
| `clean_rows` within-`CodaType_t`: `nClicks_t` | 926 | 62 | 14 | `+0.131437` | `[+0.081675, +0.326807]` | `0.0475` | `0.1004` | `+0.1938` | `-0.000923` | `-0.000013` | 8/14 (Yes) |
| `no_skip_tags` (excl. `sw091a`, `sw078c`): `ln(Duration_t)` | 951 | 19 | 14 | `-0.110226` | `[-0.209571, +0.041356]` | `0.9995` | `0.0015` | `+0.2493` | `+0.000068` | `+0.002010` | 10/14 (No) |
| `no_skip_tags` (excl. `sw091a`, `sw078c`): `nClicks_t` | 951 | 19 | 14 | `-0.011365` | `[-0.012608, -0.001172]` | `0.9940` | `0.0225` | `+0.2599` | `+0.000722` | `+0.000325` | 9/14 (No) |
| `cap_10s` (`0 < gap <= 10 s`): `ln(Duration_t)` | 938 | 21 | 14 | `-0.114484` | `[-0.216358, +0.019299]` | `1.0000` | `0.0005` | `+0.2963` | `+0.000398` | `+0.001671` | 10/14 (No) |
| `cap_10s` (`0 < gap <= 10 s`): `nClicks_t` | 938 | 21 | 14 | `-0.007309` | `[-0.012235, +0.006261]` | `0.9800` | `0.0475` | `+0.3280` | `+0.000012` | `+0.000052` | 7/14 (No) |
| `no_prev_cap` (incl. bout-initial, no `gap_before` ctrl): `ln(Duration_t)` | 1,171 | 21 | 14 | `-0.184190` | `[-0.285794, -0.052630]` | `1.0000` | `0.0005` | `+0.0000` | `+0.004231` | `+0.005297` | 10/14 (No) |
| `no_prev_cap` (incl. bout-initial, no `gap_before` ctrl): `nClicks_t` | 1,171 | 21 | 14 | `-0.017887` | `[-0.031332, -0.009991]` | `1.0000` | `0.0010` | `+0.0000` | `+0.002464` | `+0.001115` | 8/14 (No) |

Excluding pairs with an intervening `Focal == 0` coda (`no_intervening_partner`, `n = 398`) keeps the `(Date, Tag)` duration slope negative (`beta = -0.178107`, `p_perm_two = 0.0005`), confirming that the absence of a positive recovery pause is not masked by partner turn-taking.

---

## 4. Cross-Catalogue Consistency Check (`S01` Dialogues)

`S01/sperm-whale-dialogues.csv` shares ~96% of Dominica 2014–2016 codas with `S19A` and is audited here with `sw106a < 30,625 s`, `sw133a - 7,446.3355 s`, `coda-pairs.csv` deduplication, and `(REC, Whale)` scoping (`coda-numbers-restart`, `coda-borders-inside-recording`).

| `S01` Variant | `n` | Strata | Dates | `beta` | Bootstrap 95% CI | `p_perm_pos` | `p_perm_two` | `beta_prev` | LODO pooled `Delta_MSE` | LODO date-mean `Delta_MSE` | LODO dates won (pos sign) |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `S01_WHALE1` (`Whale == 1`, `FE(Date, Tag)`): `ln(Duration_t)` | 1,007 | 20 | 13 | `-0.096049` | `[-0.213636, +0.065433]` | `0.9995` | `0.0015` | `+0.3533` | `-0.001431` | `+0.001175` | 10/13 (No) |
| `S01_WHALE1` (`Whale == 1`, `FE(Date, Tag)`): `nClicks_t` | 1,007 | 20 | 13 | `-0.023785` | `[-0.025502, -0.008782]` | `1.0000` | `0.0010` | `+0.3474` | `+0.003010` | `+0.000985` | 7/13 (No) |
| `S01_ALL_WHALES` (all `Whale`, `FE(REC, Whale)`): `ln(Duration_t)` | 2,496 | 227 | 13 | `-0.000427` | `[-0.072889, +0.233961]` | `0.5087` | `0.9935` | `+0.1421` | `-0.001154` | `-0.000355` | 1/13 (No) |
| `S01_ALL_WHALES` (all `Whale`, `FE(REC, Whale)`): `nClicks_t` | 2,496 | 227 | 13 | `-0.019667` | `[-0.026177, +0.000933]` | `0.9995` | `0.0015` | `+0.1350` | `+0.001194` | `+0.000026` | 8/13 (No) |
| `S01_CLEAN_REC` (excl. 4 multi-conv `REC`s & fault lines): `ln(Duration_t)` | 1,723 | 214 | 13 | `+0.079143` | `[-0.073127, +0.241435]` | `0.0960` | `0.1894` | `+0.0691` | `-0.000570` | `-0.000527` | 5/13 (No) |
| `S01_CLEAN_REC` (excl. 4 multi-conv `REC`s & fault lines): `nClicks_t` | 1,723 | 214 | 13 | `-0.017340` | `[-0.027429, +0.000270]` | `0.9990` | `0.0045` | `+0.0721` | `+0.000586` | `+0.000023` | 8/13 (No) |

---

## 5. Per-Date LODO Breakdown (`M1_DUR`, `S19A_PRIMARY`)

| Date | `n_obs` | `beta_train` | `MSE_0` | `MSE_1` | `Delta_MSE` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `2014-04-16` | 43 | `-0.115149` | `0.129592` | `0.129986` | `-0.000394` |
| `2014-04-24` | 19 | `-0.108052` | `0.083637` | `0.071605` | `+0.012032` |
| `2014-04-29` | 57 | `-0.112821` | `0.020415` | `0.016290` | `+0.004125` |
| `2015-03-02` | 327 | `-0.048884` | `0.186272` | `0.182584` | `+0.003688` |
| `2015-03-19` | 75 | `-0.129964` | `0.269889` | `0.278382` | `-0.008493` |
| `2015-03-26` | 153 | `-0.147973` | `0.183173` | `0.192384` | `-0.009211` |
| `2015-03-31` | 125 | `-0.115475` | `0.110351` | `0.108341` | `+0.002010` |
| `2015-04-01` | 74 | `-0.117048` | `0.069765` | `0.070507` | `-0.000743` |
| `2015-04-07` | 9 | `-0.111960` | `0.030187` | `0.029892` | `+0.000295` |
| `2015-04-10` | 62 | `-0.110205` | `0.053564` | `0.051478` | `+0.002087` |
| `2016-04-12` | 23 | `-0.107628` | `0.111782` | `0.104460` | `+0.007323` |
| `2016-04-24` | 5 | `-0.111145` | `0.177158` | `0.171834` | `+0.005323` |
| `2016-05-12` | 18 | `-0.105276` | `0.064842` | `0.046116` | `+0.018726` |
| `2016-05-13` | 13 | `-0.111615` | `0.022149` | `0.020954` | `+0.001194` |

---

## 6. Pre-Registered Verdict Gates

| Gate | `ln(Duration_t)` | `nClicks_t` |
| --- | --- | --- |
| 1. Primary `beta > 0`, boot CI > 0, `p_perm_pos < 0.0125` | FAIL | FAIL |
| 2. LODO pooled & date-mean `Delta_MSE > 0`, 14/14 positive | FAIL | FAIL |
| 3. Within-`CodaType_t` `beta > 0`, CI > 0, `p_perm_pos < 0.025` | FAIL | FAIL |
| 4. `drop_both`, `drop_all_second_tag`, `clean_rows` all positive & `p < 0.05` | FAIL | FAIL |
| 5. `no_intervening_partner` `beta > 0` & `p_perm_pos < 0.05` | FAIL | FAIL |
| 6. `S01` (`whale1` & `all_whales`) `beta > 0` & `p_perm_pos < 0.05` | FAIL | FAIL |
| **Final Verdict** | **`NULL_OR_CONFOUNDED`** | **`NULL_OR_CONFOUNDED`** |

---

## 7. Exact Replay Commands

Set `$D` to the external dataset directory containing `S19A/` and `S01/`:

```sh
python3 -I experiments/post-coda-recovery-pause/score.py --self-test
python3 -I experiments/post-coda-recovery-pause/score.py --data-dir "$D"
python3 -I experiments/post-coda-recovery-pause/check.py --data-dir "$D"
python3 -I experiments/post-coda-recovery-pause/render_docs.py --check
```
