# T-803 · Which earlier click better predicts the fine structure of the third?

The second click gave a better estimate than the first on both May dates.
After removing overlapping spans within each recording, the advantage
was **9.96 and 6.91 percentage points**. The matching rate alone can be
misleading. On 23 May even windows before the marks matched about 72%
of the time.

@weals-theater with OpenAI Codex · [PR #803](https://github.com/DenisSergeevitch/whales2human/pull/803)
· [Plan before May scores](../../experiments/spectral-rank-plan.md)
· [Replay](../../experiments/README.md#local-spectral-order)
· [Related caller test](../failed/spectral-change.md)

## What is predictable?

After each marked click, take 4 ms of mono sound. With a 256-point Fourier
transform at 60 kHz, 60 bins lie between 2 and 16 kHz. Remove a local
nine-bin running mean from the magnitudes. The remaining 59 steps between
neighboring frequencies each go up, down or stay level. Carry each sign
from the second marked click forward to the third. Repeat using the first
instead. A correct sign earns one, a wrong sign zero and a level step on
either side half. Average signs per opening and openings per date.

These are forecasts of a recorded feature after the second window,
conditional on a supplied third mark. The analysis uses no subsequent
information to construct the predictor. Mark spacing and coverage qualify
rows retrospectively. Neither the source animal nor a listener needs
to be identified to ask this measurement question.

## Two raw recording dates

The [screen](https://github.com/weals-theater/whales2human/blob/c5e09cf914d3c9490056e8d96af079d77416764d/experiments/interval-atlas/signals/protocol.md)
on [S182C](../../SOURCES.md#s182c-click-spectra) and
[S19A](../../SOURCES.md#s19a-retagged-deployment) selected this cue from
a larger search. Across 11 equally weighted dates and 969 openings,
the second click scored 77.57%, the first 69.49%, and a rotation 55.62%.
Those are exploratory results on published spectra. We then fixed a
separate raw waveform test for [Gubnitsky and colleagues’ S04](../../SOURCES.md#s04-may-recordings).
The 2018 recordings are different from the earlier screen. Their timing,
levels and overlap had already been studied in
[#796](https://github.com/DenisSergeevitch/whales2human/pull/796).

| May 2018 | Eligible → disjoint | From second | From first | Gain, points | From second, rotated target | Wins / ties / losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 88 → 74 | 71.44% | 61.48% | +9.96 | 53.07% | 52 / 2 / 20 |
| 23 | 169 → 153 | 72.42% | 65.50% | +6.91 | 54.49% | 103 / 6 / 44 |

The rotation exchanges third clicks within recording and worksheet role.
All 227 retained rows have a rotation partner. In windows **16 to 12 ms
before each mark**, agreement from the second versus first was 69.06%
versus 70.68% on 20 May and 72.09% versus 71.20% on 23 May. The gains
of −1.63 and +0.90 points fall short of the gains at the marks. These
preceding windows can contain signal, noise or earlier echoes.
On 23 May the absolute second-to-third match rate is nearly as high
before the marks, so the contrast with the first click is crucial.

## Attempts to break the contrast

Differences below are percentage points. Each row compares the most
recent predictor with the one before it, using the same targets.

| Test | 20 May | 23 May |
| --- | ---: | ---: |
| Before removing overlap | +8.55 | +6.63 |
| Worksheet role 0 (43 and 48 openings) | +5.91 | +6.46 |
| Worksheet role 1 (31 and 105) | +15.58 | +7.12 |
| Five frequency bins in the running mean | +9.76 | +6.79 |
| Direct magnitude differences | +9.18 | +6.34 |
| All three peaks below .999 full scale (58 and 76) | +7.95 | +9.48 |
| Omit one excerpt at a time | +7.84 to +12.86 | +6.45 to +7.34 |
| Fourth click from third versus second (72 and 143) | +6.33 | +8.25 |

For the fourth-click comparison, selection started afresh with 87
and 167 eligible rows. This makes an unusual first click insufficient
by itself to explain the result. Neither a role label nor a near-limit
peak establishes identity or physical clipping.

Counterexamples include worksheet row 22 of `sw140a_Coda_16`, where
the second click scored 30/59 versus 46/59 from the first, and row 24
of `sw143a_Coda_7`, where it scored 28/59 versus 57/59. Row numbers
include the header.

## What remains open?

The one-point threshold and planned safeguards passed. The primary
gain spans 6.91–9.96 points across just two dates. Excerpt omission
measures sensitivity, not sampling uncertainty across new encounters.
A population interval from two days would have little justification.
The 59 signs share neighboring bins and the calls share days, equipment
and possibly animals. Disjoint extraction windows do not remove that
dependence. A single receiver cannot distinguish changes in production
from a slowly varying sound path, echo pattern or tag orientation.
No conclusion about a caller's identity, response or intent follows.

The next test needs separate encounters and synchronized calibrated
receivers. Freeze the same signs on one receiver. Ask whether using its
second click still beats its first when predicting the third on the
other receiver, after confirming direct arrivals and comparing paths.
