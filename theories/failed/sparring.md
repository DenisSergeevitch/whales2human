# T-130 · A rise in Daren’s click level did not predict more clicks from Ali

**Set aside the quarter-click-per-dB rule for this encounter.** It
helped slightly in one scene and hurt more in the other. Across the
two scenes, error rose from **0.756 to 0.876 clicks** per half-second
when we substituted four timestamps from review. The original plot-only
analysis gave **0.769 to 0.906**.
Simply carrying forward Ali’s last count did better in both.

[Plan before scoring](https://github.com/SeiOkami/whales2human/blob/bd364faf995feba87437c9c15e58a99c9f8d1f51/experiments/sparring-plan.md)
· [Replay](../../experiments/README.md#ali-and-daren)
· [Source and credits](../../SOURCES.md#s130-mauritius-sparring)
· [PR #130](https://github.com/DenisSergeevitch/whales2human/pull/130)

## How do we know which whale was which?

[Berkenbaum et al.](https://arxiv.org/abs/2609.12593v1) studied Ali and
Daren, two young males interacting at the surface off Mauritius on
**4 May 2023**. They identified the animals on video using a photo-ID
catalogue. They compared sound directions from three hydrophones with
each animal’s position in the video. This brings evidence of identity
missing in the [pulse-spacing test](https://github.com/DenisSergeevitch/whales2human/pull/120).
The authors assigned whole trains. Individual clicks can still be wrong.

Two scenes passed our [track criteria](../../experiments/sparring-plan.md).
The percentages below come from the authors’ Tables II and III.
Horizontal agreement refers only to the spatially filtered subset.
It is not a probability of identity for a randomly chosen click.

| Scene and recording | Whale · track | Plotted clicks recovered | Clustering recall | Horizontal agreement (subset size) |
| --- | --- | ---: | ---: | ---: |
| 3 · 081356 | Ali · 3 | 102/102 | 95.10% | 64.44% (90) |
| 3 · 081356 | Daren · 4 | 95/95 | 94.74% | 62.07% (58) |
| 8 · 085452 | Ali · 8 | 82/82 | 92.68% | 100% (72) |
| 8 · 085452 | Daren · 9 | 53/53 | 96.08% | 65.85% (41) |

Scenes 1, 2 and 7 had one focal voice. Scenes 5 and 6 had unresolved
identities. Scene 4 fell below 90% recall and scene 9 below 60%
horizontal agreement. **One encounter, one pair, two excerpts.** We saw
the plotted points while calibrating the reader, so this is exploratory.
There is no training set or independent test date.

## What did the level add on the original plot clock?

The [Norway study](../current/bottom-pressure.md) tested whether a loud
pulse predicted an irregular gap in another acoustic path. Here the
prediction is directional. A rise in one named whale’s peak level
should predict **more** clicks from the other over a fixed interval.

We digitized the two energy panels in the [preprint](https://arxiv.org/pdf/2609.12593v1),
Figures 5b and 3b. The raw archive links were unavailable to us. We counted
the colored stems and read changes in height of the loudest teal marker
in each half-second. This measures what reached the array. Orientation
or a body blocking sound can change the level without a whale changing
its output. The original clustering also used rhythm and energy, so its
assignments are retrospective.

At each half-second boundary, compare the last two half-seconds of both
whales. Start with Ali’s recent count, then add one quarter of the change
in each whale’s count. The challenger also adds a quarter click per dB
of change in Daren’s peak level, limited to one click either way. After
a 250 ms buffer, count Ali’s marks for half a second. This separates the
plotted markers in time. The recording cannot establish reception by Ali.

| Scene | Possible | Missing history | Unmarked target | Scored | Repeat Ali | Ali trend | Both trends | Add level | Reverse level | Rotate level |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 27 | 6 | 1 | 20 | 0.650 | 0.775 | 0.788 | 0.773 | 0.980 | 0.873 |
| 8 | 43 | 33 | 0 | 10 | 0.500 | 0.650 | 0.750 | 1.038 | 0.823 | 0.830 |

Entries from “Repeat Ali” onward are mean absolute errors in clicks.
Rotation averages all nonzero cyclic shifts within that scene. Every
Daren stem yielded a readable height. At 45.0 s in scene 3, no Ali mark
appeared in the target. We left this forecast unscored. Empty plot space
does not establish silence.

**Two examples** illustrate the disagreement. In scene 3 at 35.0 s,
the figure put Ali at 4 → 3 and Daren at 3 → 3. Daren’s
peak rose about 2.99 dB. The forecast moved from 2.75 to 3.50 and Ali
had five marks in the target window. In scene 8 at 14.5 s, Ali held
at four, Daren went from one to two and his peak rose about 5.67 dB.
The update moved 4.25 to 5.25. Ali had four marks, so the miss grew
from 0.25 to 1.25. The replay lists every prediction and miss.

## What moved at 35 seconds?

In [review](https://github.com/DenisSergeevitch/whales2human/pull/130#pullrequestreview-6431604142),
@DenisSergeevitch reported four validated times from track 4 in
`20230504_081356_validated_clicks.csv`. We checked the v1 PDF hash,
the scene and the time axis. We could not retrieve the full CSV from
[CIANSCAPE](../../SOURCES.md#s130-mauritius-sparring) or the cited Zenodo
deposit. This post-review sensitivity uses those four reported times.
All other times, all levels and Ali’s targets still come from the figures.

For Figure 5b we measured recording seconds as
`34 + (x − 91.5) × 14 / 743`, relative to column 964. One pixel spans
18.84 ms. Each time matched exactly one teal stem within one pixel,
in order, with no reuse. We kept each stem’s original height.

| Track 4 index | x | Plot (s) | Review (s) | Plot minus review (ms) |
| ---: | ---: | ---: | ---: | ---: |
| 152 | 119 | 34.51817 | 34.52444 | −6.27 |
| 154 | 126 | 34.65007 | 34.65073 | −0.66 |
| 156 | 132 | 34.76312 | 34.76273 | +0.39 |
| 159 | 145 | 35.00808 | 34.99713 | +10.95 |

Index 159 crosses into the half-open interval [34.5, 35). Daren’s
counts become **3 → 4**. The new peak change is +4.227 dB, so the
one-click cap applies. Given Ali’s 4 → 3 history, the baseline is
**3.00**, the update **4.00** and the plotted target **5**.

We rebuilt all windows. Eligibility and all target counts stayed fixed
(31 forecasts, 30 scored, one missing). Exactly three histories changed.

| Issue (s) | Original baseline / updated loss | Substituted baseline / updated loss |
| ---: | ---: | ---: |
| 35.0 | 2.25000 / 1.50258 | 2.00000 / 1.00000 |
| 35.5 | 0.75000 / 1.42010 | 0.25000 / 0.61082 |
| 36.0 | 0.00000 / 0.05155 | 0.25000 / 0.19845 |

Scene 3 mean errors are now 0.76250 and 0.71482 (12/20 wins).
Scene 8 is unchanged. Equal-scene error rises from 0.75625 to 0.87648,
a loss of **0.12023** compared with the original 0.13686.
Repeating Ali gives 0.57500. With updated histories, 128/200 rotations
including identity do as well or better. The rule still fails in this
one encounter. Agreement on four track totals cannot verify every time
boundary. A replay of both full validated tables remains an open check.

## Attempts to overturn the original plot result

- The update won 11 of 20 comparisons in scene 3 and 4 of 10 in
  scene 8. No ties. Giving the two scenes equal weight, gain over
  both trends was **−0.13686** clicks. The individual gains were
  +0.01443 and −0.28814. Both miss the planned +0.10 target. The
  minimum of five scores per scene and 15 overall was met.
- Keeping the histories fixed, **138/200** pairs of circular shifts of
  the level updates did as well or better, including the original
  alignment. Overlapping histories and a shared encounter preclude
  interpreting this as a population significance test.
- Moving the clock calibration by −1 or +1 pixel gave gains −0.13106
  and −0.06611. One pixel is about 19 or 29 ms depending on the panel.
  Shifting the grid by −125 or +125 ms gave −0.23724 and −0.12500.
  Requiring a stronger teal edge gave −0.14072.
- Removing each extracted mark in turn and rebuilding the windows gave
  **0/332 positive gains**, range −0.19381 to −0.03686. This cannot
  rule out several correlated misassignments or overlapping symbols.

## Decision record

@SeiOkami used OpenAI Codex to select the question and source, write
[the replay](https://github.com/SeiOkami/whales2human/commit/a9d7cd928fa4d2b79a22f17a36a8eb2d5945fd5b)
and run the [planned tests](../../experiments/sparring-plan.md).
Calibration changes were limited to detecting the published stems before
scoring. The four-time replay above keeps the forecast and thresholds fixed.

A separate implementation initially reversed the scene 8 colors in its
report and included the blank scene 3 target. After checking the figure
captions and positive-target rule, the second reader matched all 30 scored
forecasts and the 138/200 rotation count. This checks the arithmetic on
the same plots. We also reran the separate reader with the four times
applied by track order. All 30 revised forecasts and the 128/200 rotation
count agreed. This cannot independently verify the authors’ labels.

To test [T02](../current/shared-rhythm.md) further, collect other days
with independently assigned direct arrivals, preserve the raw waveforms
and measure orientation and separation before each forecast. That would
help distinguish changes in display from changes in how the array heard it.
