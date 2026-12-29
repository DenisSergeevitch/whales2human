# Does strict cross-tag matching select quiet moments on the second tag?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit

[Receiver listing](../../theories/current/receiver-listing.md) found no
comparable omissions on 119a/b, 078a/c, 090a/b and 091a/b, whereas
[the repaired pair list](../../tools/coda-pairs.md) exposes timing-rule
losses on these same encounters. If this gate favors a quiet B, a rejected
copy should have greater **prior** B motion than nearby accepted copies in
the same situation, more often than on A. Shared activity, overlapping calls
or a difficult recording on A could instead affect both sides.

This checks a selection step upstream of [movement tests](../../theories/current/listener-summary.md)
such as [T-2123](../../theories/failed/paired-quiet.md) and
[T-2033](../../theories/current/paired-evenness.md). T-3074's
[rerun](../coda-pairs/changed.csv) also changed acoustic measurements.
Here every A measurement stays fixed. [T-3272, corrected](../../theories/failed/listener-tag-gap.md)
found 160/160 with a loose copy on S19A. A strict loss here means a
failure to link **two listed rows**, never a missing sound. The input
contains no waveform, flow measurement or complete detection log.
The pre-call variability of acceleration magnitude is a proxy for tag
agitation that might accompany self-noise. Gliding, waves, earlier calls
and sensor vibration can break that relationship. This cannot identify
flow noise, estimate detector recall on unlisted calls, test a behavioral
response or advance a translation check.

## Inputs and split

Use Python 3.11+ from the root, with the original [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
by Sharma et al. (2024), Dominica Sperm Whale Project and Project CETI,
[CC BY 4.0 deposit](https://doi.org/10.5281/zenodo.10817697).
Use the following published summaries at main f917fafd20. No raw sensor
reprocessing. Verify SHA-256 before scoring.

| Input | SHA-256 |
| --- | --- |
| sperm-whale-dialogues.csv | 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2 |
| [T-3074 pairs](../../tools/coda-pairs.csv) | 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b |
| [T-686 motion](../galapagos-ocean/extensions/dominica/dialogue_motion.csv) | ae17cbc147e729513c49da52fa6ca4f3749653a8ea756fda0e32f8ed70cc1275 |
| [T-1632 attachment](../behaviour-labels/deployments.csv) | a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee |
| [T-1632 bouts](../behaviour-labels/bouts.csv) | faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7 |

Group 29 April 2014 (119), 19 March 2015 (078), and 31 March plus
1 April 2015 together (090 and 091 as one encounter). All views including
S19A, S82R, S06 and reannotations stay in group. Use no other dates
(in particular no 133a with its S01 clock fault). All spent, no fitting,
reservation or independent replication. Prior publications, aggregate
match counts, sensor methods and file headers seen before this plan.
No new match-motion contrast inspected.

## Cases in order

1. Read T-3074 rows for table dialogues (header line 1 in S01).
   Keep only the four unordered pairs above. Exclude part rows and any
   endpoint with more than one partner in the entire dialogues pair list,
   including 078b. Use these published links as the reference without
   adjusting any clocks. They already use estimated offsets, up to 0.2 s
   residual and agreement within 5 ms for at least three clicks and 60%
   of the shorter row. This favors similar readings. Require exactly one
   Whale 1 (A) and a positive role above 1 on B. No identity assigned.
   Discard either row with count outside 3–29, absent active gap or
   any of its first count minus one intervals below 15 ms. Reject an A
   with any other same-day role 1 on another tag matching its count and
   every gap within 2 ms even outside the clock window. Use the first six
   REC characters for tag and its three digits for day on these dates.
2. On each tag use local TsTo seconds, zero offset to its own motion.
   Require motion ok. Require [t−7, t+sum of gaps] inside the deployment
   [on_whale_s, off_whale_s), and reject this closed window if it touches
   [0,1.2] on any tag, [1021.2,1021.3] or 2819.8 on 119b, 3999.1 on
   078a, 6432 on 091a, or any time from 16346 on 078c. S01 timings and
   local motion use the collapsed clock on 091a. Do not align across
   gaps. Use no angles. Changing axis sign cannot change a vector norm.
   Keep moved tags for the instrument question, repeat requiring all
   intersected T-1632 bouts on both sides to be ok with full coverage.
3. At local onset rounded down to 0.1 s use [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
   [T-686 summaries](../galapagos-ocean/extensions/DOMINICA.md#movement-and-clock-safeguards):
   population SD of acceleration norm on 50 samples at 10 Hz from −6 s
   inclusive to −1 exclusive, and absolute vertical speed from trailing
   five-sample median depths at −6 and −1 s divided difference over 5 s.
   Require both trailing median onset depths at least 2 m (surface listing
   loss). This depth and both labels are retrospective eligibility. Use
   no later movement. No direct arrival, delay bound, echo, drift,
   differential clipping or audibility check is possible. Earlier local
   means earlier than the mark only. No online decision or action horizon.
4. Predict rejection if B agitation is higher. The strict gate from
   [T-3074](../../tools/coda_pairs.py) accepts equal counts and all
   absolute gap differences ≤0.002 s (binary64). Verify against usual_rule.
   Also recount with exact decimal differences. Flag overlap on A if
   any other S01 row on that tag intersects its closed start-to-last-click
   interval, summing available gaps (blank as zero) regardless of role.
   [T-3479](../../theories/current/overlap-two-tags.md) found more
   disagreement in overlapping calls. Repeat with no overlap on either tag.

## Comparison and stopping rule

For each rejection take **all** accepted controls in the same direction
with equal A click count and A overlap flag, 7 to 120 s apart in A onset
(inclusive, disjoint histories within a local two minutes), B onset depth
within 10 m and same B vertical sign (positive vs nonpositive). Abstain
without controls. No replacement of rejected acoustic measurements.
Compare SD on B, scoring 1 for higher in rejection, half for ties,
0 otherwise. Average within rejection, then within encounter, then equally
over supported encounters. Report A identically as a negative control,
and absolute B vertical speed as a check on the movement proxy. Give
the full case ledger, by-date counts and leave-one-encounter-out range.
Controls can recur. Do not treat calls or edges as independent.
Also rotate the SD values one step forward separately within each
direction in A onset order (tie by A row, last receives first) on all
eligible calls before matching, holding edges fixed. This checks local
persistence. Show the unadjusted comparison with only direction fixed.

A practically clear selection would mean B wins at least 65% (15 points
above chance), beats A and rotated B by at least 10 points each, and
remains above half omitting any one group. Require at least 10 supported
rejections and two groups with ≥2 each as a descriptive floor, otherwise
inconclusive. With at most three groups even unanimous signs yield only
1/8 one-sided under fair independent signs. No inference about absent
responses. Keep all failures. Independently recompute from source rows
and published summaries with a separate implementation.

Run `python3 -I experiments/motion-selection/score.py DIALOGUES` and
`python3 -I experiments/motion-selection/check.py DIALOGUES`.
