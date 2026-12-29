# T-4078 · Short-timescale lag-1 autocorrelation of click IPI in chronological focal-labeled (`Focal == 1`) S19A sequences (`13` days, `19` tags)

- **Verdict:** `SUPPORTED` (Stage 2; individual vocal acoustics; zero listener or social-call claim; reused recordings)
- **PR:** [#4078](https://github.com/DenisSergeevitch/whales2human/pull/4078)
- **Frozen plan:** [`experiments/s19a-coda-ipi-lag1-autocorr/plan.md`](../../experiments/s19a-coda-ipi-lag1-autocorr/plan.md) (committed in `8f5bfbad7` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s19a-coda-ipi-lag1-autocorr/score.py) · [`check.py`](../../experiments/s19a-coda-ipi-lag1-autocorr/check.py) (pure Python stdlib, max diff `1.110e-16`)
- **Datasets:** Reused `S19A` (`S19A.csv`, `Focal in {"1", "1.0"}`, `2–9 ms` valid `IPI` excluding `65535`, cross-tag duplicates within `(date, m)` at `<= 0.002 s` excluded on both copies; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant) with recording dates resolved via `S01` (`DominicaCodas.csv`, `encoding="utf-8-sig"`; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project).

## Plain-language summary

In chronological focal-labeled (`Focal == 1`) `S19A` focal coda sequences (`2–9 ms` valid `mean_IPI`, consecutive codas separated by `0 < gap <= 60 s`, `>= 10` pairs/tag), does click `IPI` exhibit positive lag-1 autocorrelation above the exact within-tag random-order permutation null (`2,000` permutations keeping pair indices)? Across `13` recording days (`19` tags, `1,180` observations), `P1` is **`+0.5567`** (`13/13` positive days, `p_day = 0.00050`, 95% CI `[+0.4244, +0.6751]`), with guards `G1` `+0.5887` (`p = 0.00050`), `G2` `+0.5710` (`p = 0.00050`), `G3` `+0.4605` (`p = 0.00050`), `G4` `+0.5343` (`p = 0.00050`), yielding **`SUPPORTED`** under the frozen `p_day < 0.01` rule.

## Observed results vs. pre-registered guards

| Spec | Days | Tags | Observations | `mean_stat` | `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All consecutive focal pairs (`0 < gap <= 60 s`), excess over within-tag permutation null) | 13 | 19 | 1,180 | `+0.5567` | `0.00050` | `13/13` | `[+0.4244, +0.6751]` |
| **`G1`** (Same coda type pairs only (`guy_coda_type_t == guy_coda_type_{t+1}`)) | 12 | 18 | 941 | `+0.5887` | `0.00050` | `12/12` | `[+0.4560, +0.7023]` |
| **`G2`** (Tighter gap (`0 < gap <= 15 s`)) | 13 | 19 | 1,116 | `+0.5710` | `0.00050` | `13/13` | `[+0.4388, +0.6860]` |
| **`G3`** (First-click `IPI1` only (`2–9 ms`)) | 13 | 19 | 1,167 | `+0.4605` | `0.00050` | `12/13` | `[+0.3114, +0.5969]` |
| **`G4`** (Linearly detrended within each tag (removing slow recording-level drift from both observed and permuted series)) | 13 | 19 | 1,180 | `+0.5343` | `0.00050` | `13/13` | `[+0.3938, +0.6572]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Even after linear detrending (`G4`), nonlinear head-orientation or depth drift over a tag deployment can induce consecutive-coda IPI similarity on `S19A` without reflecting vocal-tract control, and `S19A` covers Dominica tags only.
- **Next decisive test:** Test lag-1 click IPI persistence on calibrated on-axis array recordings while controlling for whale orientation and dive depth.



## Attachment-Screened Sensitivity (Post-Release `tools/s06.py` Cutoffs)

The frozen `1,180`-pair analysis uses `Focal == 1` rows as labeled in `S19A.csv`, which includes `25` rows after documented tag release (e.g., `S19A` line 3289 at `30,828.1134 s` on `sw106a`, after the `30,625 s` cutoff in `tools/s06.py` and `experiments/tag-off/README.md`). Note also that `Focal == 1` is a retrospective dataset label rather than independent proof of verified caller identity.

Excluding all `25` post-release focal rows (`1,301 -> 1,276` qualifying codas) leaves the positive within-tag lag-1 IPI persistence intact across all five specifications:

| Spec | Original (`n` pairs) | Original Excess | Original `p` | Screened (`n` pairs) | Screened Excess | Screened `p` | Pos Days |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `P1` | 1,180 | +0.5567 | 0.00050 | 1,157 | +0.5531 | 0.00050 | 13/13 |
| `G1` | 941 | +0.5887 | 0.00050 | 928 | +0.5622 | 0.00050 | 12/12 |
| `G2` | 1,116 | +0.5710 | 0.00050 | 1,095 | +0.5680 | 0.00050 | 13/13 |
| `G3` | 1,167 | +0.4605 | 0.00050 | 1,144 | +0.4581 | 0.00050 | 12/13 |
| `G4` | 1,180 | +0.5343 | 0.00050 | 1,157 | +0.5197 | 0.00050 | 13/13 |

## Reproduction

```bash
python3 -I experiments/s19a-coda-ipi-lag1-autocorr/score.py --self-test
python3 -I experiments/s19a-coda-ipi-lag1-autocorr/score.py --data-dir "$D" --json-out "$D/t4078.json"
python3 -I experiments/s19a-coda-ipi-lag1-autocorr/check.py --data-dir "$D" --score-json "$D/t4078.json"
```
