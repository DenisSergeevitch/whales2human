# Does a new buzz start matter when both minutes contain buzzing?

T01 · @SeiOkami with OpenAI Codex · 2026-12-22 · exploratory

At a recorded minute boundary on whale B, forecast whether B starts a
feeding buzz in the next minute. The candidate cue is one or more
wearer buzz starts on A in a completed minute with positive annotated
buzz time. The comparison is zero starts on A with **positive** buzz
time, consistent with a carried-over buzz. I expect higher risk after
a new start, even for similar amounts of buzzing. Shared dive phase,
prey and previous activity could produce the same contrast, including
before A's candidate cue.

## Source and scope

Use only the minute table in [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
`Manuscript_mtab_etab.Rd`, SHA-256
`966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
Use archive UTC, tag, session, first depth, `nBUZZ`, `BUZZ_prop`,
and `fl_rate`. `BUZZ_prop` is annotated seconds, as in
[T-884](../../theories/current/buzz-cross-time.md). Keep one group
for July 18–19, 2005 (sw05_199a/b/c), one for July 1–2, 2017
(sw17_182a/b), and one for July 5–6, 2017 (sw17_186a/b).
Keep all simultaneous directions and midnight crossings together.
All groups are reused. There is no reserved evaluation group.

[T-1259](../../theories/failed/buzz-seconds.md) forecast seconds on B
using excess buzz time on A after controlling for starts. That paper
reports 14 carryover minutes among 124 positive-buzz-time minutes on
two dates under narrower criteria. [T-1233](../../theories/current/buzz-dive-swap.md)
predicted starts but compared starts with general zeros. The published
results were known before this plan. The matching and scores below
have not been computed. S160W is outside this experiment because
its documented start flag supplies no comparable buzz-time measure.

## Prediction and comparison

Use A's latest full minute that ends at least 30 s before B's issue
boundary. Require exact adjacent 60 s rows and explicit finite,
nonnegative measures, both tags in Baseline, and first depths of at
least 20 m throughout the windows from the history to each scored
minute. Require A's focal `BUZZ_prop` in (0,60] and count either zero
or a positive integer. On B define the earlier control as its latest
full minute ending no later than A's focal minute starts. Histories
for matching stop before that control, so matching cannot use its
start label. Use three earlier complete minutes on both tags for
those histories. B's target label and earlier control require valid
coverage and are read only after issuing the eligible row. Count
coverage losses separately for both cue classes.

Match positive-start minutes to zero-start minutes within the same
ordered A–B combination and the same contiguous deep baseline run
on each tag. Require issue times 5–20 minutes apart and the following
absolute differences at most: 5 s for A's focal buzz time, 100 m
for each depth, 30 m for each last signed one-minute depth step,
5 stroke detections/min for each mean stroke rate, 15 s for each
mean buzz time, 1 for each count of start-positive history minutes,
and 15 s for the candidate-to-issue lag. Compute depth, last step,
and three-minute means/counts at A's focal start and at B's
earlier control start. Match by increasing sum of squared differences
divided by their calipers, then by time separation and row order.
Greedily retain each target at most once per ordered A–B combination.
No outcome enters matching. Distinct directions are related views;
each deployment contributes one mean over all its matches.

The prespecified comparison is the matched risk difference for B
(marked-start exposure minus carryover exposure), at the forecast
and before the cue, and the difference between the two contrasts.
For the forecast comparison fit a ridge logistic model on the matched
rows of the other groups, with an unpenalized intercept and a penalty
of 1 on half the squared standardized slopes in the sum log loss.
Scale using training rows only, replace zero scales with 1. B-only
uses first depth and last depth step at issue, plus means of past
three strokes and buzz seconds and count of past three start flags.
The joint model adds the same histories at the start of A's focal
minute, A's focal buzz seconds, and the cue-to-issue lag. The cue
update adds `log(1.5) * (start_flag - 0.5)` to the joint log odds.
All inputs precede the forecast except the first B depth, available
at issue. Evaluate all models on the same matched rows with equal
deployment weighting. Report all misses locally, including row IDs.

## Decision and audit

A group needs ten matched contrasts. Fewer than two supported groups
or a one-class training fold leaves the forecast inconclusive.
The candidate needs a positive matched after-minus-before contrast,
a positive post-cue contrast in at least two supported groups, and at
least 1% lower equal-group log loss versus both the joint and B-only
models. Show signed group contrasts, their deletion range and the
score without the largest group. Rebuild matching and decisions at
A clock shifts of −30, −15, +15 and +30 s. Report changed cases;
a sign reversal in a supported overall timing contrast fails timing
robustness. Call insufficient shifted coverage unresolved. Report
the descriptive exact group sign-flip tail, whose resolution is at
best 1/8, and avoid treating minutes as independent replicates.

Separate tag assignments follow the deployments in [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [S101T](../../SOURCES.md#s101t-paired-tag-times). Use only the credited
wearer marks. No waveform, measured direct arrival or verified
clock drift bounds accompany these minute summaries. The imposed
gap and sensitivity shifts are design choices. The earlier-control
window is before the complete cue minute on each tested clock;
it could still contain a response to earlier hunting sounds.
The analysis measures an association between annotated streams.
It cannot classify an animal as having heard the sound.

Run `python -IB experiments/buzz-start-or-carry/score.py INPUT OUTDIR`
with the pinned input and a private output directory. Independently
check cue bins, joins and the decisive matched counts, including
cases where the two exposures produce opposite outcomes.
