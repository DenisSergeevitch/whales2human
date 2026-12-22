# Do extra seconds of feeding clicks predict more on the other tag?

@SeiOkami with OpenAI Codex · 2026-12-22 · exploratory

At B's first depth reading at time t, predict **seconds marked as
buzzing on B in [t,t+60 s)**, including zeros. Require no marked buzz
time or starts in B's last minute so an ongoing pursuit cannot simply
carry over under complete annotation. I expect longer than anticipated
buzzing by A, given even the number of starts, to predict more time on
B. Both might instead track the same prey or dive phase.

[T-216](../../theories/failed/regular-time.md) forecast regular clicks.
[T-123](../../theories/failed/duration.md) and
[T-523](../../theories/failed/buzz-surprise.md) conditioned on a B start.
Here the decision precedes knowing whether B starts at all. I have read
those results, [T-1104](../../theories/failed/search-stroke-change.md),
[T-1226](../../theories/failed/buzz-weights.md) and related work on
these recordings. I have checked the source digest and reader but have
not computed these scores. No pristine dates or new reservations.

## Sample

Use only Isojunno and colleagues' [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
`Manuscript_mtab_etab.Rd` (SHA-256
`966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`).
Same mtab minute views as T-216, ordered by Start_UTC. Each tag is a
view of one deployment group, all directions and midnight crossings
together. No partial dates. S101B and other views of these events are
excluded. No 2019 transfer since that table lacks occupied time.

| Split | Full dates on archive clock | Views |
| --- | --- | --- |
| Fit only | 2005 July 18–19 | sw05_199a, b, c |
| Evaluate separately | 2017 July 1–2 | sw17_182a, b |
| Evaluate separately | 2017 July 5–6 | sw17_186a, b |

Inherit separate tag assignments from [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [S101T](../../SOURCES.md#s101t-paired-tag-times) via T-216. No
attachment-time adjustment. Require five complete prior baseline minutes
on B and first depth ≥20 m at t. Use A's latest minute ending 30 to
<90 s before t and its four predecessors, all complete baseline. No
backfill. Require finite first depth, pitch_mean, fl_rate, nBUZZ,
BUZZ_prop and RC_prop in histories. Check seconds scale as in T-216.
Score only baseline targets with known BUZZ_prop. Report later losses
by A activity. Count each possible ordered tag pair and B minute once.
No inference about silence, precise clock error, clipping, reflected
paths, audibility or continued attachment from minute summaries.

## Frozen rule

Use ridge regression with an unpenalized intercept, training population
SDs (drop constants) and penalty 20 on summed squared error. Give each
distinct B training minute total weight one, split equally over its
eligible A tags, including for scaling. Clip all predictions to [0,60].

* H predicts B from first depth at t, changes since one and five minutes
  ago, absolute one-minute change, and the last and five-minute mean
  of each of pitch, strokes, starts, buzz time and regular time.
* C adds first depth at A's cue minute, change since the previous
  and oldest A minute, absolute one-minute change, absolute difference
  from B's current depth, and the mean of each of those five activity
  variables over A's **four preceding** minutes. Add A's cue-minute
  pitch, strokes and exact start count. Omit its regular time since it
  can give away buzz time through the minute budget.
* Use those same C inputs to predict A's cue-minute buzz time. For
  residual r = observed minus predicted A seconds, forecast C + 0.1 r
  for B, clipped again. Test the opposite sign. No tuning.

## What would defeat it?

Average squared error within direction, equally over directions within
date, then equally over test dates. Require ≥30 rows per direction and
≥10 positive B minutes per date or call coverage inconclusive. With
support, retire the rule if it fails to reduce error by ≥1% versus
**both** C and H on **each** date. This is a practical threshold like
T-216. Challenge even a loss by finding the best clipped error possible
with hindsight for any multiplier in [0,1] separately on each date.
Use all clipping breakpoints and piecewise quadratic minima. This
diagnostic cannot rescue the fixed rule.

For a candidate also require lower loss than the opposite sign, positive
saving over C after dropping each shared ten-minute UTC block, and
better than 95% of 999 rotations per date (seed 216, independent uniform
cyclic shifts including zero within direction, A dive and exact A start
count, singletons fixed). Define a dive as an uninterrupted run of
baseline A minutes with first depth ≥20 m, grouping shallower runs
separately. Require ≥20 rows per date where a distinct residual can
rotate in. Shift **r** only. Rebuild with first tag clock ±15 s relative
to second, keeping fits fixed, and require positive saving over C on
both dates at both shifts. Otherwise a nominal success is inconclusive.
Report direction and date omissions, earlier B buzz time in the last
minute completed before A's cue starts by sign of r, and change later
marks to check forecasts. Two groups cannot give precise population
uncertainty. Verify row assignments and errors independently.

Run `python3 -I experiments/buzz-seconds/score.py "$D/Manuscript_mtab_etab.Rd" "$D/seconds.csv"`.
Save every scored row with source locators, observations, forecasts and
misses outside the checkout. Next decisive test needs synchronized
waveforms, verified nearby wearers and prey measurements on new dates.
