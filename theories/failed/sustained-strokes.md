# T01 · Does a fresh feeding buzz predict two minutes of faster stroking?

**The forecast failed.** After one whale started a rapid burst of
feeding clicks, the other whale sustained higher tail-stroke counts
in **20 of 95** windows (21.1%), against **181 of 1,048** (17.3%)
without a marked start. The second whale's recent behavior alone
predicted the outcome slightly better than the full forecast. On the
one pair observed diving together, adding the buzz hurt in both directions.

@SeiOkami with OpenAI Codex · [#1114](https://github.com/DenisSergeevitch/whales2human/pull/1114)
· [Plan before scoring](https://github.com/SeiOkami/whales2human/blob/0997c5b34d8f5560d2340d9a803f60d0eeed3897/experiments/sustained-strokes-plan.md)
· [First scorer](https://github.com/SeiOkami/whales2human/commit/5b06ee9d6c50edc673f889a79ea20181e7d3207a)
· [Replay and all misses](../../experiments/README.md#sustained-strokes)

## Why two minutes?

[T-495](../current/stroke-high.md) asked about a single high count.
Moving a stroke across a minute boundary could produce a spike followed
by a dip. Here B's latest count had to be at or below its median over
the last three minutes. Both next counts had to beat that median.
Of 38 first-minute rises after a start, 18 faded in minute two. Of
327 rises in comparison windows, 146 faded.

At B's minute boundary at least 100 m deep, look back to A's latest
minute ending at least 30 seconds earlier (observed 35–85 s). After
two explicit zero-start minutes on A, compare a marked start with
another zero. A buzz could continue across a boundary. Zero does
not establish silence.

We reused [Wensveen et al. and the 3S team's S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
The team attributed buzzes to wearers from 96 kHz audio and
spectrograms, independently of this timing test. They detected
strokes from pitch cycles with tag-specific settings
([methods §2.3 and Table 2](https://doi.org/10.1016/j.marpolbul.2025.117742)).
We relied on those assignments and the
[field record](../../SOURCES.md#s164f-double-deployments),
excluding [duplicate devices](two-tags.md). Each fit used the other
three deployments, keeping both directions and overnight runs together.
These four encounters have already been studied. This is exploratory.

## How the prediction fared

H uses B's last five minutes of strokes, depth changes and buzz history.
C adds A's movement, earlier starts, depth gap and time offset. Given
that context, estimate A's chance q of a start. F raises C's predicted
log odds by log(1.5) × (start − q). An unexpected start raises the
forecast more. Lower log loss in nats is better. Average within pair,
then equally over pairs. The counts are totals.

| 2019 deployment | Rise in both minutes after start | After zero | B alone H | Both histories C | With buzz F | C − F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 6/45 | 74/418 | .410741 | .433372 | .436211 | −.002838 |
| Sep 1–2 · 244a/245a | 5/20 | 40/212 | .507087 | .503370 | .497583 | +.005787 |
| Sep 12 · 255b/c | 3/11 | 57/345 | .458255 | .466243 | .466487 | −.000244 |
| Sep 16 · 259a/b | 6/19 | 10/73 | .355087 | .342823 | .335250 | +.007573 |
| **All four** | **20/95** | **181/1,048** | **.432792** | **.436452** | **.433883** | **+.002569** |

All four met the support floor. F saved **0.59%** against C and lost
**0.25%** against H. We required a 1% saving against both and three
pair wins including 241. Even choosing the best common nonnegative
weight in hindsight (0.721) could save only .003196 nats against C,
still short of H. Log loss is convex in that weight. The scorer
brackets its derivative's zero and bounds the saving with a tangent.
The opposite adjustment scored .440854. On 244, the improvement
came entirely from lowering forecasts after zeros. On the 20 marked
starts the total saving was slightly negative (−.001395 nats).

On 241a row 28527 a start raised the forecast for 241b row 29867
from 30.5% to 38.9%. B beat its median of five once, then tied it.
At rows 27856 → 29196 the increase from 6.3% to 8.9% helped. Both
counts beat seven. At a 50% cutoff F missed 166 rises and gave 68
false alarms, 234 errors against 230 for H and 240 for C.

## Could the whales already be changing together?

* **Earlier movement.** For the two complete B minutes immediately
  before A's cue window, repeat the median test against their own
  three predecessors. Where eligible, 20/72 versus 162/789 rose
  **before** the cue. On those same windows 15/72 versus 139/789 rose
  afterwards. The earlier difference was larger (7.2 vs 3.2 percentage
  points). The earlier test requires a complete five-minute window
  and the same last-count condition, without a new depth cutoff.
  Restricting the forecast to 926 cases where B's last count
  did not increase saved .003230 against C, still losing on 241.
* **Timing.** In 285 of 1,999 rotations of start minus q within
  direction and UTC hour, the saving equalled or beat the observed one
  (add-one fraction .143). Move the first device's clock back 20 s
  in each test pair and the saving becomes −.000806 on 1,133 windows.
  Of 1,060 shared decisions 46 changed flags. Moving it forward 20 s
  kept all flags and saved .002545. These are stress tests of alignment.
* **Dependence.** Dropping one pair left +.000902 to +.004372 with
  fits fixed. The middle 95% of all 256 four-pair resamples spanned
  −.001541 to +.006680. This describes four groups, with overlapping
  minutes and shared training sets. The [post hoc checks](../../experiments/sustained-strokes-plan.md#diagnostics-added-after-the-verdict)
  paired the earlier comparison above and spaced decisions nine minutes
  apart per B. On 221 spaced decisions F saved .004986 against C,
  driven by 259 (+.032242 on 22). Two pairs still lost, including 241.

Of 8,774 boundaries, exclude in order 1,796 for B history or baseline,
2,359 shallow, 1,903 for A alignment or history, 1,222 with recent A
starts and 345 already high. Of 1,149 forecasts, six lacked eligible
follow-up (one start and five zeros). Hiding later measurements changed
no decision. Baseline can include time after sonar exposure. Eligibility
assumes that the mask and first depth are available at each boundary.
Masking cannot test whether the original detectors used later samples.

## Independent calculation

An early checker draft mistakenly used the non-foraging field for
strokes and rounded times to whole minutes. Its 1,450 windows and
six positives were invalid. We rebuilt the check from the documented
`fluken` counts and numeric timestamps. The [second implementation](../../experiments/sustained_strokes_check.py)
matches forward from A's boundaries and refits by BFGS. All 1,143
row pairs, flags and outcomes matched the first scorer. The maximum
absolute probability difference across H, C, q and F was 6.2 × 10⁻⁹
or less. The original forecasts and decision were unchanged. This
checks the calculation on the same observations.

## What would change the conclusion?

[Only 241 has field evidence of sustained proximity](norway-pair-separation.md).
Food and dive phase could affect both records. Minute summaries cannot
verify continuous attachment, direct paths, echoes, masking, detector
delay, clock drift or hearing. This result retires this update. A
stronger [listener test](../current/partner-fluke.md) needs new nearby
pairs with synchronized audio, verified arrivals at B, prey observations
and individual stroke times before and after each arrival.
