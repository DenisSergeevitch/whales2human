# Does the fourth click predict quieter movement in another whale?

@Waland2 with OpenAI Codex · exploratory · plan before scoring

A fourth click can make an ambiguous opening sound more like the local
clan's dialect. I predict **less movement on the recipient's tag two to
four seconds later** when it does. A rival is that a shared activity
already explains both the opening and the movement. The same gaps
might also matter regardless of the local repertoire.

This follows [entry and movement](../theories/current/entry-motion.md),
[clan and depth](../theories/failed/clan-depth.md) and
[next speaker](../theories/failed/local-turn.md). [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
and [#931](https://github.com/DenisSergeevitch/whales2human/pull/931)
motivated the delay. Here the cue is the **change** in support for one
clan relative to another. I have seen published results on these same
dates, file headers, clan counts and earlier assignment audits. I have
not scored this rule. No independent replication is possible here.

## Fixed reference

Use [S01](../SOURCES.md#s01-dominica-dialogues) keys 1–4930 (2005–12),
at least four clicks, first three intervals ≥15 ms. For two and then
three gaps compute the similarity to each historical opening as
`exp(−sum(log(gap / reference_gap)^2) / (2 × 0.20²))`.
Average within unit-date, then equally over dates within unit, then
equally across units in each clan. Define p as the local clan's share
of the two mean similarities, adding 0.0001 to each before division.
This is a bounded resemblance score, not a probability of membership.
The cue x = p at click four minus p at click three. Reverse the local
clan on the EC2 recording. Context is assumed known before the call,
following [T-366](../theories/failed/local-turn.md). The labels
themselves depend on repertoires.

First omit each historical unit and all its dates from its reference.
Check whether the fourth click reduces the mean square of 1 − p in
each clan, weighting units and their dates equally. Failure prevents
a dialect interpretation. Still run the movement test.

## Who and when

Use the [S19A](../SOURCES.md#s19a-retagged-deployment) table on the
[S06](../SOURCES.md#s06-depth-and-posture) v2 file clock. Development
EC1 views 106a, 114b, 119b, 061b, 078a, 085a, 090b. Hold out each
date completely for fitting. Freeze after development, then score once
from all development dates on two separate checks.

- Later EC1 views 091b, 097a, 100b, 115b, 133b, 134a. All six
  [spent dates](README.md#which-recordings-count) are fixed replays,
  never used to select settings.
- EC2 view 103a, 12 April 2016. One date cannot show a clan difference.

Check the S01 catalogue links. Use S19A start times, including on
12 May. Restore the split 061b sections from S01 as in T-366.
Take each nonwearer A (Focal 0, Whale >1) in order of fourth arrival
on wearer B's tag. No ending or subsequent call required. In each
recording require valid roles and three gaps ≥15 ms, no competing
start from A1 through A4, no other marked click within 2 ms of
a cue click by A4, no earlier matching opening within one second
(all three gaps within 2 ms) and no B mark in the last 0.5 s.
Block uncertain credits in 12 s of previous activity including B
marked focal on two simultaneous tags in either table (equal count
≥4, all gaps within 2 ms). Labels and credit screens are retrospective.
A is a local role. A separation at the recorder cannot prove direct
paths, identity or hearing. Unmarked intervals are unknown.

Use the last sensor sample at or before A4 for history. Require valid
acceleration, pressure and pitch from 12 s before through follow-up,
stopping 30 s before W02 release flags where known. Require at least
four seconds between retained cues on the recorder. Starting two
seconds after the first sample at or after A4, measure two seconds of
successive three-axis acceleration differences. Outcome y is the
natural log of sampling rate times RMS vector length (floor the
product at 0.000001). This can reflect rotation or vibration too.

## Test and retirement

Fit a history ridge model H with unpenalized intercept on other dates.
Minimize date-average squared error plus 0.1 times squared slopes,
standardizing predictors with the same training weights. Use activity
as defined for y over the last 0–2, 2–4, 4–6 and 6–12 s, current
depth and pitch, changes over 2 and 6 s, counts and ages of most
recent marked starts of each role class in 12 s (exclude A, cap at
12 s), three log gaps, their total span and p at click three.

Forecast H − log(1.25) x. A shift of +0.5 predicts about 11% less
activity. The size is a test choice. Compare H, repeating the last
two seconds, and reversing x. Score mean squared log error within
each date, then equally over dates. Give all wins, ties and losses.

- Require ≥40 windows on ≥4 dates per EC1 panel. With that support
  a nonpositive saving against H in either retires the update.
  A candidate needs ≥1% error reduction, a majority of dates,
  improvement over both rivals and a positive saving after dropping
  any date in each panel. EC2 needs ≥10 windows and positive saving
  to support transfer. Insufficient support or mixed positives
  leave the relevant test inconclusive.
- Compare with cyclic shifts of x within recording (999 draws,
  seed 8101, add-one upper tail ≤.05 in each EC1 panel for a
  candidate). Check the exact shift mean, date deletions, a 95%
  resampling interval over date scores and the best possible gain
  for any common nonnegative strength with H fixed.
- Check for quieter movement already underway by restricting to
  cases whose last two seconds were at least as active as the
  previous two. Also omit 12.5 Hz tags, shifts in credit or clock
  permitting. Recheck the largest day by removing it from fitting.
  Challenge a gain with alternative groupings of historical units.
  No refitting on the later panels.

From the checkout run `python -I experiments/clan_pause.py D` for
development and add `--all --details` for the frozen replay including
exclusions and misses by S19A CSV line. D holds the two S01 tables,
retag.csv and S06 files as in [the manifests](inputs.sha256) and
[recipient pace](recipient-pace.sha256). Independently reconstruct
the decisive counts and losses from the pinned inputs. Keep raw data
and event tables out of git.

## Implementation decisions before scoring

[First plan](https://github.com/Waland2/whales2human/commit/224ddb0dc88a50f92eff40d76635a00e35677d97)
· [PR #1026](https://github.com/DenisSergeevitch/whales2human/pull/1026).

Use [T-366's parser](local_turn.py) for a retrospective table-quality
check including fully stored positive gaps. Count invalid records and
disputed credits first. Block them as cues or prior starts. The 157
rows on 133b have no focal flag, so the planned screen abstains on
that date. Do not substitute another tag. I inspected these fields
and the catalogue joins before any new acoustic or movement scores.
One delay-sensitive guard concerns possible earlier copies. Require the
earlier prefix complete by A4. Check spacing across sections, histories
within section and gaps of ≥4 s between accepted fourth clicks.

Use 10,000 bootstrap resamples (seed 8101) of fixed date means.
Rotations include the original alignment and count a tie within
10⁻¹⁴. For each of 54 alternative pairs replacing K and P, change
only x, keeping H fixed. For the single EC2 date drop recording
sections separately. The earlier-activity and sampling checks restrict
the same predictions. These are sensitivity checks, not other chances
to pass.

## Development result and challenges before the later replay

[5e8fd4c](https://github.com/Waland2/whales2human/commit/5e8fd4cb7e0931ef002908e6713fcd27274d4acf)
reduced historical errors .225714 → .092824 and .085927 → .042860.
The movement prediction failed, .430088 → .442005 on 664 windows
(327 improved, two of seven dates). Even the optimal nonnegative
strength is zero for these history forecasts. 650/999 rotations and
all 54 alternative partitions matched or beat it. No threshold or
primary rule changes. Do not use the later replay to rescue it.

Check three remaining rivals on the same forecasts. These are post hoc
for development. Log their results before exposing later movement.

1. A call-specific gain can hide inside a bad recording-wide shift.
   Center x by its recording mean as an offline diagnostic. Give the
   saving and its ceiling over nonnegative strengths. This can use future
   calls. Also compare the 54 partitions at equal date-weighted RMS of x
   to avoid rewarding tiny adjustments simply for being near zero.
2. Hold out all development dates with the same focal Name as the test
   wearer. On later dates exclude any matching early wearer from the fit.
   Names group records only. The analysis cannot validate identities.
3. Check a separate recording of the same call. Require an unambiguous
   S01 nonwearer match on the selected tag (start within 0.1 ms and all
   three gaps within 2 ms), then restrict to those with a unique
   [T-297](../theories/current/pair-range.md) directed link to a second
   tag marked wearer. Report losses by date with H fixed. Source
   confirmation remains conditional because the annotation may be
   wrong on both tags. No pairing by movement or dialect.

## Freeze for the later dates

[15d0d44](https://github.com/Waland2/whales2human/commit/15d0d4430e4acc61d6d49d780a69e100aaac50df)
gave centered saving −.002357, zero ceiling, and 50/54 equal-size
decoys at least as good. Holding out the wearer gave .451717 →
.471096. All 664 openings matched S01. The 46 second-tag cases
averaged −.029625 saved with losses on all three dates. A separate
[calculation](clan_pause_check.py) recovered all rows and predictions
within 10⁻¹² after fixing the audit reader to skip the column header.
Freeze both programs unchanged for the later replay. Report all panels
separately, including any reversal.

## After the single later evaluation

[92d216d](https://github.com/Waland2/whales2human/commit/92d216ddf58e5a4a654520b8dd0e08016528903c)
gave .345744 → .356333 on 162 later EC1 windows (87 improved)
and .541132 → .516069 on 43 EC2 windows (27 improved).
History plus the cue lost to persistence on the EC2 day (.501037).
All 869 primary forecasts agreed with the independent reconstruction
within 10⁻¹². Both EC1 panels met the support floor and failed.

**Post hoc challenge to the one-day gain.** On EC2, 42/43 updates
lower the forecast. Is the current cue needed at all? Carry the first
scored x of the day forward, leaving H intact. Compare with the
actual update on every subsequent window. Also apply the original
update to repeating the last two seconds instead of H, and compute
the best possible H adjustment's margin over repeat. Apply these
diagnostics to the same data on all panels. Do not change the
primary outcome, rule or verdict. No unexamined dates remain.

## Check log

[15a6ad7](https://github.com/Waland2/whales2human/commit/15a6ad7a8a9284eea56d5f47140f6061b8deaf25)
gave .434415, .349083 and .499519 carrying the first adjustment.
This beats updating it on every call in each sample. Updating
persistence helped early and on 103a but hurt on the later EC1 dates.
The best H update on 103a still missed the first-adjustment score.

In the first output, “refit without 100b” removes the largest *test*
date, so only the set being scored changes (saving −.006752).
Keep that deletion and also remove 061b, the largest *training* date,
when fitting for each replay. This is a sensitivity check after the
scores were known. Preserve the original decisions and every case.

[e62d783](https://github.com/Waland2/whales2human/commit/e62d783b433c7ea623191bcd9cf81336d5312c03)
gave savings −.012381, −.010786 and +.025440 after removing 061b.
The case and exclusion lines matched the frozen replay exactly.
[Retire this update](../theories/failed/clan-pause.md).

## Follow-up · a change between calls

[Prior result](https://github.com/Waland2/whales2human/commit/76d47fa971690272d7ba14b38bfca78f12dedb1a).
The EC2 day barely changed direction within calls. Does moving away
from the local repertoire **between** calls forecast greater movement
by B? All 869 outcomes have been seen. This is an exploratory challenge
on the same material, with no new settings chosen on spent dates.
I checked recording, role and unit metadata before writing this plan.

1. Audit [S82R](../SOURCES.md#s82r-recording-identifiers) against S01
   for additional EC2 speakers and times. Check the 135 vs 134 rows
   on 103a. Do not infer timing from workbook order. Separately test
   the fixed p on [S28V](../SOURCES.md#s28v-caribbean-repertoires)
   FULL, 2019–20 FVUnit K (EC2) and A, J, N (EC1) per
   [S358G](../SOURCES.md#s358g-unit-labels). Exclude each target
   unit and all its dates from the historical reference as before.
   Report error at three and four clicks per unit. Require lower
   fourth-click error for both clan averages to claim transfer of
   the acoustic improvement. These rows provide no new movement test.
2. At each retained A4, take the immediately preceding start with the
   same S19A Whale number in the same tag and section. Require a
   unique prior start in the preceding 12 s measured from A4, meaning
   the **latest** must be untied. Never skip a bad predecessor.
   Require its fourth click before A starts, no further marks from it
   through A4 overlapping A and the same opening screen as for A
   (no spacing or sensor requirement for that earlier call).
   This is a local role, with no guarantee of one animal across calls.
3. Let d = previous p4 − current p4. A decrease predicts higher log
   activity two to four seconds after A4. Refit H on eligible pairs
   with previous log gaps, previous p4, age of the prior start at A4
   and Euclidean distance between the two log-gap vectors. This gives
   ordinary changes in tempo and rhythm a chance to explain movement.
   Compare H + ln(1.25) d against H, the reverse, Repeat and the same
   correction using 0.5 in place of previous p4. Show literal crossings
   from ≥0.5 to <0.5 and back separately. Neither crossing establishes
   switching clans, unfamiliarity or what a listener perceives.
4. Keep the original splits, loss, support floors, ≥1% threshold,
   majority, deletion, bootstrap and failure rules. Require both signs
   per panel and improvement over the 0.5 rival for a candidate too.
   Rotate d within **section and local role**, 999 draws including
   zero shifts, seed 8101, same tail rule. Report movable cases.
   Hold predictions fixed for cases without movement already trending
   in the predicted direction. Check the largest training day by
   exclusion and refitting, and look for second-tag links for both
   openings. Treat sparse crossings and EC2 as descriptive. No rescue
   by tuning a cutoff, direction or strength.

Run `python -I experiments/clan_change.py D --details` for early dates.
Freeze before adding `--all` for the two replays. Include prior and
current row numbers, exclusions, predicted and observed scores and
every miss. Recount directly from the source tables and sensor data.
Run the workbook check with `python -I experiments/clan_coverage.py D`.
Keep these tests separate from the original outcome and decision.

[Early run](https://github.com/Waland2/whales2human/commit/f286ab61c08e3365ebb73f119c1b3d472a068865)
gave .473307 → .477610 for 385 pairs on seven dates. Only 190
forecasts and three dates improved. 837/999 shifts tied or beat it.
All 385 passed the separate reconstruction within 10⁻¹². The
2019–20 catalogue check at [d75b947](https://github.com/Waland2/whales2human/commit/d75b9474dc6f3eb0b38d52cb5ec168d37389dfef)
gave lower acoustic error in each unit but no new identified returns.

**Can the direction be trusted?** Small timing differences could
reverse the change. Before the later replay, add a post hoc early
sensitivity check. Vary each of the six opening gaps independently by
up to 2 ms, the cross-tag matching tolerance. Bound each historical
similarity above and below over the gap intervals. Combine the low
local and high other totals for a lower bound on p and vice versa.
With the historical reference and H fixed, report the original
saving when the two p intervals are disjoint. This tests numerical
separation only. Overlap does not prove a reversal is possible.

Also give the error when the change is added to Repeat, the stronger
early rival. Report per-date support for links on both openings.
Keep all original pairs and decisions regardless of these checks.

### Freeze for the between-call replay

[e4eebbf](https://github.com/Waland2/whales2human/commit/e4eebbfa1284057cae27b2c51b51f4c81cb27023)
left the early case, exclusion and pairing lines unchanged. Updating
Repeat raised error from .384245 to .388503. The 199 pairs separated
under the 2 ms check saved −.008760. On 23 pairs with second views
for both calls the equal-date saving was +.000371. Two dates had
just one pair each. The remaining 21 pairs on 090b lost .001803.
Freeze all rules and run the two remaining panels unchanged. The
early failure stands even if another date improves.

### Follow-up result and one influential call

[Replay](https://github.com/Waland2/whales2human/commit/a2d092aeb976348350abb93c194dde234e2a53f0)
gave .363305 → .363351 later and .465152 → .466232 for EC2. Both
are losses. Across 515 pairs the checker agreed within 10⁻¹². The
timing bound left 26 later pairs with a gain but only three dates.
All 27 crossings were early. On 103a one pair (3116 → 3118) made up
98.4% of the sum of squared changes. For transparency, show that
concentration, both raw clan similarities for this pair and what
dropping the largest absolute change does in each panel. Count
distinct calls, crossings per day and how many have a second view.
This describes the fixed predictions after inspection. No refit or
further search for a better rule.

The post hoc deletion saved −.003811, +.000147 and +.001616.
No crossing had complementary second views of both calls. The prior
EC2 opening on line 3116 had both raw clan similarities below the
.0001 regularizer. Keep it. The EC2 sign is fragile.

### Additional catalogue coverage

[S28V tables S2–S3](../SOURCES.md#s28v-caribbean-repertoires) identify
two more EC2 units **absent** from the 2005–12 reference. I saw the
unit/date counts, no scores. Separately check all 329 FULL rows
labelled H and 373 labelled X (2018–19), the exact single-unit matches
outside the previous test for S3 EC2 names after 2012. Exclude mixed
labels and unlisted groups. Keep the historical reference intact.
As above, require lower fourth-click error in each new unit for
consistency, with dates equally weighted. No movement data or order
inferred from these rows. This supplementary check cannot change
either movement verdict.

[Additional check](https://github.com/Waland2/whales2human/commit/29d9a7248b78e95094db252320bca1b1bebe2ae9)
gave .088022 → .039861 on H and .058048 → .009277 on X.
All three dates improved. One H call lacked a qualifying opening.
I reproduced the six unit means separately with inverse unit-date
weights. The workbook contains no caller-specific order. Stop here.
[Results and limits](../theories/failed/clan-pause.md#does-a-change-between-calls-help).
