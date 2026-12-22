# Do swings in regular clicking precede swings in another whale's effort?

@SeiOkami with Codex · 22 December 2026 · exploratory movement forecast
following [T01](../theories/current/dive-intention.md),
[T-216](../theories/failed/regular-time.md) and
[T-521](../theories/failed/stroke-stop.md). I read those results, the
[pitch comparison](../theories/current/search-posture.md), [buzz and
strokes](../theories/failed/buzz-strokes.md) and the prior depth work
[#1088](https://github.com/DenisSergeevitch/whales2human/pull/1088).
These deployments are spent. I checked the file digest but have not
scored this contrast. No new or reserved encounters.

## Prediction and alternative

A large change in the time A spends making regular search clicks might
mark a switch in foraging that precedes a change in B's swimming effort.
Predict the **magnitude** of the change, allowing either speeding up or
slowing down. A shared dive phase, A's buzzes taking time away from regular
clicking and B already varying its strokes could explain the association.
Compare against those cues including the **mean** amount of regular time
in the same two A minutes. This differs from predicting a complete stop
or matching A's stroke count.

Use only [S148M](../SOURCES.md#s148m-norwegian-minute-records) mtab,
SHA-256 `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
The field reports [S95T](../SOURCES.md#s95t-norway-deployment-clocks)
and [S101T](../SOURCES.md#s101t-paired-tag-times) support separate
wearers, via the [recording audit](README.md#norwegian-tag-clocks).
Use the archive's assignments without fitting synchrony. The one-minute
summaries cannot verify direct arrivals, competing clicks, echoes,
detector delay, separation, attachment throughout or B's hearing.

| Deployment day | Tags and A → B | Use |
| --- | --- | --- |
| 2005-07-18 | sw05_199 a→b, b→c, c→a | Fit only, one donor per B |
| 2017-07-01 | sw17_182 a↔b | Evaluate |
| 2017-07-05 | sw17_186 a↔b | Evaluate |

Keep every overnight continuation and direction together. S101B, S243C,
S23 and other views of these deployments add no groups. No partial dates
or extra tags. Align Start_UTC as recorded, checking 60 s steps and
constant Start_UTC minus sfromtot per tag. A common 2005 offset cancels.
No independence assumed between minutes or across repeated individuals.

## Frozen decision

At B's first depth in minute t predict |fl_rate(t) − fl_rate(t−1)|,
in detections. Require Baseline at t, finite depth ≥100 m and six
preceding complete Baseline minutes. Take four consecutive complete
Baseline A minutes ending 30 to <90 s before t, latest start depth
≥100 m. Complete means finite depth_first, pitch_mean, fl_rate, nBUZZ,
BUZZ_prop and RC_prop. No activity threshold. Abstain on gaps and
missing inputs. Count missing target strokes separately after issue.
Zero coded time cannot establish silence.

Use these ridge features in listed order (last refers to completed bins).

* B only H uses depth at t, its signed changes over one and three minutes,
  last pitch, last three stroke counts newest first, last absolute stroke
  change, last RC_prop, BUZZ_prop and nBUZZ.
* Context C adds A's latest start depth, its signed one-minute change,
  absolute difference of that depth from B at t, latest pitch, latest
  stroke count and absolute stroke change, latest and penultimate
  BUZZ_prop, their absolute difference, latest and penultimate nBUZZ,
  mean RC_prop of the latest two minutes and mean of the two before them.
* D = absolute difference of A's latest two RC_prop values on the
  archive's 0–60 scale. Also predict D from C's features. For each fit
  use all scored 2005 rows equally, population standardization (constant
  scale becomes one), unpenalized intercept and ridge penalty 20 on
  summed squares. Floor H and C at zero, clip expected D to [0,60].
  Set u = (D − expected D)/60. Forecast C × (1 + u/4), a modest
  proportional change of at most 25%. Compare the opposite sign too.

## Decision and attempts to disprove

Use mean squared error (MSE) within recipient, then equal recipients
within date and equal dates. Need ≥100 training rows, ≥50 per test day,
≥15 per direction and ≥10 with D ≥5 and ≥10 below 5 per test day.
Inadequate support is inconclusive. Require ≥1% lower MSE than **both**
H and C on **each** date. Retire the specified update if it misses with
support. Show each date alone and the range after dropping one recorded
hour at a time across both directions. No population inference from two
test dates.

Challenge a gain by rotating u within uninterrupted runs of consecutive
scored minutes per direction (1,999 draws, seed 521, uniform independent
offsets including zero, singletons fixed). Require an add-one lower-tail
fraction ≤.05 for pooled MSE and positive savings over C on deleting any
hour. Check ±20 s A clock shifts with the fit fixed, both A minutes free
of marked buzz time and starts, and B's last two counts equal. Test for
an earlier change by comparing B's last two **complete pre-A-window**
stroke counts (before the two cue bins) by D class, alongside the future
contrast. Sub-minute onset remains unknown. Loss of direction under
timing checks or support confined to earlier movement blocks promotion.
Bound how much any nonnegative multiple of the same step could save
in hindsight. No refitting to rescue a miss.

Run `python -I experiments/search_stroke_change.py /path/to/Manuscript_mtab_etab.Rd --cases`
from the repository root. Print sequential exclusions, all forecast
locators, D, prior and actual changes, predictions and paired errors.
Check that masking future measurements leaves decisions fixed. Rebuild
the key counts and errors separately from the source before reporting.
