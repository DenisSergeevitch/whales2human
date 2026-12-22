# Post hoc checks of T-1056, frozen before they are run

Written on 21 December 2026, after the scored run, which gave "supported": HR 0.437, encounter jackknife 0.230–0.832, rotation p_lower 0.002, O 20 against E_own 33.03. These checks try to break that result. They are post hoc and never change the frozen verdict. The criteria below are fixed before any of them is run.

## Rival 1: the censoring rule removes quick starts

A listener's silence is censored at the first unknown coda. If quick starts are more often unknown, the censoring takes events out of the cue window, for example when another whale's clicks fall inside a coda's IPI window. That would produce a shortage on its own.

- **A. Reliability by timing.** Take all codas in the 16 recordings that have a listener. Bin each by the time from the latest end of any other annotated row to its start: (0, 0.25], (0.25, 2], (2, 4], (4, 10] and over 10 s. Print the number of codas and the share without a reliable IPI in each bin.
  - *Counts against the result* if the unreliable share in (0.25, 2] is more than 1.5 times the share in (2, 10].
- **B1. Near unknowns as own.** Any coda with an IPI estimate, reliable or not, within 0.10 ms of the listener's centre counts as the listener's own coda. The remaining unknown codas still censor.
- **B2. All unknowns as own.** Every unknown coda counts as the listener's own coda. This is an extreme bound: it hands the listener codas that are surely other whales'.
- For B1 and B2, print the same primary block as the scored run: O, E_own, β, HR, encounter jackknife, rotation p_lower with 499 rotations, and events.
  - *Counts against the result* if B1 gives HR ≥ 0.90 or p_lower > 0.05.
  - B2 is reported only, as a bound.

## Rival 2: missing or merged annotations

Codas the annotators missed, or a quick reply annotated together with the coda before it, would remove quick starts from every timeline.

- **C. Unannotated click groups.**
  - **Detection.** In each of the 16 recordings, detect clicks as peaks of the 2–24 kHz envelope (±2 ms running maximum, picks at least 30 ms apart) above the 10th percentile of the annotated clicks' peak levels in that recording. Group picks with gaps ≤ 0.7 s. A candidate is a group of 3–15 picks, at most 3 s long, that does not touch any annotated row (±50 ms).
  - **Timing.** Bin each candidate's first pick by the time since the latest annotated end before it: (0, 0.25], (0.25, 2], (2, 4] and (4, 10] s. Print counts and the rate per second of exposure, where exposure is the time in each bin while no annotated row is running.
  - *Counts against the result* if (0.25, 2] holds at least 13 candidates, the deficit E_own − O, **and** its rate per second is at least 1.5 times that of (2, 4].
- **D. Possible merged rows.** Count annotated rows whose largest inter-click gap exceeds 1 s, or exceeds 3 times the row's median gap. Print them by recording, and say how many are own codas of a listener whose silence they end.
  - Reported only.

## Reading

- **Survives.** If no criterion counts against the result, it survives these two rivals in the forms tested here.
- **Weakened.** If any criterion counts against it, the page reports the result as weakened by that rival, and the frozen verdict is kept alongside.
- Either way the result stays exploratory with respect to these checks.
