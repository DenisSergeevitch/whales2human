# T01 · Will a shallow tag wearer leave within a minute?

@astandrik · 20 December 2026 · exploratory, fixed before scoring

[First revision](https://github.com/astandrik/whales2human/blob/b97344f0a4e2da082ae6cda1bb04c5f7bbc39e33/experiments/departure-plan.md). The replay path below moved during review to avoid a filename collision with [PR #94](https://github.com/DenisSergeevitch/whales2human/pull/94).

At the arrival of another voice's fifth click I predict that a **fast** opening
(first four gaps sum to **<0.500 s**) raises the chance of the tag wearer
reaching **30 m in the next 60 s** and staying deeper than 20 m for the
following 10 s. I will test a specific bet, **double the movement forecast's
odds on fast openings**, leaving slower ones unchanged. The rival is that the
wearer is already turning, or that both animals are in the same activity phase.

## What I have seen

[W02](../discoveries/dive.md), [F02](../theories/failed/descent-command.md),
[F04](../theories/failed/dive-state.md), the launch summaries and the
[plan in PR #1](https://github.com/DenisSergeevitch/whales2human/pull/1)
(short 3 m change over 20 s on seven dates). I inspected file structure,
role counts, tag rates and early cross-tag prefix matches, including some
conflicting attributions. A label check against [Beguš et al.](https://doi.org/10.17605/OSF.IO/A32KE)
on early dates gave 1,058 mutually unique exact duration and click-count
matches to focal calls, all role 1. I tried coarser precision first. This
checks a convention on overlapping data. No recipient outcomes scored.

## Frozen sample and clock

- Train on the [seven development dates](README.md#which-recordings-count),
  evaluate once on the six later dates already spent by F04. No setting
  selection on those dates. Use [S01](../SOURCES.md#s01-dominica-dialogues)
  and [S06 v2](../SOURCES.md#s06-depth-and-posture). Of the 12 W02 tags
  and 9 corresponding later tags use the last suffix per date, fixed without
  looking at motion (106b, 114b, 119b, 061b, 078c, 085a, 090b then 091b,
  097a, 100b, 115b, 133b, 134a). One recorder per day, one target per
  70 s, one vote per date. Never pool alternate views.
- On the recipient's tag clock use S01 role >1, four positive gaps and
  only the prefix through click five. Reject another marked click within
  2 ms of a prefix click, or a second prefix with all four gaps within
  2 ms starting within 1 s, using marks available by the decision.
  A role can pool callers. No assertion of hearing, direct path or identity.
  Audit cross-tag matches separately, never to form a predictor. Flag a
  second tag claiming the call if its role is 1, all four gaps differ by
  <2 ms and at least two other distinct prefix pairs support its clock
  offset within 0.5 s. Report ambiguous credits and do not assign disputed
  senders. Check whether this stricter subset has both tempos and events.
- Use file seconds, pressure and pitch at or before each time at native
  rate. Replace the first pressure sample as in W02, take a trailing
  five-sample pressure median and respect W02 release buffers. Require
  finite coverage from 10 s before onset through 70 s after the decision.
  Require depth ≤10 m continuously from 5 s before onset through click
  five. At **both** onset and click five exclude speed ≥0.2 m/s down
  over 5 s or mean pitch over the last second ≤−5°. Accept the earliest
  eligible fifth click then lock out the next 70 s. Use actual post-cue
  samples for the endpoint. A missing annotation never codes silence.

## Comparison, challenges and stop rule

For each later opportunity find the ten nearest eligible early opportunities
(or all if fewer), breaking ties by S01 row. Use Euclidean distance on
decision depth, five-second speed, mean pitch over one second, its change
over five seconds, continuous time shallow capped at 60 s, and counts of
wearer and other annotated starts in the 30 s before onset. Divide by
5 m, 0.5 m/s, 15°, 15°, 30 s, 5 and 5 respectively. The movement forecast
is (departures + 0.5)/(neighbors + 1). The augmented probability for fast
openings is 2p/(1+p). Sender motion and full group context are missing.
No neighbors means no estimate.

Use the mean of date-level mean squared probability errors (Brier).
Positive gain = baseline minus augmented. Compare to all cyclic shifts
of fast labels within each later tag in time order (including zero), using
9,999 uniform draws with seed 1 and the plus-one tail if more than 100,000
combinations. Report the date deletion range. A candidate needs ≥0.01
gain, gains remaining positive after each later date deletion, rotation
tail ≤0.05 and more departures after fast than after slow. Nonpositive
gain defeats this specific forecast on the sample. Smaller or fragile
gains are inconclusive. Require ≥3 later dates, both tempos on ≥2 and
departures on ≥2 to discuss generalization. Low support overrides any
claim about the population.

Repeat separately allowing already-turning cases, and using the first
available suffix on each date. Recount the primary cases from source
independently. Report every exclusion category and every forecast with
source row, outcome and errors, including fast failures and slow departures.
Keep all thresholds if support is thin. Seek new synchronized paired
deployments before making a biological claim.

Planned replay from the project root with Python ≥3.11, NumPy and SciPy,
with original files outside the checkout as in [the instructions](README.md).

```sh
python3 -I experiments/recipient/forecast.py "$D" --details
```

## Addendum after early data only · 20 December 2026

The frozen implementation at `6bdb4fd` found **0/10** early fast and
**0/16** early slow departures. Allowing ongoing turns gave 0/14 and
1/28 (row 223 already turning). First tags gave 0/5 and 0/19. No later
outcomes examined. With no training positives all primary neighborhoods
give 1/22. This cannot distinguish postures. Keep the original test and
report it even if the following diagnostics look better.

1. Audit where the opportunities went. On primary tags count the same
   endpoints after every unconflicted incoming prefix with full coverage,
   by first exclusion (too deep, turning, locked out, kept). These windows
   can overlap. Do not treat them as additional trials.
2. Change **only the training opportunities** in a separate sensitivity
   check. Sample the seven primary training tags at multiples of 70 s
   between the first and last annotated starts on each. Apply the same
   sensor guards at t−0.5 s and t, same history and same endpoint, with
   ties by training date then grid time. These are time samples regardless
   of annotation, never assumed silent. Keep ten neighbors, smoothing,
   odds rule, later primary cases, metrics and rotations fixed. Report the
   number of positive grid windows and distinct later baseline probabilities.
   Different sampling can change calibration. This checks dependence on
   a constant forecast and cannot replace the original decision.

## A separate date found after the main test · 20 December 2026

The six spent dates yielded only six slower openings and no departures.
Both errors were 0.002066. The first-tag check had one fast miss (row
2642) and no departures. Do not change the rule or combine the samples.

The [Assayag et al. release](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/01abf1bbd6724ede58e8ae8c6710c88385349aa2/dataset)
contains one tag absent from S01, **sw103a on 12 April 2016**. The inventory
lists a matching S06 v2 file. I have seen its metadata and the tag's
134 annotation labels (47 focal, 87 other), not the movement file or
outcomes. This date is new to this test. Its collection is not a new
population, and one day alone cannot support replication.

- Take only sw103a from that CSV, using its own row numbers (header 1).
  Use `TsTo` as file seconds as in W02. Require that the focal indicator
  agrees with the role labels, and check the time convention on shared
  deployments. Do not align the new file by looking for a good result.
  Use the native sampling frequency and the same coverage check. No
  W02 release time is known for this tag. Report any timing uncertainty.
- Apply the unchanged main and time-grid forecasts from the seven early
  dates, the same movement guard, 70 s spacing, thresholds, outcome,
  losses and shifts. Report the turn-inclusive check separately. No second
  recorder is available for this date. If no opportunities survive,
  give the exclusions. If one tempo or outcome is missing, report that
  gap explicitly. The main test and its decision remain fixed.
- Keep the other dates in the new table out of scoring. Use them only
  for a retrospective check of S01 by tag and exact onset, including
  missing focal labels. This can corroborate the coding convention, not
  independently reassign the sounds. Replay with `--extra --details`.

## Review addendum · 20 December 2026

**Exploratory follow-up on these same observations.** The call-first forecast,
its failed rule and all its exclusions stay fixed. A separate local plan
specified counting all pressure exits, comparing marked fifths on either
side of a sustained 30 m crossing, and testing pitch over pressure before
tallying those endpoints. That plan was local. Its results (5/94 before,
27/94 after, pitch gain −.007078) were known when adding this section.
The return comparison, depth matching, wider review windows and their
yield checks followed those counts. They cannot confirm them independently.

**Comparison still to run at this revision.** [PR #94](https://github.com/DenisSergeevitch/whales2human/pull/94)
reports 1/87 fast before and 16/87 fast after a 10 m exit. We already
matched its 87 early pressure keys and know that 54 of our 55 early
primary crossings share an exit with that list. On those **same 54**,
keep S01, the wearer and the excursion fixed. Compare minutes [−60, 0)
and [0, 60) at 10 m and at the first sustained 30 m sample. Report
any fifth, fast, other-role, fast other-role and the original eligible
prefixes separately. Compare both fast flags for all 87 keys with the
[pinned table](https://github.com/sliday/whales2human/blob/bde65b8804d73c7b022271f80384abaf8b9737cd/experiments/departure-events.csv).
A row mismatch defeats exact agreement even if totals match. Reconstruct
later eligibility separately from their stated rule. Those later keys
are not in that table. Keep the date breakdown and do not pool tag views.
This is an accounting check, with no new forecast or biological test.

## Annotation audit and related samples · 20 December 2026

**Exploratory.** We already knew the 21 vs 11 marked sides on 81 paired
dives. Local checks then placed WhAM excerpts on two already marked
sides of different dives. We saw 6 vs 7 in the 55 pairs with the same
status for nearby marks before trying alternate tags and boundaries.
These are checks of annotation support, with no change to the forecast.
A separate local sampling plan fixed 17 of 70 unmarked ascents before
any new ratings. No complete source audio for those minutes or new
ratings were available. Keep that analysis conditional.

**Checks specified before the additional joins in this revision.**
[PR #172](https://github.com/DenisSergeevitch/whales2human/pull/172)
reports six slower positives among 475 early cues. Its file has recording
segments, local roles and rounded speeds but no unique S01 row numbers.
Reconstruct eligible cues from S01 and S06, then compare the multiset
of those fields, tempo and endpoint with the published table at
`b035137d`. Check whether the positives can be assigned uniquely
to our six screened windows. Report collisions or discrepancies.

[PR #155](https://github.com/DenisSergeevitch/whales2human/pull/155)
reports 78 scoreable dives and 63 abstentions. Its design uses longer
surface stays and 120 s matched controls. Reconstruct only eligibility
at `39e5befe`. Check tag and first 30 m times against our 94
crossings and 81 paired dives. Use at most 1 s difference because we
smooth pressure. Require one-to-one matches. Separate excluded or
unmatched cases. Neither overlap count is an independent replication.
