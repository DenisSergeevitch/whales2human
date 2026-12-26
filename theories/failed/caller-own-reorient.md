# Does a whale's whole body turn more after its own coda? (caller-own-reorient)

**Status: not held (failed).** Stage 3 (Caller), check "held" aimed at, **not
passed**. Owner @aklto with Claude Code (Opus 5.5). The progress bar and the
README table do not change.

**Result.** On the later S19A dates, adding "the wearer started a coda in the
past 5 s" to a frozen movement rival made the forecast of the wearer's
whole-body reorientation over the next 10 s **worse**: mean gain −1.16 deg²,
positive on 1 of 4 scored dates; after an own coda the whale turned *less*
than the rival expected (level-free contrast −3.31°). The rotation null gave
p = .90. Development data had already failed to support the cue (−0.64 deg²,
4/7 dates), and the plan's default froze it anyway. A coda the wearer made 10
to 15 s **later** (placebo) improved the same forecast by +5.14 deg², so in
these data reorientation goes with *coming* calls more than with calls just
made.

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
tag sits on the whale, so the frame drift of
[drifting-posture](../../discoveries/drifting-posture.md) cannot touch it, and it
is defined at any pitch. This removes the two measurement limits of the closest
merged study, [T-1938 caller-own-turn](../current/caller-own-turn.md) (net
published heading, 1,819 grid times abstained at steep pitch against 2,413 scored, 115b off
by 74°). Records were opened through [`tools/s06.py`](../../tools/s06.md) with
the default repair (`faults,end,compass`). The first 10 min after tag-on were
dropped (T-1938's dominant later tag was a coda train in the first two minutes).

## Steps and results

| Step | Dates | Points (cue +) | Result |
| --- | --- | --- | --- |
| Development, leave one date out | 7 | 3,015 (885 C1; 78 C3) | C1 −0.636 deg², 4/7; C3 −0.623, 3/7. Neither positive, so the default C1 was frozen (`ef2cd0ae0`) before any later date was loaded |
| Later dates, frozen models | 4 scored of 5 with points | 677 (176) | **gain −1.159 deg², 1/4 dates; contrast −3.31°** |
| Rotation null, 999 draws (own-coda times shifted within each tag's covered time) | same | | gain null mean +0.33, p = .898; contrast null mean −0.28, p = .882 |
| Future placebo (own coda in (t + 10, t + 15]) | same dates | | **+5.141 deg²** |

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
the 92 cue points whose own coda has a heard coda within 1 s −1.08 (1/4);
without the double-credited codas −1.11. Points shallower than 10 m: +2.62
on the single date with five such cue points; 10 m or deeper:
−1.79 (1/4). The shallow value is one date and was not a plan criterion.

**Separate recount** ([check.py](../../experiments/caller-own-reorient/check.py),
[output](../../experiments/caller-own-reorient/check.txt)): pandas and scipy
`Rotation.align_vectors` instead of the explicit frame, a different ridge
solver and a coarser null (each later tag's cue and own-history columns rolled
by a whole number of grid steps, 499 draws, other generator). It gives the
same points (3,015 and 677, 176 cue), the same per-date gains and contrasts,
the same placebo (+5.141), null p .948 (gain) and .960 (contrast), and the
same verdict. It was written after the later-date result.

**Measurement check** (same file). On 1,395 development points level
(|pitch| < 30°) throughout, the A/M angle and the published heading change
rank together (Spearman 0.60). The A/M angle is larger (median 13.3° against
4.3°) because it also counts rolling and pitching and the accelerometer's
dynamic part.

## Data checks before scoring

- **Pre-scoring counts** (printed before any model, in held.txt): later points
  per date 157, 30, 179, 218, 93; share with an angle above 30°: 0.24 to 0.40
  per date, so there was enough reorientation to forecast on every date.
- **Abstentions.** Later: 193 grid times in the first 10 min after tag-on, 174
  after the clock skip of 091a (all of 091a's covered time lies after 6,432 s,
  so **091a gives no point**). 115b and 134a give no point: all their grid times fall in the first 10 min
  after tag-on. 133b was left out by the plan (magnetometer).
  Development: 139 first-10-min, 36 clock-skip (078c), 93 edge.
- **Rows on two tags.** Each tag is scored on its own clock; a coda seen on two
  tags is a cue only where it is credited to the wearer. Double credit (own on
  both tags of a later pair, same click count, all ICIs within 2 ms, within 5 s
  of the pair's median offset): 12 codas, all on 091a/b. 091a has no point, so
  at most the 6 on 091b touch the score; dropping them changes −1.16 to −1.11.
- **Clock join.** S19A `TsTo` is read on the S06 file clock (the T-1938
  convention). No partner search, so no unmatched rows.
- Sentences above that explain a number were each computed by score.py or
  check.py, except two descriptive statements labelled as readings below.

## Reading

- The planned test fails clearly: the own coda carries no information about the
  next 10 s of whole-body reorientation beyond the wearer's motion and context;
  if anything the wearer moves less than expected just after calling.
- *Reading, not a test:* the large placebo gain says that reorientation in
  (t, t + 10] goes with calls that start 10–15 s later. Moving, then calling, is
  one possible order. It was not planned and the dates are reused; it is a lead
  for a future plan, not a finding. A coda's own clicks cannot cause it: the
  placebo codas start after the outcome window ends.
- This and T-1938 together: with heading (T-1938) the gain was positive but not
  significant and carried by one early descent; with a frame-free angle, no
  pitch abstention and the first 10 min removed, it is negative.

## Limits

*Added post hoc after review (verdict unchanged):*

- **Placebo condition.** Condition 5 (placebo below half the real gain) cannot
  be met by any positive placebo when the real gain is negative, so it carries
  no information here. The placebo gain has no null and its development value
  was not reported; read it only as a lead.
- **Null.** The rotation null keeps heard codas at their real times and
  applies the ≥ 5 cue-point rule to each draw, so a draw may score a slightly
  different set of dates than the observed run (097a can enter). Both make the
  null differ a little from the observed design; neither can turn a negative
  gain into a pass.
- **Recount scope.** check.py recomputes points, gains, contrasts, placebo,
  a null and the verdict, but not the sensitivities, and it shares the S06
  repair code (`tools/s06.py`) with the scorer.
- **Wording.** "Does not forecast" means no evidence of a gain on 677
  overlapping points from 4 reused dates; a small effect is not excluded.

- **Reused dates.** All later dates were scored before by other studies
  (T-1938 with the same cue and split, W02 later dates, F04, heard-call and
  this owner's #3255, #3270). They were not used to choose anything here,
  but under the rules of
  [experiments/README](../../experiments/README.md#which-recordings-count) they
  could have given only a sensitivity check. The failure needs no such caveat.
- **Small sample.** 677 later points from 6 tags on 5 dates, 176 cue points.
  Overlapping outcome windows (10 s on a 5 s grid); the date is the scoring unit.
- **Same whales.** TBB, SOPH and JOCASTA wear tags in both splits; dropping
  them makes the gain more negative.
- **Outcome noise.** The A/M angle includes dynamic acceleration (strokes) and
  any magnetic disturbance. Body activity `dyn` is in the rival, but a small
  true effect could be masked.
- **Credits.** `Focal` = 1 can be wrong, which dilutes a real cue.
- **Rival covariates** `abspitch` and `absroll` come from the published,
  unrepaired frame (both from one frame, not mixed with the repaired pitch).
  They are rival inputs only.

## Related work

- [T-1938 caller-own-turn](../current/caller-own-turn.md) (merged, @aklto):
  same split and cue, net published heading; inconclusive. This study replaces
  heading by the frame-free angle and removes pitch abstention and tag-on minutes.
- #3255 (open, @aklto): own coda → pitch variability (stroke intensity); not held.
- #3270 (open, @aklto): deep own coda → change of vertical speed; not held.
- #1537 (open, @kh3000, track T-642): a heard steady coda beat → the wearer's
  next rotation (listener, not caller). *Corrected post hoc after review:* the
  plan cites it as "#642", which is its track ID, not its PR number.
- #3189 (open, @SeiOkami): an outside (heard) coda mark → a faster ongoing
  turn; listener side, published heading. #3214 (open, @SeiOkami): an outside
  coda → a brief interruption of descent; listener, depth. #3229 (open,
  @SeiOkami): coda-opening compression → return to the surface (diving
  outcome). Here the coda is the wearer's own and the outcome a frame-free
  angle. *Added post hoc after review.*
- [pulse-turn-5s](pulse-turn-5s.md) (listener reorientation after pulses).
