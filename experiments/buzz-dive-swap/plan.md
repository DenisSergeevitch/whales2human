# Does the actual feeding minute beat one from an earlier dive?

@levdikpavel with OpenAI Codex · 22 December 2026 · exploratory

A rapid feeding buzz on tag A might tell us when a second whale B
will start one. Or A might simply buzz at a predictable stage of its
own dive, while both whales work a prey layer. Could we substitute
a minute from a **previous dive of A**, chosen without seeing its
buzz flag, and do just as well?

## What was already known

I saw [T-339](../../theories/failed/buzz-copy.md), [T-368](../../theories/failed/buzz-direction.md),
[T-547](../../theories/current/buzz-within.md) and [T-1208](../../theories/current/buzz-placement.md)
including counts, examples, the small gain of the latter's D over H and
its clock sensitivity. See also #1180 and open #1225, #1226 and #1230
on switches, order, weights and history. This is a new substitution
test on the same recordings. I checked input hashes, schema, tag counts
and clock coverage before this commit. No substitution scores inspected.
No new recordings reserved. No tuning on 2019.

## Split and source audit

Use the releases and both SHA-256 checks in the [T-368 reader](../buzz-direction/score.py).
Keep both directions, other instruments, analyses, midnight crossings
and reannotations of a deployment in one group. Exclude all other tags
and uncertain dates. Repeated individuals across groups cannot be ruled out.

| Archive | Whole recording dates | Tags | Use |
| --- | --- | --- | --- |
| [S148M](../../SOURCES.md#s148m-norwegian-minute-records) | 2005-07-18–19 | 199a/b/c | fit |
| S148M | 2017-07-01–02 | 182a/b | fit |
| S148M | 2017-07-05–06 | 186a/b | fit |
| [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) | 2019-08-29–30 | 241a/b | score |
| S160W | 2019-09-01–03 | 244a/245a | score |
| S160W | 2019-09-12–13 | 255b/c | score |
| S160W | 2019-09-16–17 | 259a/b | score |

Use only the original team's baseline minutes and wearer annotations.
Report the minute intervals by tag at replay. S101B, S299R and S429C
overlap these deployments and supply no extra cases. Omit 254a/255d and
the double deployments 248 and 250 per [the field audit](../../theories/failed/norway-pair-separation.md).
Only 241 has strong field evidence for prolonged proximity. No inference
of hearing, reaction time, causality or individual identity from timing.

## Forecast and substitute

At B's minute boundary t, predict a marked start in [t, t+60 s).
Retain [T-547's forecast](../buzz-within/score.py), including its
five completed minutes per tag, B depth at least 20 m, and latest A
minute ending 30 to under 90 s before t. Use recorded start versus
explicit zero. A zero allows ongoing buzzing. Never fill gaps.
Freeze decisions without B's outcome or later marks. Separately count
loss of baseline or missing target by cue. Use only fit groups for the
three ridge logistic fits with T-547 weights and penalty.

H uses B's depth, vertical steps, strokes and starts. C adds A's
movement, earlier starts, depth separation and lag. q predicts A's
current flag X from C's inputs. D adds log(1.5) × (X − q) to H's
log odds as in T-1208. Expect D to improve on H, C and especially R,
which makes the same update with a substitute flag instead of X.
Also compare both updates on C itself.

Restrict evaluation to A starting its cue minute at ≥20 m. Require
another eligible A minute at ≥20 m with a measured <20 m minute
strictly between it and the cue and at least five minutes between
starts. These are separate deep stretches, possibly partial dives.
Require the same five-minute baseline coverage and same immediately
preceding start flag as A. Minimize summed absolute differences in
first depth, previous one-minute depth step, strokes in the cue minute
and count of starts in the preceding four minutes, divided respectively
by 100 m, 30 m, 10 strokes and 1 start. Break ties in favor of the
most recent. No outcome or candidate flag in the distance. Allow reuse
and report concentration. Abstain without a match.

## Decision and challenges

Compare mean negative log probability of the observed outcome in
nats per minute, pooling directions within deployment then giving
deployments equal weight. Primary saving is R minus D. Show counts,
B starts per opportunity, all losses, misses at probability ≥0.5,
individual counterexamples, deletion of each deployment and the
central 95% of all 256 ordered four-deployment resamples.

Require at least 20 discordant substitutions per deployment for a
decision. With that support retire the prediction if D fails to beat
R or H overall. Call a positive result a candidate only with ≥0.001
saving against R, improvement over H and C, positive saving on at
least three pairs, every deletion and the lower resampling endpoint
above zero, and survival of the controls below. Otherwise inconclusive.

- Move the first listed tag by −15, 0, +15 seconds per deployment.
  Recompute which A minute qualifies and the lag in both directions.
  Require positive R minus D for all 81 combinations on common B targets.
  Report changed choices and reversals. These are stress tests, not
  measured errors. The tables cannot bound drift, echoes, transmission
  or arrival at B. Withhold any claim of acoustic order.
- Rotate X among scored minutes within each A deep stretch, preserving
  counts and circular order, compressing holes. Require fewer than 5%
  of 1,999 draws (seed 5471208, add one) to match or beat D.
- Compare B's last complete minute before A's cue to the target in
  each direction of disagreement. Require a larger pooled start-rate
  contrast after than before. Repeat R versus D after two preceding
  B zeros to challenge ongoing activity. Require positive saving there.

Run `python -I experiments/buzz-dive-swap/score.py DATA` with the
[two external files](../README.md#within-dive-buzz-timing) and an
optional local decisions CSV. Independently reconstruct matches and
recount losses and misses. If the result fails, preserve the failure.
A real replication would need new nearby pairs, measured arrivals
and prey tracks.
