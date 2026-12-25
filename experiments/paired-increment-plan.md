# Does adding the previous ending improve a slowdown ranking?

25 December 2026 · @loglapa with Codex · exploratory audit

In [#2958](https://github.com/DenisSergeevitch/whales2human/pull/2958)
ongoing slowdown beat the previous ending alone. But in 29 of 83
disagreements the ending won. If it precedes delayed braking it might
help specifically where movement makes a weak distinction. Give the
previous stretch a 10 cm bonus on top of slowdown. This is the scale
of the [earlier step](../theories/failed/paired-anchor.md), chosen
before calculating new scores. Shared motion, current rhythm and
repeated use of one call could all mimic a useful correction.
See the [listener guide](../theories/current/listener-summary.md).

## What could this study detect?

All prior outcomes and #2958 rankings known. No new scores seen.
No training, reservation or independent test. Group S01, excerpts,
reannotations and simultaneous views by date. The correction can
only change decisions when the previous stretch loses or ties the
slowdown ranking by at most .10 m. Report this ceiling as the fraction
of comparisons whose predictions change, before examining their
accuracy. The two informative dates allow at best 1/4 one-sided,
1/2 without one. This can audit incremental forecast value on reused
calls only. It cannot exclude a response or pass a translation check.

## Frozen cohort

Use [T-2670](paired-context-plan.md) and [helpers](paired_context.py)
with the same pinned S19A CSV and six S06 v2 prh10 files.
Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available.

Use repaired 10 Hz pressure via tools/s06.py (faults and end).
Keep half-open seconds from zero through upper bounds 35538, 36143,
36851, 32423, 31504, 29500 in listed tag order except 091b starts
at 5373. Mask tick 163460 on 078c and 64320 on 091a. Require both
tags agree on fourth gap strictly longer than third (tie false).
Issue at t = floor(10 × (B end + 1 s)). Displacement is last minus
first one-second median depth over 50 ticks ending inclusively at
t−100, t−50, t and t+50 (w,b,c,y). Exclude incomplete windows and
zero b or c.
## Frozen comparison

Order eligible links by B start then B line within B tag. First
is wrap. For all others take the immediately previous link. Require
strictly increasing starts and previous end ≤ current start on
both clocks, else overlap. If either start gap exceeds 10 seconds
(the sequence limit from [#2913](https://github.com/DenisSergeevitch/whales2human/pull/2913)),
classify as distant. Otherwise local. Never search past a failed
predecessor. Intervening unlinked marks are possible.

Use the [#2958 comparisons](https://github.com/loglapa/whales2human/blob/aba58231f6d40cae8797651c6af50c04de42bf42/experiments/paired-within-plan.md).
Keep local cases. At t freeze slowdown S = sign(c) × (b−c).
Rank greater loss higher. Primary S + .10 × previous stretch
(true=1). Compare S alone, S minus the same bonus, S plus the
bonus on current stretch instead, and previous stretch alone.
Target L = sign(c) × (c−y), positive for less progress in B's
current direction. Depth positive down. Verify histories truncated
at t. Report later B starts in (t,t+50] after scoring only.

Compare all unordered pairs on one B tag with same sign of c,
unlike previous flags and issue ticks ≥50 apart. Retrospective
selection. Score 1 for a correct order, 0 for wrong and .5 if
prediction or outcome tied. Average equally over pairs per date,
then equally over dates with comparisons. Gain is primary accuracy
minus S accuracy. Report exclusions, distinct calls and reuse,
lines, times, previous links, flags, histories, forecasts, outcomes,
all scores, changed decisions, fixes and harms. Print by tag, date,
overall, each date omitted and descriptive date sign flips at least
observed gain. Drop each used B line separately from comparisons
without relinking or removing its use as predecessor. Report range.

Rerun separately with .05 and .20 m bonuses, means, t ±5 ticks,
.10 s clock tolerance, 5 and 20 s local limits, issue separation
≥100 ticks, and abs(c) difference ≤.50 m. Rebuild and report
membership changes and gains. Require ≥20 comparisons, ≥2 distinct
cases per class on each of two dates and ≥5 changed decisions overall
else insufficient. Retire if gain ≤0 or primary fails to beat
subtracting. Candidate only if gain ≥.02, beats both other rhythm
controls and stays positive on each date, every deletion and all
reruns retaining two dates (require two in every rerun). Otherwise
inconclusive. No tuning. Independent arithmetic check. Confirm only
on unused dives with both endings, continuous paired audio, synced
depth and verified callers and arrivals. Replay with
python3 -I experiments/paired_increment.py "$D".
