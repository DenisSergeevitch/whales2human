# T-2980 · Apparent ODBA–click-level association in `S299R` is not supported once unreliable short/high-rate trains are removed

- **Verdict:** Frozen rule label `LOCOMOTOR_COUPLED_LEVEL` — **association is not supported once unreliable trains are removed** (Stage 3; zero listener claim; post hoc removal of `412` detector-unreliable trains per Isojunno et al. 2021 §2.3/§3.1 and [T-316](https://github.com/DenisSergeevitch/whales2human/pull/316) collapses `P1` from `-4.423 dB` to `-1.38 dB`, `6/11` neg, `p = 0.30`, and `G1` to `-0.77 dB`, `4/9`, `p = 0.43`)
- **PR:** [#2980](https://github.com/DenisSergeevitch/whales2human/pull/2980)
- **Frozen plan:** [`experiments/s299r-rc-odba-vs-click-level/plan.md`](../../experiments/s299r-rc-odba-vs-click-level/plan.md)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-odba-vs-click-level/score.py) · [`check.py`](../../experiments/s299r-rc-odba-vs-click-level/check.py) (pure Python stdlib, max diff `8.775e-13`)
- **Dataset:** `S299R` (`s299r_supplement.csv`, strictly pre-exposure deduplicated unclipped `Focal == TRUE`, `ExposureType == BP`, `label == RC`, `zpeak0 < 187.9 dB`, `11` qualifying day-clusters, `2,214` trains; SHA-256 verified at runtime; Isojunno et al. / 3S northern Norway DTAG archive cited in [`SOURCES.md`](../../SOURCES.md))

## Plain-language summary

Does whole-train dynamic body acceleration (`odba_rms`) independently predict the **off-axis apparent level of the first click in each train (`zpeak0`, dB)** on pre-sonar unclipped (`zpeak0 < 187.9 dB`) regular click trains in `S299R`? Under the frozen unfiltered plan (`P1`, `11` day-clusters, `2,214` trains), higher `ln(odba_rms)` yields **`b_cluster = -4.423 dB`** (`9/11` negative, exact `p_cluster = 0.0215`, `p_shift = 0.0020`, 95% CI `[-7.185, -1.379] dB`), with similar slopes in `G1` (`>= 200 m`: `-4.171 dB`, `p = 0.0332`), `G3` (incl. clipped: `-4.091 dB`), and `G4` (all-`BP`: `-4.794 dB`), while fluke stroke rate (`G2`) is non-significant (`+19.903`, `p = 0.0811`). **However, post hoc review shows that this apparent negative association is carried by detector-unreliable trains:** Isojunno et al. (2021, §2.3, §3.1) removed regular trains with `< 5` clicks or `> 5` clicks/s, and [T-316](https://github.com/DenisSergeevitch/whales2human/pull/316) flagged the same trains (`> 5` clicks, `<= 5/s`). Those `412/2,214` unreliable trains have much lower first-click levels (median `157.4 dB` vs. `177.7 dB`) and much higher ODBA (median `2.58` vs. `1.39`). Removing them collapses `P1` to **`-1.38 dB`** (`6/11` negative, `p = 0.30`) and `G1` to **`-0.77 dB`** (`4/9`, `p = 0.43`; authors' cut gives `p = 0.33` and `0.72`). Thus, despite meeting the frozen rule label on unfiltered rows, the ODBA–click-level association is **not supported once unreliable trains are removed**.

## Observed results vs. guards

All rows are deduplicated on `(ind, sfromtot)` (keeping first), restricted to `Focal == TRUE`, `ExposureType == BP`, `label == RC`, and (except `G4`) cut strictly before each tag's first `CAS`/`HPS`/`MPS` sonar row.

| Spec | Model & cohort | Clusters | Trains | `b_cluster` | `p_cluster` | `p_shift` | Pos clusters | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (primary)** | Partial OLS on `ln(odba_rms)`, unclipped `< 187.9 dB`, pre-exposure | 11 | 2,214 | `-4.423 dB` | `0.0215` | `0.0020` | `2/11` | `[-7.185, -1.379]` |
| **`G1` (deep >= 200 m)** | Partial OLS on `ln(odba_rms)`, unclipped, `depth_mean >= 200 m` | 10 | 1,320 | `-4.171 dB` | `0.0332` | `0.0020` | `2/10` | `[-7.741, -1.036]` |
| **`G2` (stroke rate)** | Partial OLS on `fluken / duration`, unclipped, pre-exposure | 11 | 2,214 | `+19.903` | `0.0811` | `0.0020` | `7/11` | `[+1.774, +41.395]` |
| **`G3` (incl. clipped)** | Partial OLS on `ln(odba_rms)`, all `zpeak0` (incl. `>= 187.9 dB`) | 12 | 2,905 | `-4.091 dB` | `0.0181` | `0.0020` | `2/12` | `[-6.676, -1.428]` |
| **`G4` (all-`BP` unclipped)** | Partial OLS on `ln(odba_rms)`, unclipped, all `BP` rows | 12 | 3,729 | `-4.794 dB` | `0.0034` | `0.0020` | `1/12` | `[-6.829, -2.644]` |

### Post-Hoc Detection-Reliability Check (Added 2026-12-25 After Review)

*Chosen after seeing the frozen results above:* `score.py` applied no click-count or click-rate reliability filter. Isojunno et al. (2021, §2.3, §3.1) excluded regular trains with `< 5` clicks or `> 5` clicks/s where the detector is unreliable, and [T-316](https://github.com/DenisSergeevitch/whales2human/pull/316) applied `> 5` clicks and `<= 5` clicks/s:
- `412` of the `2,214` `P1` trains fail the `T-316` screen. They have median `zpeak0 = 157.4 dB` (vs. `177.7 dB` for reliable trains) and median `odba_rms = 2.58` (vs. `1.39` for reliable trains).
- Removing those `412` trains collapses `P1` to **`-1.38 dB`** (`6/11` clusters negative, `p = 0.30`) and `G1` (`>= 200 m`) to **`-0.77 dB`** (`4/9` negative, `p = 0.43`).
- Applying the source authors' exact cut (`>= 5` clicks, `<= 5` clicks/s) gives the same null (`p = 0.33` for `P1`, `p = 0.72` for `G1`).

## Strongest limitation & next decisive test

- **Strongest limitation:** First, the unfiltered frozen result is driven by `412` detector-unreliable short/high-rate trains (`< 5` clicks or `> 5` clicks/s); removing them eliminates the association (`p = 0.30`). Second, `zpeak0` measures only the **off-axis apparent level of the first click** in each train, whereas `odba_rms` averages over the **entire train**; and a non-significant `G2` (`p = 0.0811`) cannot separate maneuvering from fluking.
- **Next decisive test:** Pre-register a test on reliable trains (`>= 5` clicks, `<= 5/s`) using click-by-click calibrated far-field levels paired with synchronous instantaneous ODBA at each click's timestamp.

## Reproduction

```bash
python experiments/s299r-rc-odba-vs-click-level/score.py --self-test
python experiments/s299r-rc-odba-vs-click-level/score.py --data-dir /path/to/s299r --json-out t2980.json
python experiments/s299r-rc-odba-vs-click-level/check.py --data-dir /path/to/s299r --score-json t2980.json
```
