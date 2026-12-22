# Can the order of fast clicks warn of a change in vertical speed?

@DenisSamilton with OpenAI Codex · exploratory, before scoring.
Parent [T01](../../theories/current/dive-intention.md). I read the
[onset comparison](../../theories/failed/buzz-bend.md),
[overlap test](../../theories/failed/mid-buzz.md),
[peak audit](../../theories/failed/buzz-recount.md),
[concentration test](../../theories/failed/buzz-concentration.md)
and [range audit](../../theories/failed/norway-pair-separation.md),
checked open PRs and inspected the ZIP digest and CSV headers.
These recordings and related movement outcomes have been studied.
No new split is reserved. I haven't selected cases or scored this test.

A feeding buzz is a burst of rapid clicks. Abrupt rate changes on A
might warn of evasive prey and thus larger speed changes on B's next
sampled pursuit. B may already be maneuvering. Shared dive stage,
prey and detection quality could also explain an association. Test the
**order** against a forecast that knows all eight rates in sorted order.
Unlike #379 we wait well beyond the start of A and predict a continuous
change across B's decision, conditional on a marked B pursuit.

## Groups and timing

Use [S101B](../../SOURCES.md#s101b-buzz-tables) Data Sheet 1 (SHA-256
`2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`),
btab marks and ltab half-second means. Apply [#119's corrected origins](../../theories/failed/buzz-peaks.md#which-buzzes-were-actually-in-the-past)
and [#236](../../experiments/mid-buzz-plan.md) common windows.
Times in tag order, hours continue through midnight.

| Group | Deployment and tags | Origins | Joint window |
| --- | --- | --- | --- |
| 199 | 2005-07-18 sw05_199a/b/c | 11:05:47, 12:43:15, 14:57:12 | 14:57:12 to 26:13:15 |
| 182 | 2017-07-01 sw17_182a/b | 16:55:53, 17:17:16 | 17:17:16 to 30:00:52 |
| 186 | 2017-07-05 sw17_186a/b | 17:03:51, 23:08:58 | 23:08:53 to 35:46:32 |

Leave each group out in turn, train on the other two. Keep all roles,
overnight continuations and other views (S148M, S243C, S299R) together.
No other tags, uncertain dates or additional observations. 199 and
182 decide. Report 186 as a distant comparison given modeled ranges
of 40–54 km at baseline, with uncertain proximity even on 199 and 182.
Use the original teams' wearer assignments independent of this timing.
No waveform or arrival at B is available here. Allow at least 85 s from
completion of the measured A bins, exceeding 65 km at 1.4 km/s, without
assuming hearing, precise clocks or current attachment.

## One decision per B mark

Use all phases. Round elapsed starts and widths separately to ms.
Take contiguous 500 ms bins wholly inside one marked buzz starting
with the first full bin less than 500 ms from onset. Require finite
depth and nonnegative finite click detection rate throughout each
prefix. No class or quality selection. Use only the prefix at issue,
never B's final duration. Later data can affect the team's annotations.

1. Require B onset and its first five bins in the joint window. Issue
   at the end of bin 5. Pick the latest other-tag onset A in that window
   90–600 s before B onset inclusive. Abstain on ties, no A or fewer
   than eight usable A bins. Never substitute an older A.
2. For B bin means z1…z5 in metres set u=z3−z1 and v=z5−z3 in m/s.
   Forecast **| (z9−z5)/2 − (u+v)/2 |**. Score only with four more
   contiguous full B depth bins inside the mark and coverage. Count
   every loss of follow-up separately by cue. This measures change
   between two two-second slopes. It cannot date the start of a turn.
3. For rates r use Q = sum of squared successive differences divided
   by twice the sum of squared deviations from their mean. Set Q=0
   for a flat sequence. The same varying rates in random order average
   Q=1. Larger Q means more abrupt changes at fixed spread.

## Score and attempts to break the prediction

Ridge on scored training rows, unit row weights, training population
standardization (drop constant columns), unpenalized intercept, penalty
20 on the sum-of-squares scale. Floor predictions at zero.

- Own uses B's z5, u, v, |v−u|, |u+v|, five rates in order and Q.
- Context adds onset lag in seconds, A's z8, (z8−z1)/3.5, absolute
  A z8 minus B z5 distance, and eight sorted A rates.
- Multiply context by 1 + 0.25 (Q of A − training mean Q of A).
  A one-unit contrast adds a quarter of the context estimate.
  Also compare predicting zero change and repeating |v−u|.

Average squared error over rows within B, then equally across B tags
within group and equally across groups. Require ≥20 scores, ≥10 distinct
A and both recipient directions represented per deciding group (at least
two B tags for 199). Below support call inconclusive. With support retire
if either deciding group misses a 2% saving over context or fails to
beat own. A candidate must also beat the simple rules and average
nonzero cyclic rotations of Q among distinct scored A marks within
sender in time order (keep reuses together, singletons fixed), retain
positive gains over context after dropping any one A without refitting,
and improve on context when rebuilding with all A clocks relative
to B shifted by −15 and +15 s. Otherwise inconclusive.

Report group and tag results, group omission, hits/misses vs context,
first use per A, prior |v−u|, quality and competing marks. Check
invariance to hiding later B bins. Bound gains with the best common
multiplier coefficient in [0,0.5] even with hindsight. No retuning.
Recount separately. Run `python -I experiments/buzz-speed-change/score.py Data_Sheet_1.ZIP --rows`
with NumPy to print exclusions, keys, targets, forecasts and errors.
Only new paired recordings with measured arrivals could confirm a lead.
