# Does a whale's whole body turn more after its own coda? (caller-own-reorient)

**Status: not held (failed), weakly powered.** Stage 3 (Caller), check "held"
aimed at, **not passed**. Owner @aklto with Claude Code (Opus 5.5; corrections of
26 December 2026 by Opus 5.6). The progress bar and the README table do not change.

**A re-check of [T-1938](../current/caller-own-turn.md) with another outcome.**
T-1938 (#1938, same owner) asked first whether the wearer turns more in the 10 s
after its own coda. It used the published heading on the same seven development
dates and scored four later dates (264 later points): inconclusive (+2.83 deg²,
p .126). Here the cue and the split are the same and the outcome is
the angle by which the whole body turns, from `A` and `M`.

**Result.** The planned test found no gain. On the later S19A dates, after the
first 10 minutes on the whale, adding "the wearer started a coda in the past 5 s"
to a frozen movement rival changed the squared error of the forecast by −1.16 deg²
(better on 1 of 4 scored dates, rotation p .90). Development dates had already
failed to support the cue (−0.64 deg², 4/7 dates), and the plan's default froze it
anyway.

**Two limits belong to that number.**

- **Its sign depends on leaving out the first 10 minutes, and that rule came from
  a known later-date result.** With nothing left out the gain is +0.76 deg² on 4 of
  7 dates, p .41 ([post hoc A](#the-first-10-minutes-post-hoc)). By the plan's rule
  that too is not held.
- **The test would often have missed a real extra turn of a few degrees.** An extra turn of 5° after every own coda
  would have met the plan's conditions on the gain and the contrast in 49% of
  made-up worlds, one of 1.3° (the size fitted on the development dates) in 10%
  ([post hoc D](#what-could-this-test-have-seen-post-hoc)). Read the other way, the
  later dates speak against an average extra turn above about 0.75° as filed, and above
  about 4.25° with nothing left out.

*Replaced on 26 December 2026 after a second review:* the cue "made the forecast
[…] **worse**" and "after an own coda the whale turned *less* than the rival
expected". Both hold only after the first 10 minutes, and there a contrast as low
as −3.31° comes in about 10% of random shifts. The lead about later codas is now under
[Codas that come later](#codas-that-come-later-post-hoc).

## The question and why this outcome

When the tag wearer starts a coda (S19A `Focal` = 1) in (t − 5, t], does its
body reorient more over (t, t + 10] than its own prior reorientation, body
activity, depth, vertical speed, posture, calling history, heard calls and
elapsed time predict? [Plan](../../experiments/caller-own-reorient/plan.md),
committed before any score (`322a76f4c`).

The outcome is the **angle of the rotation of the whole body** between two
1-s windows, from the tag-frame accelerometer `A` and magnetometer `M` of
Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) (a TRIAD frame from
gravity and the horizontal magnetic direction). It does not depend on how the
tag sits on the whale as long as the tag stays put, so the frame drift of
[drifting-posture](../../discoveries/drifting-posture.md) cannot touch it, and it
is defined at any pitch. This removes two measurement limits of T-1938 (1,819 grid
times abstained at steep pitch against 2,413 scored, 115b off by 74°). Records were
opened through [`tools/s06.py`](../../tools/s06.md) with the default repair
(`faults,end,compass`).

## Steps and results

| Step | Dates | Points (cue +) | Result |
| --- | --- | --- | --- |
| Development, leave one date out | 7 | 3,015 (885 C1; 78 C3) | C1 −0.636 deg², 4/7; C3 −0.623, 3/7. Neither positive, so the default C1 was frozen (`ef2cd0ae0`) before any later date was loaded (by commit order) |
| Later dates, frozen models | 4 scored of 5 with points | 677 (176) | **gain −1.159 deg², 1/4 dates; contrast −3.31°** |
| Rotation null, 999 draws (own-coda times shifted within each tag's covered time) | same | | gain null mean +0.33, p = .898; contrast null mean −0.28, p = .882 |
| Future placebo (own coda in (t + 10, t + 15]) | same dates | | **+5.141 deg²** |

C1 is any own coda. C3 is an own coda after at least 60 s without one. That is the
onset of calling which T-1938 named as its next test. Here it was tried only on the
development dates (78 cue points, −0.623 deg², contrast +0.12°), without the quiet
moments matched on prior turning that T-1938 asked for. It gave no support there and
was not scored on the later dates.

Per later date (gain deg² / contrast °): 2015-04-01 (091b) −0.69 / −6.18;
2015-04-10 (100a, 100b) −1.47 / −4.42; 2016-04-12 (103a) −3.22 / −3.83;
2016-05-12 (133a) +0.75 / +1.19. 2015-04-07 (097a) had 2 cue points and was not
scored. Mean outcome on development dates 13.7° to 30.2° per 10 s. Pass
conditions: 3+ dates yes; gain > 0 no; gain p ≤ .05 no; contrast no; placebo
below half the gain no. **Verdict by the plan rule: NOT HELD** (mean gain ≤ 0).

Sensitivities (do not change the verdict, all in
[held.txt](../../experiments/caller-own-reorient/held.txt)): every leave-one-date-out
mean stays negative (−0.47 to −1.79); one tag per date −0.76 (2/4); without the
four later tags whose whale also wears a development tag −2.64 (0/3); without
the 92 cue points whose own coda has a heard coda within 1 s −1.08 (1/4). Points
shallower than 10 m: +2.62 on the only date with at least five such cue points (24 on
2015-04-10); 10 m or deeper: −1.79 (1/4). The shallow value is one date and was not a
plan criterion. All of these leave out the first 10 minutes.

**Separate recount** ([check.py](../../experiments/caller-own-reorient/check.py),
[output](../../experiments/caller-own-reorient/check.txt)): pandas and scipy
`Rotation.align_vectors` instead of the explicit frame, a different ridge
solver and a coarser null (each later tag's cue and own-history columns rolled
by a whole number of grid steps, 499 draws, other generator). It gives the
same points (3,015 and 677, 176 cue), the same per-date gains and contrasts,
the same placebo (+5.141), null p .948 (gain) and .960 (contrast), and the
same verdict. It was written after the later-date result. *Extended after the second
review:* it now checks the input checksums and repeats the development choice (C1
−0.636, C3 −0.623), the count of double credits and the variants of post hoc A and B
that are quoted in the text, with the same gains. Its coarser null gives other p values
there, for example .532 (gain) and .634 (contrast) with no minutes dropped, against .408
and .480 in posthoc.txt.

**Measurement check** (same file). On 1,395 development points level
(|pitch| < 30°) throughout, the A/M angle and the published heading change
rank together (Spearman 0.60). The A/M angle is larger (median 13.3° against
4.3°). It also counts rolling, pitching and the accelerometer's dynamic part; how
much each adds was not computed.

## The first 10 minutes (post hoc)

The plan drops points in the first 600 s after tag-on because this was "the main
doubt about T-1938's 115b". Tag 115b (2016-04-24) is a **later** date, and its gain
in T-1938 was known when the plan was written. So one rule of this study came from a
later-date result. The rule takes out every point of 115b (50 to 295 s after tag-on)
and of 134a (2016-05-13, 15 to 530 s), and leaves 097a below the five cue points
needed. In T-1938 those first two dates gave the two largest gains (+10.15 and
+1.84). The rule therefore works against the cue, not for it, and it decides the sign.
[posthoc.py](../../experiments/caller-own-reorient/posthoc.py), part A
([output](../../experiments/caller-own-reorient/posthoc.txt)), everything else as
filed, 999 rotations:

| Seconds dropped after tag-on | Later points (cue) | Gain, deg² | Dates + | p | Contrast | p |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **600, the plan** | 677 (176) | −1.159 | 1/4 | .898 | −3.31° | .882 |
| 300 | 758 (195) | −0.378 | 3/6 | .796 | −3.45° | .904 |
| 120 | 832 (213) | −0.551 | 3/6 | .859 | −3.91° | .893 |
| 0 | 868 (227) | **+0.760** | 4/7 | .408 | −0.47° | .480 |
| 0 on later tags only, models as filed | 868 (227) | +0.737 | 4/7 | .412 | −0.39° | .478 |

- **The plan's rule prints NOT HELD in every row**, and the development dates would
  have frozen C1 in every row.
- With nothing dropped, 2016-04-24 gives +3.91 and 2016-05-13 +7.05. The four dates
  of the filed run give −1.84 on average, the three added dates +4.23.
- What the first minutes contain was not tested. T-1938 names a response to tagging
  and a tag still settling, and calling itself is not excluded.
- **T-1938 and this study do not disagree on the same dates.** Only 2015-04-01 and
  2015-04-10 were scored in both. T-1938 has −0.78 and +0.11 there, this study −0.69
  and −1.47. On the four dates T-1938 scored, this design with nothing dropped gives
  +1.92. *Replaced:* "with heading (T-1938) the gain was positive […]; with a
  frame-free angle, no pitch abstention and the first 10 min removed, it is negative."
  That left out that the two means come from different dates.

## Codas credited to both wearers (post hoc)

[The date rules](../../experiments/README.md#which-recordings-count) say that a
study assigning calls to wearers must exclude disputed credits. **The plan and the
scorer did not**, and the first version of this page counted them on the later pairs
only. With the rule of [companion-regular](../current/companion-regular.md) (same
click count, first four gaps within 1 ms, a clock offset shared with another pair),
**102 own codas are credited to both wearers**: 74 on 119a/b (of 113 own codas), 16
on 090a/b and 12 on 091a/b. T-1938 counted the same 102. They are the cue of 69 of
885 development cue points, **53 of the 86 on 2014-04-29**, and of 5 of the 176 later
ones.

| These codas | Development C1 | Development C3 | Later gain, deg² | p | Contrast |
| --- | ---: | ---: | ---: | ---: | ---: |
| As filed: own on both tags | −0.636 (4/7) | −0.623 (3/7) | −1.159 (1/4) | .898 | −3.31° |
| Not counted as own | −0.147 (5/7) | −0.735 (3/7) | −1.660 (1/4) | .876 | −3.23° |
| Points left out when it is the cue | −0.273 (4/7) | −0.856 (3/7) | −1.651 (1/4) | .891 | −3.41° |
| Points left out when one starts in the last 60 s | −0.460 (5/7) | −0.686 (3/7) | −1.352 (1/4) | .883 | −3.37° |
| Not counted as own, and no minutes dropped | +0.015 (4/7) | −0.739 (3/7) | +1.303 (4/7) | .362 | −0.50° |

C1 stays the frozen cue and the plan's rule prints NOT HELD in every row. The filed
run stays as the result, and the second row is the one that follows the repository's
rule.

## Codas that come later (post hoc)

A coda the wearer made 10 to 15 s **later** (the planned placebo) improved the same
forecast by +5.14 deg². This is not a new lead, and it is not a finding.

- **Seen before.** In T-1938 the later coda also gained more than the real cue (+3.57
  against +2.83). [Heard call](../current/heard-call.md) reported more swing of the
  body before the wearer's own codas than after them (scores 68.4% and 66.7%). All
  three use the same recordings.
- **Against the rotation null** (chosen after the value was seen): gain p .024,
  contrast +5.22°, p .026. On the development dates the gain is +1.04 on 4 of 7 dates.
- **One date carries most of it.** 2016-04-12 gives +11.82, the others +2.28, +1.74
  and +4.73. Without it the gain is +2.91 and the contrast +1.32°. On 2015-04-01 the
  contrast is negative (−1.77°) although the gain is positive.

The clicks of these codas cannot cause the turn, because they start after the outcome
window ends. Moving first and then calling is one possible order. Restless spells in
which a whale does both are another, and nothing here separates them.

*Replaced:* "so in these data reorientation goes with *coming* calls more than with
calls just made", and the statement that this placebo "has no null and its development
value was not reported".

## What could this test have seen? (post hoc)

Part D of the same script. In each of 400 made-up worlds every tag's own codas are
shifted once, so that no link is left. A fixed extra turn is added to the outcome at
the new cue points, and the plan's five conditions are applied (199 rotations each).

| Extra turn after every own coda | Conditions 1 to 4 met | All five (HELD) | Rule prints NOT HELD |
| ---: | ---: | ---: | ---: |
| 0° | 3% | 2% | 79% |
| 1.3°, as fitted on development dates | 10% | 5% | 64% |
| 3° | 23% | 12% | 42% |
| 5° | 49% | 22% | 17% |
| 8° | 86% | 35% | 1% |
| 12° | 100% | 34% | 0% |

- **NOT HELD is also the usual answer to a small real effect.** The sign says little
  too: with no effect the mean gain is at or below zero in 40% of worlds, with 1.3° in
  23%.
- **The placebo condition would have blocked most real effects.** Even a turn of 12°
  passes the whole rule in only 34% of worlds, though it meets the first four conditions
  in 100%.
- **How large an average extra turn do the later dates speak against?** Above about 0.75°
  as filed and above about 4.25° with nothing dropped (one-sided 5%, same null; tried in
  steps of 0.25°, and other random draws move it by about one step). This limit, too,
  hangs on the first 10 minutes.

## Data checks before scoring

- **Pre-scoring counts** (printed before any model, in held.txt): later points
  per date 157, 30, 179, 218, 93; share with an angle above 30°: 0.24 to 0.40
  per date, so there was enough reorientation to forecast on every date.
- **Abstentions.** Later: 193 grid times in the first 10 min after tag-on, 174
  after the clock skip of 091a (all of 091a's covered time lies after 6,432 s,
  so **091a gives no point**). 115b and 134a give no point: all their grid times fall
  in the first 10 min after tag-on. 133b was left out by the plan (magnetometer).
  Development: 139 first-10-min, 36 clock-skip (078c), 93 edge.
- **Rows on two tags.** Each tag is scored on its own clock; a coda seen on two
  tags is a cue where it is credited to the wearer. Codas credited to both wearers
  are treated [above](#codas-credited-to-both-wearers-post-hoc). The scorer's own
  check covers the later pairs only: 12 codas on 091a/b, and dropping their cue points
  changes −1.16 to −1.11.
- **A check changed without a note.** The plan promised to count later cue points in
  excerpts listed on both tags. The scorer matched single codas instead and added the
  sensitivity just quoted, which the plan does not list. The promised count, made
  afterwards: 34 of 49 cue points of 091b lie in an excerpt that overlaps one of 091a.
  For 100a/b no shared clock offset was found.
- **Clock join.** S19A `TsTo` is read on the S06 file clock (the T-1938
  convention). No partner search, so no unmatched rows.

*Replaced:* "Sentences above that explain a number were each computed by score.py or
check.py". The grid times of 091a, 115b and 134a were not printed by either (now in
posthoc.txt, part E), and the reason given for the larger A/M angle was not computed.

## Reading

- No gain from the wearer's own coda was found on these dates, with or without the
  first 10 minutes. The rule would often have missed an extra turn of a few degrees. The
  dates speak against an average one above about 0.75° (as filed) or about 4.25° (nothing
  dropped), not against a smaller one. *Replaced:* "The planned test fails
  clearly: the own coda carries no information about the next 10 s of whole-body
  reorientation beyond the wearer's motion and context; if anything the wearer moves
  less than expected just after calling."
- Next: codas and body movement of new tag deployments, with disputed credits left out
  from the start, the first minutes treated by a rule set without these dates, enough
  codas for a turn of a few degrees, and turning before a coda planned as its own
  question.

## Limits

- **Reused dates.** All later dates were scored before by other studies
  (T-1938 with the same cue and split, W02 later dates, F04, heard-call and
  this owner's #3255, #3270). Under the rules of
  [experiments/README](../../experiments/README.md#which-recordings-count) even a pass
  could have been only a sensitivity check. *Replaced:* "They were not used to choose
  anything here". The cue and the models were fixed without them, the 10-minute rule
  was not. The plan says the same in three places (its known limit, its split table
  and "The later dates choose nothing here"); a note there corrects it.
- **Small sample.** 677 later points from 6 tags on 5 dates, 176 cue points.
  Overlapping outcome windows (10 s on a 5 s grid); the date is the scoring unit.
- **Same whales.** TBB, SOPH and JOCASTA wear tags in both splits; dropping
  them makes the gain more negative (first 10 minutes left out).
- **Tag slips.** A tag that moves on the whale inside a window counts as a turn.
  Drifting-posture saw 21 jumps of 10° or more between dives, on 14 tags. Slips were
  not screened here.
- **Outcome noise.** The A/M angle includes dynamic acceleration (strokes) and
  any magnetic disturbance. Body activity `dyn` is in the rival, but a small
  true effect could be masked.
- **Credits.** `Focal` = 1 can be wrong, which can dilute a real cue.
- **Placebo condition.** Condition 5 (placebo below half the real gain) cannot
  be met by any positive placebo when the real gain is negative, so it carries
  no information in the filed run.
- **Null.** The rotation null keeps heard codas at their real times and
  applies the ≥ 5 cue-point rule to each draw, so a draw may score a slightly
  different set of dates than the observed run (097a can enter).
- **Recount scope.** check.py does not repeat the sensitivities, the test of the
  placebo or the planted turns, and it shares the S06 repair code (`tools/s06.py`)
  with the scorer.
- **Rival covariates.** `abspitch` and `absroll` come from the published, unrepaired
  frame. On 106b, 114b and 119b (development) the compass repair computes both anew.
  They are rival inputs only.
- **Timeline.** The plan, the freeze and the later-date result were committed within
  five minutes (12:30, 12:32 and 12:35 on 26 December 2026). Git shows their order,
  not when code was run.

## Errors in the frozen plan

The plan keeps its text, with a dated note below it. "1,819 of 2,232 grid times" should
be 1,819 of 4,232. "Same 23 checksums" should be 22 (the 23rd is 133b). "#642" is the
track of #1537. Its reason (b), T-1938's development gain of +0.129 deg², is the
published value; with the S06 records repaired it is −0.558 on 4 of 7 dates
([T-2646](../../experiments/all-repairs/README.md)). The scorer shifts the 5-point
depth median so that it uses past samples only, as T-1938 did; the plan does not say so.

## Related work

- [T-1938 caller-own-turn](../current/caller-own-turn.md) (merged, @aklto):
  same split and cue, net published heading; inconclusive. This study replaces
  heading by the frame-free angle and removes pitch abstention and tag-on minutes.
  With the records repaired T-1938's later gain is +1.79, p .137
  ([T-2118](../../experiments/compass-audit/README.md)).
- [#1943 unanswered-turn](unanswered-turn.md) (merged, @aklto): the wearer's heading
  change over 30 s after its own coda, when no other voice replied within 3 s against
  when one did. Not supported, underpowered. Four tag pairs searched, all used here
  too (119a/b, 078a/c, 090a/b, 091a/b).
- [Heard call](../current/heard-call.md) (merged, #429): body swing around heard and
  own codas on all 14 dates, as strong before as after.
- [T-2817 own-move-summary](../current/own-move-summary.md) (merged guide): what
  foretells a sperm whale's own next move. Its line on turns and the whale's own coda
  ("undecided") stands.
- #3255 (open, @aklto): own coda → pitch variability (stroke intensity); not held.
- #3270 (open, @aklto): deep own coda → change of vertical speed; not held.
- #1537 (open, @kh3000, track T-642): a heard steady coda beat → the wearer's
  next rotation (listener, not caller).
- #3189 (open, @SeiOkami): an outside (heard) coda mark → a faster ongoing
  turn; listener side, published heading. #3214 (open, @SeiOkami): an outside
  coda → a brief interruption of descent; listener, depth. #3229 (open,
  @SeiOkami): coda-opening compression → return to the surface (diving
  outcome). Here the coda is the wearer's own and the outcome a frame-free
  angle.
- [pulse-turn-5s](pulse-turn-5s.md) (listener reorientation after pulses).
