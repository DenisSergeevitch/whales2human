# T02 · Does the second whale correct a tempo mismatch by click three?

**Inconclusive.** Only two forecasts survived, both in one recording
window. Moving 10% toward the other opening reduced average error
from 53.22 to 44.64 ms. A rule devised afterward using the wearer's
own tempo alone reached 44.52 ms. Neither recipient match remained
unique when all of that day's worksheets competed.

The separate caller prediction **matched 0 of 11 credits**. We predicted more
low-frequency energy relative to high frequencies at the tag credited
with making the sound. The relative balance went the other way on
every exclusive assignment, including all five unclipped cases.
This rejects our spectral rule on these labels. It cannot tell us
whether the labels are correct.

@SergeyRolich with OpenAI Codex · [#538](https://github.com/DenisSergeevitch/whales2human/pull/538)
· [first plan](https://github.com/SergeyRolich/whales2human/blob/9ee7c9e495ff9cd6c9c2f296996b659ad2aa4965/experiments/paired-pull-plan.md)
· [follow-up decisions](../../experiments/paired-pull-audit.md)
· [replay](../../experiments/README.md#paired-tempo-correction)

## What was predictable on the recipient's clock?

Use [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings),
Dominica, 20 May 2018. A is a nonfocal call on B's recorder credited
to the other wearer on that whale’s tag. B is the local focal call.
As in [#81](two-tag-order.md), align common events locally. There is
no independently calibrated clock offset. Measure the cue and target
on B's recording so that inter-tag clock uncertainty does not determine
their order. This tests an adjustment *after* B starts, unlike the
[opening forecast](https://github.com/DenisSergeevitch/whales2human/pull/530).
[#61](../failed/gap-change.md) instead forecast a change from a
different, earlier call. These clips have been examined before.

At 2 ms after B click two, repeat B's opening gap or move it one
tenth toward A's opening gap. Predict the wait from B click two to
three, conditional on a third mark. Use the latest nonfocal second
mark in the ten seconds before B starts. Take only the first B for
each A. No fit. The two views are retrospective checks based on
complete calls, so the sample cannot be identified live.

| B clip, A → B rows | Other view rows | A2 to B1 | A gap | B gap | Forecast | Actual | Miss before → after |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw140a 16, 22 → 21 | b21, 18 → 17 | 592.93 | 252.37 | 125.93 | 138.58 | 134.57 | 8.63 → 4.01 |
| sw140b 21, 15 → 16 | a16, 19 → 20 | 3094.80 | 129.22 | 254.53 | 242.00 | 156.73 | 97.80 → 85.27 |

Times in ms, first sheet with header as row 1. The first forecast
overshot, the second missed most of the shortening. Both had
exclusive links for A and B in the seven-clip search. Leaving one
out gives 4.62 or 12.53 ms saved. Removing the window or date gives
no estimate. The plan needed four trials across both windows, two
strict and two movable. Each recipient clip has just one cue, so
the only within-clip rotation ties the observation.

## Attempts to disprove the gain

- Swapping A gaps across directions raised error to 52.94 ms.
  Using any one fixed gap for both updates gives at best 46.79 ms.
  For a common gap u, each error is 0.1 times the distance from u to
  ten times the target minus nine times B's opening. The interval
  between those two centers minimizes their sum. Any positive u up
  to 212.27 ms attains the minimum within rounding.
- **Post hoc**, the openings are close to double or half each other.
  For B below 200 ms move 10% toward twice B's first gap,
  otherwise move 10% toward half that interval. Errors were 3.96
  and 85.07 ms. Any split above 125.9333… through 254.5333… ms
  makes those choices. This rival uses no A information. Its small
  advantage on the examples that suggested it cannot establish a
  better rule. Shared call types could account for the apparent pull.
- Following the competition concern in
  [#534](https://github.com/DenisSergeevitch/whales2human/pull/534),
  allow all 21 sheets from 20 May, including unlabeled timing competitors.
  Nineteen links remain unique, eight exclusive. Both A links survive
  but **neither B link does**. The extra candidate matches do not
  establish which recording was the correct one.

## How far can we verify the sources?

The [#202](../failed/sensor-shape.md) seven sheets have 177 series
and 987 marks across views. One has fewer than four clicks.
Require equal counts, every corresponding gap within 2 ms and
unique partners in both directions. Require four links per window
and starts within 15 ms of the other links' median offset. Nine
links in a15/b19 and 13 in a16/b21 pass, versus zero shifting the
offset one second either way. Nine credit both wearers, two neither.
The remaining eleven are the attribution test. Focal flags were
supplied separately from our forecast. They can rely on the same
audio and cannot independently identify an animal.

For each opening, sum squared Fourier magnitudes over both clicks,
using 240 samples centered on each mark at 60 kHz with a Hann taper.
Compare power in 0.5–2 kHz to 5–15 kHz, excluding upper endpoints.
We hypothesized body coupling might favor the low band on the focal
tag. Choosing the higher ratio scored 0/4 and 0/7 in the two windows,
against 4/11 always choosing a and 7/11 always b. A second calculation
using direct Fourier sums reproduced all eleven reversals. Dropping
either window preserves zero correct. Excluding any opening reaching
0.999 full scale on either tag leaves 0/5. Even among ambiguous
credits, absolute differences range from 0.84 to 22.14 dB. Reversing
the sign after scoring would require new evidence. Direction, tag
response and how annotators assigned roles could all matter.

We also checked peak magnitude within 2 ms of each of A's first two
marks on both tags against four times RMS over the preceding 20 ms
ending 2 ms before the mark. Exclude competing marks within 2 ms.
Eight of eleven exclusive openings passed versus zero shifting all
four windows 30 ms earlier. Require B's first three locally too,
checking the target offline. From 94 focal rows, 38 lacked a recent
cue, 11 reused one, 40 lacked an exclusive cue link. All five left
had a future third mark and no double B credit. The weakest peak/RMS
ratios for the three rejected trials were 1.31 on B (a15 rows 13 → 14),
3.29 on A (b19 rows 8 → 9) and 2.38 on A (b21 rows 17 → 19).
The two scored trials cleared 13.13 and 6.87 respectively. The checker
recomputed those five decisions and both errors from original rows.

Signal at the tag cannot establish a direct path, exclude echoes,
verify hearing or measure travel to the animal. The 2 ms windows
are a tolerance, not known timing accuracy. Missing calls are unknown.
New synchronized recordings should establish callers by localization
independent of spectral balance, verify direct arrivals and include
several mismatches per direction on several dates. Freeze both
forecasts before testing those encounters.
