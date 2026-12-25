# T-2982 · Longer regular click trains precede slightly longer non-buzz search pauses in all 12 baseline day-clusters (`S299R`, just below frozen 0.08 threshold)

- **Verdict:** `INCONCLUSIVE` (Stage 3; zero listener claim — statistically universal across `12/12` clusters at `p_cluster = 0.0005`, `p_shift = 0.0020`, but `b_cluster = +0.0799` misses the frozen `>= 0.08` magnitude gate by `0.00009`)
- **PR:** [#2982](https://github.com/DenisSergeevitch/whales2human/pull/2982)
- **Frozen plan:** [`experiments/s299r-rc-dur-vs-nonbuzz-pause/plan.md`](../../experiments/s299r-rc-dur-vs-nonbuzz-pause/plan.md)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-dur-vs-nonbuzz-pause/score.py) · [`check.py`](../../experiments/s299r-rc-dur-vs-nonbuzz-pause/check.py) (pure Python stdlib, max diff `2.907e-15`)
- **Dataset:** `S299R` (`s299r_supplement.csv`, strictly pre-exposure deduplicated baseline `Focal == TRUE`, `ExposureType == BP`, `label == RC`, `nextLabel == RC`, `0 < pausedur <= 60.0 s`, `12` day-clusters, `1,957` trains; SHA-256 verified at runtime; Isojunno et al. / 3S northern Norway DTAG archive cited in [`SOURCES.md`](../../SOURCES.md))

## Plain-language summary

Unlike post-buzz silences (`T-2981`, null), regular search-click trains (`RC -> RC`, with in-dive pauses `<= 60 s`) show a remarkably consistent, small positive coupling between bout duration and subsequent pause duration across every single baseline day-cluster in `S299R`. Controlling for depth (`depth_km`), vertical speed (`vspeed_mean`), body pitch (`pitch_mean`), and dynamic body acceleration (`odba_rms`), the equal-cluster elasticity is **`b_cluster = +0.0799`** (`12/12` day-clusters positive, exact `2^12` `p_cluster = 0.0005`, `500`-shift `p_shift = 0.0020`, 95% cluster-bootstrap CI `[+0.0569, +0.1044]`), meaning a doubling of click-train duration predicts a `+5.7%` longer silent pause. The same positive sign holds in `9/9` deep foraging clusters (`depth_last >= 200 m`, `G1`: `+0.0777`, `p_cluster = 0.0039`), in `11/12` clusters when replacing duration with click count `ln(ClickN)` (`G2`: `+0.0591`, `p_cluster = 0.0010`), and in `12/12` clusters across all-`BP` rows (`G3`: `+0.0773`, `p_cluster = 0.0005`). Because `+0.079908` falls `0.000092` below the pre-registered `0.08` effect-size threshold, the frozen verdict is strictly **`INCONCLUSIVE`** rather than `RC_DUR_COUPLED_PAUSE`.

## Observed results vs. guards

All rows are deduplicated on `(ind, sfromtot)` (keeping first), restricted to `Focal == TRUE`, `ExposureType == BP`, `label == RC`, `nextLabel == RC`, `0 < pausedur <= 60.0 s`, and (except `G3`) cut strictly before each tag's first `CAS`/`HPS`/`MPS` sonar row.

| Spec | Model & cohort | Clusters | Trains | `b_cluster` | `p_cluster` | `p_shift` | Pos clusters | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (primary)** | Partial OLS on `ln(duration)` (given depth, vspeed, pitch, ODBA) | 12 | 1,957 | `+0.0799` | `0.0005` | `0.0020` | `12/12` | `[+0.0569, +0.1044]` |
| **`G1` (deep >= 200 m)** | Partial OLS on `ln(duration)`, `depth_last >= 200 m` | 9 | 1,127 | `+0.0777` | `0.0039` | `0.0020` | `9/9` | `[+0.0554, +0.1017]` |
| **`G2` (`ln(ClickN)`)** | Partial OLS on `ln(ClickN)` replacing `ln(duration)` | 12 | 1,878 | `+0.0591` | `0.0010` | `0.0020` | `11/12` | `[+0.0359, +0.0843]` |
| **`G3` (all-`BP`)** | Partial OLS on `ln(duration)`, all deduplicated `BP` rows | 12 | 3,282 | `+0.0773` | `0.0005` | `0.0020` | `12/12` | `[+0.0583, +0.0996]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** The effect size is modest (`+0.08` elasticity, just below the frozen `0.08` bar) and is measured in one high-latitude male-dominated region (northern Norway, `S299R`); furthermore, `RC -> RC` pause durations depend on the annotator's minimum pause cutoff defining separate `RC` bouts.
- **Next decisive test:** Replicate the exact `RC` bout-length vs. pause-length elasticity (`ln(pause) ~ ln(bout_dur)`) directly from raw click timestamps in `S429C` across all 7 global regions under multiple fixed pause thresholds (`> 3 s`, `> 5 s`, `> 10 s`) to test whether pneumatic air-recycling recovery scales universally with bout length.

## Reproduction

```bash
python experiments/s299r-rc-dur-vs-nonbuzz-pause/score.py --self-test
python experiments/s299r-rc-dur-vs-nonbuzz-pause/score.py --data-dir /path/to/s299r --json-out t2982.json
python experiments/s299r-rc-dur-vs-nonbuzz-pause/check.py --data-dir /path/to/s299r --score-json t2982.json
```
