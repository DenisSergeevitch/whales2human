# T-2980 · Apparent ODBA–click-level association in `S299R` is not supported once unreliable short/high-rate trains are removed

- **Verdict:** Frozen rule label `LOCOMOTOR_COUPLED_LEVEL` — **association is not supported once unreliable trains are removed** (Stage 3; zero listener claim; post hoc removal of `412` detector-unreliable trains under the [T-316](https://github.com/DenisSergeevitch/whales2human/pull/316) rule `ClickN <= 5` or `> 5/s` collapses `P1` from `-4.423 dB` to `-1.375 dB`, `6/11` neg, `p = 0.3037`, and `G1` to `-0.773 dB`, `4/9`, `p = 0.4336`; the source authors' rule `ClickN < 5` or `> 5/s` removes `396` trains and gives `P1 = -1.350 dB`, `p = 0.3330`, `G1 = -0.384 dB`, `p = 0.7188`)
- **PR:** [#2980](https://github.com/DenisSergeevitch/whales2human/pull/2980)
- **Frozen plan:** [`experiments/s299r-rc-odba-vs-click-level/plan.md`](../../experiments/s299r-rc-odba-vs-click-level/plan.md)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-odba-vs-click-level/score.py) · [`check.py`](../../experiments/s299r-rc-odba-vs-click-level/check.py) (pure Python stdlib, max diff `8.775e-13`)
- **Dataset:** `S299R` (`s299r_supplement.csv`, before first sonar, deduplicated unclipped `Focal == TRUE`, `ExposureType == BP`, `label == RC`, `zpeak0 < 187.9 dB`, `11` qualifying day-clusters, `2,214` trains — `744` of which follow a tag's first `NS` ship approach; SHA-256 verified at runtime; Isojunno et al. / 3S northern Norway DTAG archive cited in [`SOURCES.md`](../../SOURCES.md))

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* `Focal == TRUE` leaves out two whales, `sw17_182a` and `sw17_186a`, but the mark does not say whose clicks a train holds. With all 15 whales the frozen rule gives `INCONCLUSIVE` (−3.68 dB, p .047, limit .025). With two *other* whales left out in their place it keeps `LOCOMOTOR_COUPLED_LEVEL` in 1 of 20 copies. Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) the association is not supported on all 15 whales either (−0.69 dB, p .61) ([T-5512](../../experiments/norway-trains/README.md)).

## Plain-language summary

Does whole-train dynamic body acceleration (`odba_rms`) independently predict the **off-axis apparent level of the first click in each train (`zpeak0`, dB)** on pre-sonar unclipped (`zpeak0 < 187.9 dB`) regular click trains in `S299R`? Under the frozen unfiltered plan (`P1`, `11` day-clusters, `2,214` trains), higher `ln(odba_rms)` yields **`b_cluster = -4.423 dB`** (`9/11` negative, exact `p_cluster = 0.0215`, `p_shift = 0.0020`, 95% CI `[-7.185, -1.379] dB`), with similar slopes in `G1` (`>= 200 m`: `-4.171 dB`, `p = 0.0332`), `G3` (incl. clipped: `-4.091 dB`), and `G4` (all-`BP`: `-4.794 dB`), while fluke stroke rate (`G2`) is non-significant (`+19.903`, `p = 0.0811`). **However, post hoc review shows that this apparent negative association is carried by detector-unreliable trains:** applying the [T-316](https://github.com/DenisSergeevitch/whales2human/pull/316) rule (`ClickN <= 5` or `ClickN / duration > 5/s`) removes **`412` of the `2,214` `P1` trains** (leaving `1,802` trains; the `412` removed trains have median `zpeak0 = 157.4 dB` vs. `177.7 dB` and median `odba_rms = 2.58` vs. `1.39`), collapsing `P1` to **`-1.375 dB`** (`6/11` negative, `p = 0.3037`) and `G1` to **`-0.773 dB`** (`4/9` negative, `1,021` trains, `p = 0.4336`). Applying the source authors' rule (Isojunno et al. 2021, §2.3, §3.1: `ClickN < 5` or `ClickN / duration > 5/s`) removes **`396` of the `2,214` `P1` trains** (leaving `1,818`), collapsing `P1` to **`-1.350 dB`** (`6/11`, `p = 0.3330`) and `G1` to **`-0.384 dB`** (`3/9`, `1,031` trains, `p = 0.7188`). Thus, despite meeting the frozen rule label on unfiltered rows, the ODBA–click-level association is **not supported once unreliable trains are removed**.

## Observed results vs. guards

All rows are deduplicated on `(ind, sfromtot)` (keeping first), restricted to `Focal == TRUE`, `ExposureType == BP`, `label == RC`, and (except `G4`) cut strictly before each tag's first `CAS`/`HPS`/`MPS` sonar row.

| Spec | Model & cohort | Clusters | Trains | `b_cluster` | `p_cluster` | `p_shift` | Pos clusters | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (primary)** | Partial OLS on `ln(odba_rms)`, unclipped `< 187.9 dB`, before first sonar | 11 | 2,214 | `-4.423 dB` | `0.0215` | `0.0020` | `2/11` | `[-7.185, -1.379]` |
| **`G1` (deep >= 200 m)** | Partial OLS on `ln(odba_rms)`, unclipped, `depth_mean >= 200 m` | 10 | 1,320 | `-4.171 dB` | `0.0332` | `0.0020` | `2/10` | `[-7.741, -1.036]` |
| **`G2` (stroke rate)** | Partial OLS on `fluken / duration`, unclipped, before first sonar | 11 | 2,214 | `+19.903` | `0.0811` | `0.0020` | `7/11` | `[+1.774, +41.395]` |
| **`G3` (incl. clipped)** | Partial OLS on `ln(odba_rms)`, all `zpeak0` (incl. `>= 187.9 dB`) | 12 | 2,905 | `-4.091 dB` | `0.0181` | `0.0020` | `2/12` | `[-6.676, -1.428]` |
| **`G4` (all-`BP` unclipped)** | Partial OLS on `ln(odba_rms)`, unclipped, all `BP` rows | 12 | 3,729 | `-4.794 dB` | `0.0034` | `0.0020` | `1/12` | `[-6.829, -2.644]` |

### Post-Hoc Detection-Reliability Check (Added 2026-12-25 After Review)

*Chosen after seeing the frozen results above; reproducible via `python experiments/s299r-rc-odba-vs-click-level/posthoc_reliability.py --data-dir /path/to/s299r` (separate from frozen `score.py` / `check.py`, which cover only the unfiltered frozen result):*

- **`T-316` rule (`ClickN <= 5` or `ClickN / duration > 5/s`, [T-316](https://github.com/DenisSergeevitch/whales2human/pull/316)):** removes **`412` of the `2,214` `P1` trains** (median `zpeak0 = 157.4 dB` and `odba_rms = 2.58` vs. `177.7 dB` and `1.39` for the remaining `1,802` trains). Remaining trains give `P1 = -1.375 dB` (`11` clusters, `1,802` trains, `6/11` neg, `p = 0.3037`) and `G1` (`>= 200 m`) `= -0.773 dB` (`9` clusters, `1,021` trains, `4/9` neg, `p = 0.4336`).
- **Source authors' rule (Isojunno et al. 2021, §2.3, §3.1: `ClickN < 5` or `ClickN / duration > 5/s`):** removes **`396` of the `2,214` `P1` trains** (leaving `1,818`). Remaining trains give `P1 = -1.350 dB` (`11` clusters, `1,818` trains, `6/11` neg, `p = 0.3330`) and `G1` `= -0.384 dB` (`9` clusters, `1,031` trains, `3/9` neg, `p = 0.7188`).

## Strongest limitation & next decisive test

- **Strongest limitation:** First, the unfiltered frozen result is driven by detector-unreliable short/high-rate trains (`412` under the `T-316` rule `<= 5` clicks or `> 5/s`; `396` under the source authors' rule `< 5` clicks or `> 5/s`); removing them eliminates the association (`p = 0.30` / `0.33`). Second, `zpeak0` measures only the **off-axis apparent level of the first click** in each train, whereas `odba_rms` averages over the **entire train**; and a non-significant `G2` (`p = 0.0811`) cannot separate maneuvering from fluking.
- **Next decisive test:** Pre-register a test on reliable trains (`>= 5` clicks, `<= 5/s`) using click-by-click calibrated far-field levels paired with synchronous instantaneous ODBA at each click's timestamp.

## Reproduction

```bash
python experiments/s299r-rc-odba-vs-click-level/score.py --self-test
python experiments/s299r-rc-odba-vs-click-level/score.py --data-dir /path/to/s299r --json-out t2980.json
python experiments/s299r-rc-odba-vs-click-level/check.py --data-dir /path/to/s299r --score-json t2980.json
python experiments/s299r-rc-odba-vs-click-level/posthoc_reliability.py --data-dir /path/to/s299r
```
