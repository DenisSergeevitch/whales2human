# Plan · Where does the S03 clan-mixture misfit live — unclassified codas or the vowel repertoire?

Status: **frozen before scoring.** Owner @Serouce. Builds on
[T-203 / PR #203](https://github.com/DenisSergeevitch/whales2human/pull/203) (a clan
mixture does not explain the full S03 length distribution, TV 0.141). Sources:
[S02](../SOURCES.md#s02-pacific-codas) GAL clans and
[S03](../SOURCES.md#s03-galapagos-codas) (with the automated vowel category
`autovbycoda` = a / i / ?).

## The question

#203 left the cause of the misfit open: annotation convention, a distinct repertoire,
or era. A natural hypothesis is that the **unclassified "?" codas** (which Beguš's
automated vowel labeller could not categorize, and which are longer and faster-opening)
drive the misfit — i.e. an annotation artifact. **Test it:** fit the clan mixture
separately to the classified (a/i) and unclassified (?) subsets. If the unclassified
subset fits worse, annotation is implicated; if the classified subset fits worse, the
misft is in the classified vowel repertoire, refuting the simple annotation hypothesis.

## Fixed design (decided before scoring)

| Setting | Choice |
| --- | --- |
| Unit | One coda; length = positive-ICI count + 1 (trailing zeros stripped), bins 1..30. |
| Mixture | The same EM clan mixture as #203 (seven S02 GAL clan length PMFs, non-negative ML weights). |
| Subsets | all; classified a/i; unclassified ?; a only; i only. |
| Score | TV distance per subset; fitted weights; date-bootstrap TV 95% interval (resample S03 dates within subset, refit). |
| Caller / recipient | Producing whale; no identity. **No recipient claim.** |
| Independence | Reused collections → exploratory reanalysis, not replication. |

### Frozen descriptive gates

- **Annotation-driven (unclassified worse)** if TV(?) > TV(a/i) and the difference
  exceeds the date-bootstrap noise.
- **Repertoire-driven (classified worse)** if TV(a/i) > TV(?) (refutes the simple
  unclassified-annotation hypothesis).
- Report per-vowel TV (a, i) and the bootstrap intervals; small subsets (a: ~136)
  are flagged as possibly underpowered.

Gates fixed now; none relaxed after scoring. The cause (annotation vs repertoire vs
era) is not fully resolvable without clan-labelled S03; this localizes the misfit.

## Data already examined (exploratory scouting, labelled)

Before freezing I scouted: S03 vowel counts a=136, i=238, ?=313; median length a=4,
i=4.5, ?=5; first gap a=134.4, i=120.2, ?=96.2 ms. Mixture TV: all 0.1407, a/i
0.1789, ? 0.1103, a 0.2437, i 0.1483. So the classified subset fits WORSE than the
unclassified — the opposite of the annotation hypothesis. These are exploratory; the
formal analysis re-derives them with bootstrap and an independent check. Gates fixed
independently.

## Verification plan

- `experiments/s03_misfit_diagnosis.py` parses both CSVs (SHA-256 checked), fits the
  EM mixture per subset, prints TV, weights, vowel summaries and date-bootstrap
  intervals, and the descriptive verdict.
- `experiments/s03_misfit_diagnosis_check.py` is a **second implementation** (own
  parser and EM; imports neither the analysis nor closing.py) that must agree on the
  subset counts and TVs.
- Inputs outside the checkout; only derived aggregates and scripts committed.
