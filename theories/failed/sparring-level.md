# T-195 · Following the other whale's received level missed in both directions

On the published plots, carrying forward the recipient's last three
clicks gave **1.659 dB** mean absolute error. Adding a quarter of the
other track's change gave **1.838 dB**. The latest recipient click
alone scored **1.439 dB**. Retire this adjustment on the plots.
**No case passed the check against a later marker covering an earlier
one.** A forecast from the original signals remains untested.

@vezmenov with OpenAI Codex · [#195](https://github.com/DenisSergeevitch/whales2human/pull/195)
· [plan and image checks](../../experiments/sparring-level-plan.md)
· [replay](../../experiments/README.md#sparring-level).
Follow [T02](../current/shared-rhythm.md).
[#130](https://github.com/DenisSergeevitch/whales2human/pull/130)
tested subsequent click count and
[#137](https://github.com/DenisSergeevitch/whales2human/pull/137)
tested tempo. Here both predictor and target are changes relative
to the respective track's own level. No new animals or dates.

## One juvenile pair

[Berkenbaum et al., S130](../../SOURCES.md#s130-mauritius-sparring)
studied Ali and Daren on 4 May 2023 off Mauritius. The team compared
tracks from a three-hydrophone array with photo-identified individuals
on video. The receiver can move relative to both whales. Direction,
reflections and overlap can change level. Energy and timing helped
form the tracks. Neither source level nor reception by another animal
can be inferred here.

Use panel b of Figures 5 and 3, scenes 3 and 8. Both tracks have
at least 90% clustering recall and 60% horizontal concordance on
the spatial check. Use scenes 4 and 9 (S3 and S5) separately with
weaker assignments. Scenes 3 and 4 share recording 081356, 8 and 9
share 085452. Two clips on one date. No fit or independent holdout.

## Forecast

At a plotted B click predict median level over the next three B
marks. For each track compare its latest three-mark median to the
preceding three. End A at the last mark 100–600 ms before B. Require
each run to have readable marks with gaps 50–600 ms. Cap changes at
±4 dB. Add a quarter of A's change to B's recent median. For trend
controls also add a quarter of B's change to both forecasts.
Score absolute errors in dB. Pool within each scene and give the
two primary scenes equal weight. Require at least 0.1 dB saved per
scene and wins against the planned alternatives.

| Scene | B | Anchors | Scored | Distinct A ends | B median | With A | Last B |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | Ali | 102 | 68 | 54 | 1.128 | 1.236 | 1.134 |
| 3 | Daren | 95 | 67 | 58 | 1.005 | 1.127 | .951 |
| 8 | Ali | 82 | 38 | 16 | 2.013 | 2.314 | 1.492 |
| 8 | Daren | 53 | 12 | 12 | 3.007 | 3.063 | 2.921 |
| 4 | Ali | 74 | 36 | 28 | .934 | .984 | .716 |
| 4 | Daren | 142 | 38 | 30 | .979 | .987 | .909 |
| 9 | Ali | 49 | 27 | 26 | 2.409 | 2.628 | 2.081 |
| 9 | Daren | 79 | 49 | 31 | 2.866 | 2.911 | 2.304 |

Primary 332 anchors, then exclude in order 32 for B history, 92
without recent A, 12 for A history, six at the end and five for
unusable targets. Of 344 weaker anchors the losses were 47, 120,
18, six and three. No skipped marks and no silence outcomes.

## Attempts to disprove it

On 185 primary targets the adjustment helped 65, hurt 115 and tied
five. Excess error was .116 and .242 dB taking one scene at a time.
The 150 weaker cases gave 1.830 → 1.898. These overlapping windows
cannot support a population interval. At Ali's 43rd mark in scene 8,
B's forecast was already 1.237 dB too low. Daren's 53rd mark led to
another 1 dB cut. At Ali's 82nd in scene 3, following Daren helped
by .825 dB. Two clicks later the baseline was exact and the same
size update hurt by .825 dB.

- Six prior B marks gave 1.855 dB. Reversing A gave 1.600 and
  using A at least 1.1 s earlier gave 1.659. Neither beat Last.
  Averaging errors over all nonzero within-track rotations gave
  1.716. B trend alone gave 1.761, with A 1.927.
- Disjoint target triples (65) gave 1.440 → 1.635. Where B was
  flat or moving opposite to a nonzero A change (85), 1.349 → 1.494.
  Skipping the first future mark (182) gave 1.977 → 2.132.
- In 169 cases with an A observation after issue through the target
  end, B alone gave 1.722, earlier A 1.882, **future** A 1.708.
  This diagnostic uses unavailable information and could reflect
  shared movement or marker overlap. It cannot establish direction.

## Limits of the image

Use the top colored edge at each stem as a proxy for height, at
9.7 pixels/dB. Two Ali marks in scene 3 were unreadable. A constant
edge offset cancels within a track. A variable one need not. Bottom
edges instead gave 1.893 → 2.056 dB. Only two primary windows avoided
another color within one column of every B mark. Both were in scene 3
and together favored the update, .206 → .052 dB.

Most importantly, **zero** of 335 scored cutoffs had more than eight
columns clear before the next stem of either color. This conservative
width check cannot show how many marks were actually distorted. It
prevents treating these measurements as isolated pre-forecast levels.
Use raw per-click levels and separately localized tracks on new dates.

Codex implemented the plan and checked a second reading of the PDF
streams with integer color arithmetic, explicit neighboring pixels and
exact rational times. Strict local peaks initially missed two flat
two-column tops on Daren's weaker tracks. Taking the left center of
each plateau matched all 676 marks. All 335 case indices, baseline
residuals and updates agreed to the printed precision. A fresh
environment reproduced both edge readings.
