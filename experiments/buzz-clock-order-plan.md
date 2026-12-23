# T-95 · Was the earlier buzz over when the forecast was issued?

@aumkara · 2026-12-20 · exploratory chronology check before selecting
cases. Parent [shared foraging](../theories/failed/shared-foraging.md).
An audit of eligibility only. The agent has read the four reports and
selection code, the [#148 clock comparison](https://github.com/Waland2/whales2human/blob/ab7287907f9caadc40b7b5cbaecb8e9687e6e2b1/theories/failed/buzz-strokes.md#why-the-clock-matters),
and corrections to #101, #121 and #123. It has seen published totals
and examples. Only file names, hashes and headers of the original
archive were checked locally. No new biological observations.

## Frozen revisions

| Study | Target | Decision | 2017-07-01 / 2017-07-05 scored |
| --- | --- | --- | ---: |
| [#119](https://github.com/ildarshidullin-png/whales2human/blob/8887e3012578096a57d7defc939191bed4618267/experiments/buzz_peaks.py) | pitch variability | B start | 81 / 128 |
| [#127](https://github.com/ormeilu/whales2human/blob/1cf4e3d45ebdb714b52c82678a24ef795624d9fd/experiments/search_time.py) | next start after B | B **end** | 58 / 84 |
| [#150](https://github.com/SeiOkami/whales2human/blob/d3df90348020728aee4263f8682819a064051567/experiments/peak_position.py) | peak position | B start | 41 / 17 |
| [#153](https://github.com/alex-karo/whales2human/blob/beca0b1143abf8e5f753b277d8d287063c0cf0fd/experiments/buzz_pause.py) | short pause | B start | 60 / 71 |

1. Reconstruct the primary scored links on the attachment clocks,
   including previous series, quality, sensor, experiment and follow-up
   rules as applicable. Use [Isojunno & Miller (2018)](https://doi.org/10.3389/fevo.2018.00200)
   Data Sheet 1, SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`,
   btab and ltab only. Keep both directions of 182a/b and 186a/b
   together through midnight. No training data, inferred arrival
   times, other animals, unscored targets, model fits or retuning.
   Withhold comparisons for any set whose published size fails to match;
   investigate and document differences first.
2. Freeze **each original A/B link**. Change the elapsed-time origin
   relative to attachment for 182a, 182b, 186a and 186b by −282, 0,
   0 and +5 seconds respectively, as reported by #148. These are
   hypotheses about recording origins. The rival is that the elapsed
   times really are relative to attachment for these data. Show both.
   Do not shift the published clock-time exclusions along with the tags.
3. Count A ends **strictly after the decision**, including those
   starting after it. Separately count departures from the specified
   inclusive 30–600 s lead to B onset, distinguishing ends after
   onset, leads 0 to <30 s, and leads >600 s. For #127 a breach of
   the onset rule can still precede the actual prediction. A single
   future end contradicts availability of the completed A record for
   that link under that clock. Show unambiguous examples, both dates,
   directions, and a ±15 s relative error check on order. Expect more
   changes on day 182; a null on both days would retire the concern
   for these links. Count repeated pairs and recipient events once in
   cross-paper totals. Do not equate forecasts with independent events.
4. As a sensitivity, rebuild the eligible sets after shifting the tag
   origins, allowing donor replacement under the original rules.
   Count retained, changed, lost and gained B links. Check primary
   order directly from original decimal time fields in a separate
   calculation. Keep only a replay and derived evidence in the repo.
   No claim about revised losses, propagation, hearing or intent.
