# T-2963 · Does Regular Search-Click Level Scale with Click Interval Beyond 3D Kinematics? (`S299R`)

- **PR:** [#2963](https://github.com/DenisSergeevitch/whales2human/pull/2963) (`@kviz781`)
- **Stage:** Stage 3 (single-whale echolocation range-compensation coupling on Norway baseline tags; zero listener claim)
- **Frozen plan:** [`experiments/s299r-rc-source-level-vs-pace/plan.md`](../../experiments/s299r-rc-source-level-vs-pace/plan.md) (committed and pushed at `0a5004dd6` before scoring)
- **Verdict:** **`INCONCLUSIVE`** — on pre-sonar, unclipped (`zpeak0 < 187.9 dB`) regular search trains (`P1`, `11` day-clusters, `12` tags, `2,214` trains), the **off-axis apparent level of the first click in each train (`zpeak0`)** scales positively with click interval beyond 3D kinematics (**`b_bar = +3.5568 dB per ln-unit ICI`**, `10/11` clusters positive, exact `p_cluster = 0.0059`, `p_shift = 0.0020`, `95% CI [+1.4702, +5.8417]`), and passes `G2` bivariate (`+5.1850 dB`, `11/11`, `p_cl = 0.0010`), `G3` including clipped rows (`+4.5519 dB`, `10/12`, `p_cl = 0.0049`), and `G4` all-`BP` (`+3.1007 dB`, `9/12`, `p_cl = 0.0137`). However, the frozen deep-foraging guard **`G1` (`depth_mean >= 200 m`, `10` clusters, `1,320` trains)** yields `+3.1401 dB` (`p_shift = 0.0020`, `7/10` positive, `p_cluster = 0.0801 > 0.025`), and the two field years differ sharply (`+0.72 dB` in 2016 vs. `+6.96 dB` in 2017 for `P1`; `-0.12 dB` in 2016 vs. `+8.03 dB` in 2017 for `G1`), leaving the overall frozen verdict **`INCONCLUSIVE`**.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) the frozen rule gives `LEVEL_PACE_COUPLED`: `G1` reaches p .012 in place of .080, limit .025. In 20 copies that lack as many trains drawn by lot it does so once, and in 20 more that keep the doubtful ones never. So the fragments hide the coupling, as section 3 found. The program also keeps only rows with `Focal == TRUE`, which this page does not say. With the two whales that this leaves out the word stays `INCONCLUSIVE` ([T-5512](../../experiments/norway-trains/README.md)).

## 1. Motivation, Prior Work, and What Was Measured

Isojunno et al. (2021, §3.3) already modelled click apparent level on this `S299R` dataset, showing that adding an interval-based range term raised model `R^2` from `8.6%` to `24.7%`. Note that `zpeak0` is the **off-axis apparent level of only the first click in each train** (recorded at the whale-borne DTAG, not a far-field on-axis source level), whereas `ICI_med` is the median inter-click interval across the train. Here we tested whether `zpeak0` scales positively with `ln(ICI_med)` within day-clusters on pre-sonar, unclipped (`zpeak0 < 187.9 dB`) Norwegian `S299R` regular search trains after controlling for `depth_km`, `vspeed_mean`, `pitch_mean`, and `odba_rms`.

## 2. Dataset, Hygiene, and Verification

- **Source:** Pinned `S299R` `s299r_supplement.csv` (`SHA-256 6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, never committed).
- **Hygiene:** Deduplicated exact `(ind, sfromtot)` pairs (first kept); each tag cut strictly before its first `CAS`/`HPS`/`MPS` sonar row (`sfromtot < t_sonar`); excluded DTAG saturation/clipping (`zpeak0 >= 187.9 dB`) in `P1`, `G1`, `G2`, and `G4` (and retained clipped rows in `G3`).
- **Self-test & independent verification:**
  - `score.py --self-test`: AR(1) null gave `b_bar = +0.1566` (`p_cl = 0.8193`, `p_sh = 0.7413`); planted `+5.0 dB / ln-ICI` recovered `+5.6187` (`p_cl = 0.0000`, `p_sh = 0.0050`).
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 5 cohorts and exact `p_cluster` values to `max abs diff = 1.479e-13 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

| Cohort / Guard | Clusters / Tags / Trains | `b_bar` (`dB / ln-ICI`) | Pos / Total | Exact `p_cluster` | `p_shift` | 95% Cluster Bootstrap CI |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **`P1` pre-sonar unclipped partial** | **11 / 12 / 2,214** | **`+3.5568`** | **10 / 11** | **`0.0059`** | **`0.0020`** | **`[+1.4702, +5.8417]`** |
| `G1` `depth_mean >= 200 m` unclipped | 10 / 11 / 1,320 | `+3.1401` | 7 / 10 | `0.0801` | `0.0020` | `[+0.5059, +6.1885]` |
| `G2` bivariate (no kinematics) | 11 / 12 / 2,214 | `+5.1850` | 11 / 11 | `0.0010` | `0.0020` | `[+3.4869, +6.9584]` |
| `G3` incl. clipped rows (`>= 187.9 dB`) | 12 / 13 / 2,905 | `+4.5519` | 10 / 12 | `0.0049` | `0.0020` | `[+1.9468, +7.5762]` |
| `G4` all-`BP` unclipped | 12 / 13 / 3,729 | `+3.1007` | 9 / 12 | `0.0137` | `0.0020` | `[+0.9380, +5.6572]` |

### Per-Cluster and Year Breakdown (`2016` vs. `2017`)

The two field seasons behave very differently: in **`2016`** (six clusters), the mean `P1` slope is **`+0.72 dB`** (`G1`: **`-0.12 dB`**), whereas in **`2017`** (five clusters in `P1`, four in `G1`), the mean `P1` slope is **`+6.96 dB`** (`G1`: **`+8.03 dB`**).

| Day-Cluster | Year | `P1` Partial (`dB / ln-ICI`) | `G1` `>= 200 m` (`dB / ln-ICI`) | `G2` Bivariate |
| --- | ---: | ---: | ---: | ---: |
| `sw16_126` | 2016 | `+0.9155` | `+0.7777` | `+2.0368` |
| `sw16_130` | 2016 | `+3.2091` | `+0.5210` | `+7.0847` |
| `sw16_131` | 2016 | `-0.5896` | `-0.5102` | `+1.2606` |
| `sw16_134` | 2016 | `+0.0688` | `-0.9501` | `+1.9462` |
| `sw16_135` | 2016 | `+0.1837` | `-1.3788` | `+2.1414` |
| `sw16_136` | 2016 | `+0.5493` | `+0.8183` | `+3.9392` |
| **2016 mean** | **2016** | **`+0.7228`** | **`-0.1203`** | **`+3.0682`** |
| `sw17_180` | 2017 | `+3.3032` | — | `+8.6650` |
| `sw17_184` | 2017 | `+4.2056` | `+4.3649` | `+6.1856` |
| `sw17_186` | 2017 | `+12.0064` | `+12.6255` | `+9.2284` |
| `sw17_188` | 2017 | `+5.9811` | `+5.3081` | `+4.8711` |
| `sw17_191` | 2017 | `+9.2915` | `+9.8244` | `+9.6761` |
| **2017 mean** | **2017** | **`+6.9576`** | **`+8.0307`** | **`+7.7252`** |

### Post-Hoc Check on Unreliable Trains (Added 2026-12-25 After Review)

*Chosen after seeing the frozen results above:* Isojunno et al. (2021, §2.3, §3.1) removed regular trains with fewer than `5` detected clicks or more than `5` clicks per second, where the detector is unreliable, and [T-316](https://github.com/DenisSergeevitch/whales2human/pull/316) reported the same issue on `main`. Applying the `T-316` screen (`> 5` clicks, `<= 5/s`) removes **`412` of the `2,214` `P1` trains** (whose median `zpeak0` is `157.4 dB` vs. `177.7 dB` for the remaining trains). With those unreliable trains removed, **`P1` rises to `+4.06 dB` (`11/11` clusters positive)** and **`G1` rises to `+4.00 dB` (`8/9` clusters positive, `p = 0.012`)**. The frozen verdict remains **`INCONCLUSIVE`** per the pre-registered plan.

## 4. Interpretation and Next Evidence Needed

1. **Year-split lead, frozen `INCONCLUSIVE` (zero listener claim):** Across `10/11` pre-sonar day-clusters, slower regular search clicking is associated with higher off-axis first-click apparent level (`zpeak0`, `+3.56 dB / ln-ICI` in `P1`, consistent with Isojunno et al. 2021 §3.3), and excluding `412` unreliable short/high-rate trains (`T-316` check) strengthens `P1` to `+4.06 dB` (`11/11`) and `G1` to `+4.00 dB` (`8/9`, `p = 0.012`). However, the effect is concentrated heavily in `2017` (`+6.96 dB` `P1`, `+8.03 dB` `G1`) and near zero in `2016` (`+0.72 dB` `P1`, `-0.12 dB` `G1`), so the frozen verdict stays `INCONCLUSIVE`.
2. **Next evidence needed:** Replicate on `>= 20` independent non-clipped deep-foraging deployments outside Norway (filtering unreliable short/high-rate trains a priori and pairing calibrated click levels with seafloor altitude) to test whether the coupling generalizes beyond the 2017 Norway season.
