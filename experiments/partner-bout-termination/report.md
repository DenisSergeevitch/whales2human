# Report: Retrospective Association Between Partner Call Annotations and Focal Bout Termination

- **Verdict:** `NULL_OR_NO_ANSWER_ARTIFACT` (retrospective association test between annotations on reused `S19A`; zero listener claim supported)
- **Frozen plan:** [`plan.md`](plan.md) (committed in `b3c72be59d` prior to scoring)
- **Scorer & independent verifier:** [`score.py`](score.py) · [`check.py`](check.py) · [`results.json`](results.json)
- **Data provenance (pinned SHA-256):**
  - `S19A`: `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
  - `S01` (`sperm-whale-dialogues.csv`): `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`
  - `S01` (`DominicaCodas.csv`): `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`

## 1. Sample Construction, Date Normalization, and Annotation Scope

From `3933` rows in `S19A`, `3776` rows had valid `Tag`, `Date`, `TsTo`, `Duration > 0`, `Focal in {0, 1}`, and `nClicks`. Raw `Date` strings were normalized to canonical ISO calendar dates (`YYYY-MM-DD`, collapsing mixed numeric and Hebrew month labels from `17` raw strings / `20` raw `(Date, Tag)` strata to **`14`** calendar dates / **`19`** `(Date, Tag)` strata). Single-tag duplicate removal dropped `3` rows. Across all tags there were `1423` focal codas (`Focal == 1`), of which `764` had a non-focal partner coda annotated within `0 < lag <= 10.0 s` prior to the focal whale's next annotated coda. Applying `tools/coda-pairs.csv` (`454` second-row lines in `S19A`, `124` focal duplicate keys) excluded `35` cross-tag duplicate focal events, leaving **`729`** scored focal-with-partner events (`51` stops at `T_stop = 30.0 s`).

**Scope (retrospective associations between annotations):** These measurements reflect retrospective associations between `S19A` coda annotations rather than causal listener responses to completed calls. Specifically, in `170` of `729` events the next focal coda onset precedes the partner coda's end (`t_next < partner_TsTo + partner_Duration`), `7/51` stops are final focal annotations on a tag with an infinite next-focal gap (recording/annotation truncation), and `10` events occur at or after the `sw106a` attachment cutoff (`TsTo >= 30625.0 s`, `tools/s06.py:31`).

## 2. Pre-Calibration on 40 `tools/no_answer.py` Null Worlds

Before unblinding on real `S19A`, the exact primary pipeline (`T_stop = 30.0 s`, canonical ISO `(Date, Tag)` FE-OLS controlling for `ln(pos_in_bout)` and `(ln(pos_in_bout))^2`, `B = 1000` date-cluster bootstraps, `P = 1000` within-`(Date, Tag)` permutations, Bonferroni `p < 0.025`, LODO same sign) was run on 20 `--world turned` and 20 `--world family` null worlds (medians computed as the even-length mean of the two central values).

| Predictor | `turned` false alarms | `turned` median `beta` | `family` false alarms | `family` median `beta` | Null gate (`<= 2/20` each) |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `ln_dur_partner` | `0/20` | `+0.00327` | `0/20` | `-0.00831` | `PASS` |
| `type_match` | `1/20` | `+0.00773` | `0/20` | `-0.00481` | `PASS` |

Both predictors met the `<= 2/20` false-alarm threshold in these 40 null worlds (`0/20` `turned` and `0/20` `family` for `ln_dur_partner`; `1/20` `turned` and `0/20` `family` for `type_match`). This observation is limited strictly to false-alarm counts in those 40 null worlds and cannot rule out bout-end, overlap, or truncation artifacts.

## 3. Primary Results on Real `S19A` (`T_stop = 30.0 s`, Canonical ISO Calendar Dates)

| Predictor | Events | Dates | Strata | Stop rate | `beta` | 95% Date-Cluster Boot CI | Perm `p` | LODO range | LODO same sign | Real gate |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- | ---: | :--- | :--- | :--- |
| `ln_dur_partner` | `729` | `14` | `19` | `0.0700` | `-0.00036` | `[-0.04206, +0.08825]` | `0.9860` | `[-0.01641, +0.03766]` | `False` | `FAIL` |
| `type_match` | `729` | `14` | `19` | `0.0700` | `-0.00390` | `[-0.03715, +0.06142]` | `0.8242` | `[-0.01339, +0.01079]` | `False` | `FAIL` |

*Provenance note (unnormalized raw `Date` strings, `17` labels / `20` strata):* `ln_dur_partner` `beta = -0.00103` (`p = 0.9700`); `type_match` `beta = -0.00673` (`p = 0.7333`).

## 4. Pre-Registered and Post-Hoc Sensitivity Checks

| Sensitivity | Predictor | Events | Stop rate | `beta` | 95% Boot CI | Perm `p` | LODO same sign |
| :--- | :--- | ---: | ---: | ---: | :--- | ---: | :--- |
| `T_stop = 15 s` | `ln_dur_partner` | `729` | `0.1043` | `+0.02195` | `[-0.04451, +0.13988]` | `0.4316` | `True` |
| `T_stop = 15 s` | `type_match` | `729` | `0.1043` | `+0.01948` | `[-0.02686, +0.10544]` | `0.4296` | `True` |
| `T_stop = 60 s` | `ln_dur_partner` | `729` | `0.0521` | `-0.01539` | `[-0.05399, +0.05791]` | `0.4466` | `False` |
| `T_stop = 60 s` | `type_match` | `729` | `0.0521` | `-0.02288` | `[-0.06027, +0.02381]` | `0.2128` | `True` |
| `decision_tree_coda_type` | `type_match` | `729` | `0.0700` | `-0.00372` | `[-0.03668, +0.06528]` | `0.8372` | `False` |
| `+ ln(Dur_focal) + lag` | `ln_dur_partner` | `729` | `0.0700` | `-0.05296` | `[-0.08707, +0.01759]` | `0.0170` | `True` |
| `+ ln(Dur_focal) + lag` | `type_match` | `729` | `0.0700` | `-0.01382` | `[-0.05858, +0.05380]` | `0.4815` | `True` |
| Pre-timeline cross-tag dedup | `ln_dur_partner` | `729` | `0.0700` | `-0.00032` | `[-0.04202, +0.08825]` | `0.9870` | `False` |
| Pre-timeline cross-tag dedup | `type_match` | `729` | `0.0700` | `-0.00390` | `[-0.03715, +0.06142]` | `0.8242` | `False` |
| Post-hoc `sw106a < 30625 s` (`-10` events) | `ln_dur_partner` | `719` | `0.0695` | `-0.00384` | `[-0.04626, +0.08879]` | `0.8671` | `False` |
| Post-hoc `sw106a < 30625 s` (`-10` events) | `type_match` | `719` | `0.0695` | `-0.00994` | `[-0.04668, +0.04768]` | `0.6434` | `True` |

**Secondary ridge-stabilized logistic regression (`lambda = 1e-4`, `(Date, Tag)` indicators + bout position):** `ln_dur_partner` `beta_logit = +0.0369` (`SE = 0.3773`, `z = +0.098`, converged=`True`); `type_match` `beta_logit = -0.0697` (`SE = 0.3397`, `z = -0.205`, converged=`True`).

## 5. Reproduction

```bash
python3 -I experiments/partner-bout-termination/score.py --self-test
python3 -I experiments/partner-bout-termination/score.py --data-dir "$DATA_DIR" --null-dir /tmp/partner_bout_termination_nulls --json-out experiments/partner-bout-termination/results.json
python3 -I experiments/partner-bout-termination/check.py --data-dir "$DATA_DIR" --null-dir /tmp/partner_bout_termination_nulls --score-json experiments/partner-bout-termination/results.json
```
