# Does an overdue reply predict a turn better than the caller's own beat?

2026-12-27 · @ormeilu with OpenAI Codex · exploratory follow-up to T-1943

[T-1943](../../theories/failed/unanswered-turn.md) used a fixed three seconds on
119, 078, 090 and 091, all shared here. A larger subsequent rotation on calls
where only the recent exchange clock says a reply is overdue, and smaller
rotation where only the wearer's own clock says so, would distinguish waiting
for B from keeping A's pace. This audit asks if the distinction buys predictive
accuracy on reused records. It cannot pass Listener found.

I saw the published results including late answers, the [weighting reversal](../unanswered-turn/balance.md),
the [pitch](https://github.com/DenisSergeevitch/whales2human/pull/2484)
and [hour and compass](https://github.com/DenisSergeevitch/whales2human/pull/3467)
checks, [T-642](../../theories/current/expected-turn.md) and
[the timing control](../../theories/failed/return-clock-profile.md).
Those projected repeated starts of B. Here each timer starts at A's ending
and predicts from completed exchanges. See the [movement](../../theories/current/listener-summary.md)
and [pause](../../theories/current/pause-summary.md) guides. I checked file
headers, tag/date inventory, versions and published faults before this plan.

## One receiver per spent date

Use [Assayag et al., DSWP S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture), filenames
and SHA-256 in [inputs.sha256](../inputs.sha256). Fixed 10 Hz views, one per
date to avoid cross-tag repeats. Keep other tags, S01, reannotations and
excerpts with their date and out of the analysis. No reserve, no uncertain
date joins, no claim of independent animals. Use tag suffix over date strings.

| Year | Month-day and suffix |
| --- | --- |
| 2014 | 04-16 106b, 04-24 114b, 04-29 119a |
| 2015 | 03-02 061b, 03-19 078a, 03-26 085a, 03-31 090a, 04-01 091b, 04-07 097a, 04-10 100b |
| 2016 | 04-12 103a, 04-24 115b, 05-12 133a |

File seconds from sample zero, no time of day, offset or cross-tag join.
Omit 078c and 091a with skips, 133b with missing credit and poor compass,
134a at another rate. Bound wear by [on_whale_s, off_whale_s) in
[T-1632](../behaviour-labels/deployments.csv), never use first 5 s or
anything from 2908 s on 115b. These are estimates. No derived posture, pitch
screen or heading. Measure change of raw magnetic vector M in tag coordinates,
invariant to a constant axis reflection. A shift of the attachment or field
can imitate rotation and rotation about the field can be invisible.

## Two timers, one decision

1. On each tag order all rows by TsTo then CSV line (header 1). End = start
   plus sum of the first nClicks minus one ICIs. Use Focal 1 for A (the
   supposed listener after its own call), 0 for other. Consider each A.
   Take every earlier row starting in [start−60,start), plus A. Require
   all in A's Bout, nClicks ≥2, all used gaps ≥15 ms, all roles present,
   binary Focal, no tied starts or earlier end at or after A's start.
   Require at least two earlier A. B is the Whale number of the latest
   earlier other row. These are local labels. Count only adjacent A then
   B (other with that number) among the earlier rows with strictly positive
   gap from end to start, so an overlap cannot itself train the clock.
   Require two. All timing in seconds, no rounding.
2. At A's end e set R to the mean of the last two such gaps. Set H to
   half the mean of the last two A end-to-end intervals including this
   ending. Alternation puts a partner halfway through A's cycle even if
   only A keeps time. Require both intervals positive and both timers in
   (0,10] s to stay local (T-1943's late answer audit). Freeze both now.
3. At t = e + max(R,H) read starts on this tag from A's start through t
   inclusive, except A. A timer says missed if no other row of role B in
   this Bout started by e plus that timer. Even overlapping starts count.
   Assume onset and label at onset, an optimistic annotation replay. No
   later end, tag or Bout boundary can veto it. Also score the fixed 3 s
   flag only on the subset max(R,H) ≥3, with predictions unchanged.
4. Require the whole 60 s lookback and through t inside wear and file,
   finite p and M over [t−30,t), and p ≥5 m at every sample from A's
   start through the last sample before t (surface dropout). Then record
   missing or nonfinite follow-up through [t,t+10) separately by flags.
   Use [a,b) samples ceil(10a) to ceil(10b) exclusive. Drop undefined
   angles (zero mean vector) as missing. No inference of silence. For
   R misses separately flag another A or different other label starting
   in the response window (including overlaps), a B end past R despite
   timely onset among R hits, and no later row in A's REC with onset
   beyond e+R (retrospective only). Audit shared clicks (any two rows
   within 1 ms inclusive among prefix rows from start−60 through t, only
   clicks through t), and joint wearer credit anywhere in that prefix
   via [T-3074](../../tools/coda-pairs.md) S19A pairs with both Focal 1.
   Report a sensitivity excluding either flag and the whole 061b date
   (known missing clicks). No use of these retrospective flags in forecasts.

## Forecast and failure

Rotation over ten seconds = angle in degrees between mean M in its first
and last second. Predict [t,t+10). Rival X uses rotation over [t−10,t),
mean p there and last minus first p there, counts of A, B and remaining
rows in the 60 s prefix strictly preceding A, R, H and current duration.
These proxy activity, depth, pace and shared context, not B's movement.
Leave each date out. Fit on all scored rows on other dates by least
squares with intercept and ridge penalty 10 times sum of squared slopes,
training population z scores (constant scale becomes 1). No clipping.
Predict X alone and X plus a fixed 5 degrees for a miss under each clock.
Five degrees is a concrete reorientation on the scale of T-1943's
uncertainty, not a biological minimum. A fixed increment prevents learning
its sign from these calls. As a decoy use the previous scored R flag
within tag and Bout ordered by A start, wrapping first to last (offline).
For a lead control predict [t−20,t−10) with motion and depth features
shifted back 20 s, same call features, a retrospective diagnostic.

Score mean squared error within each date then average dates equally.
Report discordances by direction, loss by date, examples, leave-one-date
range of date-average gains (remove one evaluation score, no refitting)
and counts including zero days. Require R to beat X, H and decoy, save
more over H than in the lead control and beat H after every single date
omission. Require at least five dates with disagreement and both directions
represented overall. Otherwise fail this forecast or call it unsupported
if short. Sensitivities reuse predictions, no rescue. Also move both
audio-to-motion alignments ±0.5 s (scenario, no measured error bound),
rebuild gates and refit with acoustic features unchanged. Verify flags
with later rows removed, and for a B start exactly at the later deadline.

## What could this study detect?

This is a forecast audit, not a test excluding absent behavior. Exactly,
on disagreements R beats H in squared loss iff mean signed residual
(y−X−2.5) is positive, sign + for R alone missed, − for H alone missed,
with the same date weights. A 5° increment on all R misses with otherwise
perfect X gives 25 deg² saved per disagreement, zero on agreements.
After dropping a dominant date the gain can vanish if it held all
disagreements. Fewer than five informative dates cannot even give
one-sided sign probability below .05. Sensitivity to a real response is
unknown because no continuous detection or listener assignment is assured.

Replay with Python, NumPy and SciPy from the root using
`python3 -I experiments/reply-deadlines/score.py D` where D has S19A and
S06. Independently rebuild the disagreements and loss contrast.

### Implementation note, 2026-12-27 before scoring

The inventory includes nClicks 54 with only 40 ICI fields. Treat any
unreconstructible row as invalid in step 1. In step 3 a start still
counts and in the click audit use only available positive intervals up
to the first missing or nonpositive one. Count B in X only in this Bout.
Use the same [t−30,t) history validity check in the lead control.
For a REC edge search the entire tag. In the deadline insertion test
keep A and its timers fixed and insert an extra B onset. At a tie it
must count for both timers. The 3 s comparison uses the R and H models'
same X and adds 5 degrees for a 3 s miss. Use full-precision floats.
