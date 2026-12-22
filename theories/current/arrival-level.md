# T02 · Does a clearer opening deserve more weight?

**Inconclusive.** Weighting the other caller’s rhythm by how clearly
its clicks stood out reduced forecast error by 1.15 ms compared
with repeating the wearer’s previous opening gap. But we could move the clarity labels to different calls
in the same recording and do at least as well in **21 of 25** possible
rotations. There is little evidence here that clarity tells us when
to follow the other rhythm.

@SergeyRolich with OpenAI Codex · [#530](https://github.com/DenisSergeevitch/whales2human/pull/530)
· [first plan](https://github.com/SergeyRolich/whales2human/blob/70cec6660bdb2cdf5482a80ca0772482612a4e56/experiments/arrival-level-plan.md)
· [audit decisions](../../experiments/arrival-level-audit.md)
· [replay and every miss](../../experiments/README.md#clarity-at-the-wearers-tag)

## What reached the recorder?

We used Gubnitsky, Mevorach, Gero, Gruber and Diamant's
[May 2018 Dominica audio and marks](../../SOURCES.md#s04-may-recordings).
These encounters are independent of the Norwegian feeding study
[#518](https://github.com/DenisSergeevitch/whales2human/pull/518).
The dates were already studied for [opening rhythm](../failed/latest-gap.md)
and [level](../failed/level-delay.md). This is exploratory.

A is a call marked nonfocal and B is the presumed tag wearer. We
measured the root mean square amplitude of the 120 samples around
each marked click on B's recorder. Compare it with the median of ten
adjacent 120-sample blocks immediately before that window. Use
20 log10 of the ratio. Both A clicks cleared 6 dB in **55 of 111**
screened openings, versus **0 of 111** moving both windows 30 ms
earlier. These are repeated opportunities within clips. The marks
were selected from audio, so this checks alignment with energy peaks,
without independently identifying their source. Clarity here depends
on noise, orientation and clipping as well as the sound itself.

The first two clicks of prior B and target B also had to clear 6 dB.
Reject another mark within 2 ms of either click, using only available
marks at decision time and checking targets offline. Round to the
nearest 60 kHz sample. Mark accuracy and direct paths remain unknown.
We measure on the wearer's clock, so no travel time estimate is needed
to order recorded arrivals. **Hearing is unverified.** Focal labels
are independent of our forecast, but other whales, echoes and incorrect
wearer assignments remain possible.

## The forecast

One millisecond after A's second click, predict the gap between the
first two clicks of the next marked B call starting within five seconds.
The latest B start must be within ten seconds and its first two clicks
must precede A. Allow one forecast per prior B call. Abstain on disputed
B credits, including matches of four or more clicks on another tag with
equal count and every gap within 2 ms. Never skip a missing or disputed
target to score a later one. No fitting or pooling of clips across dates.

Repeat B's previous opening gap, or move it toward A's opening by
6% every time, or by 10% when both A clicks clear 15 dB and 2%
otherwise. Absolute errors in ms are averaged first by date.

| May 2018 | Clear / scored | Repeat B | Fixed 6% | By clarity | Better / worse than B |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 | 1/12 | 41.862 | 40.926 | 41.116 | 7 / 5 |
| 23 | 8/24 | 28.649 | 28.016 | 27.091 | 13 / 11 |
| Equal date weight | 9/36 total | 35.256 | 34.471 | 34.104 | 20 / 16 |

The planned gain exceeded 1 ms and beat the fixed mix overall. It
failed the rotation requirement. Only two clips with five scored
openings each contained both clarity classes. The other 26 forecasts
cannot change under rotation. The planned 999 draws gave 816 at
least as good and a 95th percentile of 1.481 ms. Enumerating both
sets of five possible offsets confirmed the failure. This preserves
the recordings and opening gaps but can mix activity within a clip.
With only two dates the separate gains (+0.746 and +1.558 ms) are
more informative than treating 36 forecasts as independent. Dropping
one of 11 contributing clips gave +0.595 to +1.378 ms.

## One clipped opening matters

On sw143a_Coda_4 the wearer switched from a 20-click sequence opening
at 41.57 ms (worksheet row 3) to five clicks opening at 296.82 ms
(row 4). The other opening between them (row 5) measured 397.47 ms.
The adjustment saved **35.59 ms**. The next trial in that clip
(rows 4, 7, 6 in time order) lost **7.95 ms**. The first cue hit
the clipping screen. A change in shared activity could account for
a change of rhythm in both animals.

- The planned joint check removed clipped A openings, leads ≤100 ms
  and possible echoes with first gaps within 2 ms of prior B. Gains
  were +0.815 ms on 11 and +0.170 ms on 20. Similar gaps alone are
  weak evidence for an echo.
- Post hoc, dropping just that 35.59 ms saving left +0.078 ms on
  May 23. Excluding all clipped cues left +0.815 and +0.099 ms.
  Omitting [disputed](../failed/overlap.md) sw143a_Coda_8 left
  +2.011 ms on May 23. Requiring the old B call to finish before
  A started left −0.028 ms on six and +1.527 ms on 23. This last
  diagnostic uses complete annotations.
- Codex independently recomputed all 36 gains from source rows and
  audio using sample counts and vector norms. Rebuilding the
  [two-tag links](../failed/sensor-shape.md) yielded 22 matches
  across May 20 views, **none** involving a scored opening in the
  four sw140a clips. Extra views are checks only. No scored cue
  has a separately verified caller on a companion tag.

## Coverage and next test

From 27 launch clips omit eight sheets without roles (243 calls)
and disputed sw140b/27 (84). Keep 431 calls with 2,402 clicks on
18 sheets, including 248 wearer calls.

| Stage | May 20 | May 23 |
| --- | ---: | ---: |
| Nonfocal openings | 128 | 55 |
| Inadequate history or B already started | 46 | 14 |
| History already used | 7 | 5 |
| Competing mark | 0 | 0 |
| Weak A or prior B | 54 | 7 |
| Forecasts issued | 21 | 29 |
| No marked return within horizon | 9 | 5 |
| Conflicting credit or failed target audio | 0 | 0 |
| Scored returns | 12 | 24 |

Missing returns include possible coverage gaps. We cannot infer
silence or whether the sound prompted a return. Test on fresh paired
recordings with independent localization, unsaturated receiving tags,
both animals' movement histories and several clear and weak arrivals
in each bout. Keep the same weights and compare clarity against the
fixed mix within bouts where the wearer has already finished calling.
