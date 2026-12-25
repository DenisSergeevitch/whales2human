# T-2980 · Higher dynamic body acceleration (ODBA) predicts lower tag-recorded click levels in baseline regular click trains (`S299R`)

- **Verdict:** `LOCOMOTOR_COUPLED_LEVEL` (Stage 3; zero listener claim)
- **PR:** [#2980](https://github.com/DenisSergeevitch/whales2human/pull/2980)
- **Frozen plan:** [`experiments/s299r-rc-odba-vs-click-level/plan.md`](../../experiments/s299r-rc-odba-vs-click-level/plan.md)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-odba-vs-click-level/score.py) · [`check.py`](../../experiments/s299r-rc-odba-vs-click-level/check.py) (pure Python stdlib, max diff `8.775e-13`)
- **Dataset:** `S299R` (`s299r_supplement.csv`, strictly pre-exposure deduplicated unclipped `Focal == TRUE`, `ExposureType == BP`, `label == RC`, `zpeak0 < 187.9 dB`, `11` qualifying day-clusters, `2,214` trains; SHA-256 verified at runtime; Isojunno et al. / 3S northern Norway DTAG archive cited in [`SOURCES.md`](../../SOURCES.md))

## Plain-language summary

When a sperm whale accelerates or maneuvers harder (higher dynamic body acceleration, `odba_rms`), do its regular search clicks get louder or softer on the whale-borne tag (`zpeak0`, dB)? Across `11` strictly pre-exposure baseline day-clusters (`2,214` unclipped `RC` trains) in `S299R`, after controlling for depth (`depth_km`), vertical speed (`vspeed_mean`), body pitch (`pitch_mean`), and click pace (`ln(ICI_med)`), higher `ln(odba_rms)` strongly predicts **lower** tag-recorded click levels: **`b_cluster = -4.423 dB`** per unit `ln(odba_rms)` (`9/11` clusters negative, exact `2^11` `p_cluster = 0.0215`, `500`-shift `p_shift = 0.0020`, 95% cluster-bootstrap CI `[-7.185, -1.379] dB`). The negative slope persists in deep foraging (`depth_mean >= 200 m`, `G1`: `-4.171 dB`, `p_cluster = 0.0332`), when clipped rows are included (`G3`: `-4.091 dB`, `p_cluster = 0.0181`), and across all unclipped `BP` rows (`G4`: `-4.794 dB`, `11/12` negative, `p_cluster = 0.0034`). Crucially, replacing `ln(odba_rms)` with fluke stroke rate (`fluken / duration`, `G2`) yields a non-significant **positive** trend (`+19.903 dB/(stroke/s)`, `7/11` positive, `p_cluster = 0.0811`), showing that the click-level drop is specific to high-amplitude ODBA maneuvering rather than steady fluking cadence.

## Observed results vs. guards

All rows are deduplicated on `(ind, sfromtot)` (keeping first), restricted to `Focal == TRUE`, `ExposureType == BP`, `label == RC`, and (except `G4`) cut strictly before each tag's first `CAS`/`HPS`/`MPS` sonar row.

| Spec | Model & cohort | Clusters | Trains | `b_cluster` | `p_cluster` | `p_shift` | Pos clusters | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (primary)** | Partial OLS on `ln(odba_rms)`, unclipped `< 187.9 dB`, pre-exposure | 11 | 2,214 | `-4.423 dB` | `0.0215` | `0.0020` | `2/11` | `[-7.185, -1.379]` |
| **`G1` (deep >= 200 m)** | Partial OLS on `ln(odba_rms)`, unclipped, `depth_mean >= 200 m` | 10 | 1,320 | `-4.171 dB` | `0.0332` | `0.0020` | `2/10` | `[-7.741, -1.036]` |
| **`G2` (stroke rate)** | Partial OLS on `fluken / duration`, unclipped, pre-exposure | 11 | 2,214 | `+19.903` | `0.0811` | `0.0020` | `7/11` | `[+1.774, +41.395]` |
| **`G3` (incl. clipped)** | Partial OLS on `ln(odba_rms)`, all `zpeak0` (incl. `>= 187.9 dB`) | 12 | 2,905 | `-4.091 dB` | `0.0181` | `0.0020` | `2/12` | `[-6.676, -1.428]` |
| **`G4` (all-`BP` unclipped)** | Partial OLS on `ln(odba_rms)`, unclipped, all `BP` rows | 12 | 3,729 | `-4.794 dB` | `0.0034` | `0.0020` | `1/12` | `[-6.829, -2.644]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `zpeak0` is a whale-borne tag received level rather than a calibrated far-field on-axis source level; high `odba_rms` during sharp body turns, prey-pursuit rolling, or tag-position shifts could attenuate the backward-propagating click path to the suction-cup hydrophone without necessarily lowering forward on-axis source level, and `G2` (`fluken / duration`) does not share the negative sign.
- **Next decisive test:** Separate genuine source-level reduction during prey-approach maneuvering from tag-orientation attenuation by testing whether `zpeak0` drops with `odba_rms` specifically before buzz transitions (`nextLabel == 'BUZZ'`) vs. non-buzz trains, or by measuring on-axis source levels on an external multi-hydrophone array.

## Reproduction

```bash
python experiments/s299r-rc-odba-vs-click-level/score.py --self-test
python experiments/s299r-rc-odba-vs-click-level/score.py --data-dir /path/to/s299r --json-out t2980.json
python experiments/s299r-rc-odba-vs-click-level/check.py --data-dir /path/to/s299r --score-json t2980.json
```
