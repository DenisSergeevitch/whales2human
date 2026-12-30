# How to reproduce the scores

29 December 2026 · @yes-i-like-pina-coladas with OpenAI Codex. These details document the [original implementation](https://github.com/yes-i-like-pina-coladas/whales2human/tree/f45817c79b919ea91c478999d78fb08988d5e9ce/experiments/arrival-overlap) after scoring. The [plan](plan.md) is unchanged. The [independent recount by @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/3319#pullrequestreview-6544898151) recovered the placement counts and identified ambiguities in the text.

## Which marks count?

Round each S19A gap separately to integer microseconds. Reject the row if any required gap is missing or rounds to zero or less. Two calls on different tags on the same date that both claim the wearer, have equal click counts and agree within 2 ms on every gap are disputed. Exclude both from reciprocal pairs and primary forecasts. Keep them for clock calibration.

Pool the clicks strictly inside opposite gaps across both directions. Each eligible click has one vote. Divide the sum of midpoint scores by the total number of votes, returning zero if empty. Repeat for every allowed displacement, including zero. The reviewer found 54/441 instead of 56/441 when averaging the two directions separately first.

## How were the forecasts fitted?

* **Starts.** Use the columns below directly, without centring or standardising. Fit on all training clocks with the summed logistic loss plus half the sum of squared slopes. Leave the intercept free. Use one indicator per half-second of age starting at 1 s, with ages from 7.5 s in the last bin. Cap B’s previous start interval at 10 s (also the default), divide by 10 s and separately flag agreement with age within 0.5 s.
* Count B starts in (t−8 s, t] and A starts in (t−8 s, t−0.8 s], capping each at five without rescaling. For each role separately count clicks aged [0, 0.2), [0.2, 0.8) and [0.8, 2) seconds. Cap each at ten and divide by five. Include a flag for any A click in the middle window. The opening model adds a flag for any A start in that window. Flags are 0 or 1. Average the reduction in log loss within date, then across dates, and multiply by 1,000.
* The movement check uses depth in metres divided by 100 and clipped to [−1, 5], backward depth changes over 2 and 10 s divided by their respective durations, and pitch as recorded, all at t−1 s. Use four zeros and a missing flag if unavailable.
* **Return interval.** Use seconds for the previous B period (capped at ten), both opening gaps, durations, signed A minus B start lag and overlap. Include the two recent start counts and two click counts. Only the response interval is logged. The added predictor is the observed placement score minus its displacement mean.
* **Next click.** Predict the log ratio of the next B gap to the last. Use three indicators for B click number, three log B gaps in seconds (pad on the left with the first), log latest A gap in seconds, A prefix count capped at five, log previous B call’s corresponding gap in seconds (fallback to the last B gap), a missing flag and a flag for passing half an A period. Add sine and cosine of phase now and one last B gap ahead. Use the percentage reduction in date-averaged absolute log error relative to the model without those four columns.
* Both interval regressions centre every predictor including indicators on its training mean and divide by its training population standard deviation. Substitute divisor one at or below 1e−9 for returns or 1e−10 for next clicks. Centre the target without scaling, solve ridge with 10 added to the diagonal of the unnormalised cross-product, then add back the training response mean.
* **Rotation check.** This uses the separate absolute-error correction in [substitute.py](substitute.py). Initialise NumPy default_rng(22014) once per exclusion width. Process later dates before May. Within each panel group by date and B position first, then also by capped A position. Preserve input order and group insertion order. For each grouping draw 9,999 permutations before drawing 9,999 cyclic offsets per group, including zero. Count losses at most the observed loss plus 1e−12 and add one to numerator and denominator. Changing draw order can change a simulated tail.

With the published inputs and 2 ms exclusion, the rerun gave opening gains of +0.79637 and +0.36048 nats per 1,000 clocks, phase gains of +0.7296% and −0.3746%, and rotation tails of 0.0808 and 0.0565 (later, May). The reviewer’s alternative fits and draws also failed the joint criteria.

## Replaying the row sensitivity

Use the original inputs and environment in the [replay guide](README.md#replay). Set R to the directory containing [mend.py and rows.csv from @sergey-nechaev’s #4592](https://github.com/DenisSergeevitch/whales2human/tree/9e9b5eaf65ec86cfd3a466a3d534e61078825874/experiments/s19a-rows) at the linked revision. Generate the variant privately with the default settings. The original source stays intact. Only S19A, S06 and S04 are needed.

```sh
O=$(mktemp -d)
python3 "$R/mend.py" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$O/fixed.csv"
python3 experiments/arrival-overlap/sensitivity.py "$D" "$O/fixed.csv"
```

The audit lists 76 rows with repeated clicks or possible joins. The script rewrites 77 rows and appends 27 split parts. Its extra edit on line 3608 changes the type and fields ICI40 and IPI40, all unused for this five-click call. Splitting calls is a modelling choice. Recompute disputed identities and pair eligibility on each version.

Within each pair, count a position as a hit when strictly fewer than 10% of permitted positions beat it by more than 1e−10. For each pair take the fraction of positions that qualify. Sum those probabilities for the expected count and convolve the individual Bernoulli distributions for the probability of at least the observed count under independent uniform shifts.

| Input | Training | Later | May | Total | Expected | Independent tail |
| --- | --- | --- | --- | --- | --- | --- |
| Published | 40/325 | 9/49 | 7/67 | 56/441 | 46.0529 | 0.073246 |
| #4592 variant | 42/326 | 9/49 | 7/67 | 58/442 | 46.1479 | 0.041815 |

Equal-date gains changed from +0.014611 to +0.020223 in training and +0.065687 to +0.065674 later. May stayed at +0.004862. The rank statistic and the repair comparison were chosen after scoring. Pairs share dates and one call is reused. These tails describe a hypothetical independent model only. The original prediction still fails in training and May.
