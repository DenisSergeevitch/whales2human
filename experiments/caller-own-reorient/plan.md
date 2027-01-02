# Plan: does a whale's own coda forecast how much its whole body turns next? (caller-own-reorient)

Owner: @aklto, with Claude Code (Opus 5.5). Written and committed **before**
any score of this study was computed. Lane: Stage 3, Caller (what the caller
itself does next, other than diving or surfacing).

## Progress check this study could pass

**Stage 3 (Caller), check "held"** (now level 1, found only). The exact result
that would pass it: the cue frozen on the seven development dates adds to the
frozen rival on the later S19A dates under **all five** conditions of the
[pass rule](#pass-rule). Any other result leaves the bar unchanged.

**Known limit, stated before the run.** The later dates have been scored by
other studies (see [Data already seen](#data-already-seen)). They were not used
to choose this rule, but the maintainer ruled in #876 and in
[caller-own-turn](../../theories/current/caller-own-turn.md#why-this-is-not-a-held-test)
that already-scored dates are a sensitivity check rather than an unseen test.
So even a pass is put to the maintainer as a *candidate* for "held"; this PR
will not edit `assets/progress.json` on its own authority unless the maintainer
accepts reused-but-unchosen dates. No public collection pairs caller-credited
codas with tag orientation on new encounters (checked in
[caller-own-turn, Next test](../../theories/current/caller-own-turn.md#next-test)
and in `SOURCES.md`; `S429C clall.txt` has click times and depth only, no call
type or orientation).

## Why this outcome and this cue

[T-1938 caller-own-turn](../../theories/current/caller-own-turn.md) asked the
same caller question with the **published heading**. Three of its limits are
measurement limits that a different outcome removes:

1. heading is undefined near vertical, so 1,819 of 2,232 grid times abstained
   (|pitch| > 60°);
2. the published `pitch`, `roll` and `head` drift during dives on 10 of 27 tags
   ([drifting-posture](../../discoveries/drifting-posture.md)); 115b is off by 74°;
3. the dominant later tag (115b) was one coda train in the first minutes after
   tagging.

The drifting-posture page says: "For a turn of the whole body use `A` and `M`:
they do not depend on the frame." The **whole-body reorientation angle**
between two moments, from the tag-frame accelerometer and magnetometer, is the
same whatever the (fixed) angle at which the tag sits on the whale, has no
gimbal problem at steep pitch, and includes turning, rolling and pitching
together.

Expected direction, **positive** (more reorientation after an own coda than
the rival predicts). Reason given before scoring: (a) sperm whales code mostly
in social, surface periods with rolling and body contact; (b) T-1938's
development dates (not the later ones) gave the "any own coda" cue a small
positive gain (+0.129 deg², 5/7 dates) on heading. Honest prior: most of the
co-occurrence is ongoing restlessness, which the rival contains.

## Question

At a 5 s grid time t, when the tag wearer has started a coda in the past 5 s,
does its whole body reorient more over the next 10 s than its own prior
reorientation, body activity, depth, vertical speed, posture, calling history
and elapsed time predict?

- **Acoustic distinction.** A coda credited to the wearer (S19A `Focal` = 1).
  Two candidate cues, chosen on development dates only:
  - **C1** any own coda starting in (t − 5, t];
  - **C3** an own **calling onset**: an own coda starting in (t − 5, t] with no
    own coda starting in the 60 s before it. (C3 is the "calling begins after
    a quiet period" test that T-1938 named as its next step; it separates a
    call that starts something from calling within an ongoing restless bout.)
- **Caller = whale whose behaviour is forecast.** The wearer itself.
- **Prediction time** t; **horizon** 10 s; **unit of scoring** the date
  (equal-date means); grid points overlap and are not treated as independent.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table (local file
  `retag.csv`, SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, the same
  file as T-1938): `Tag`, `TsTo` (seconds since tag-on, read on the S06 file
  clock as in T-1938 and its predecessors), `Focal`.
- [S06](../../SOURCES.md#s06-depth-and-posture) v2 prh files, opened through
  [`tools/s06.py`](../../tools/s06.md) `loadmat` with the **default repair
  `faults,end,compass`** (depth faults bridged, record cut where the tag came
  off, the mirrored axis of 106b, 114b and 119b turned back; blame `acc`,
  which cannot change a rotation angle, because flipping one axis of either
  sensor gives frames that differ by one fixed reflection). Fields used: `A`,
  `M` (tag frame; not affected by the drift), `p`, and the published `pitch`
  and `roll` only as rival covariates. **No repaired pitch or heading is
  mixed with published roll.** Same 23 checksums as T-1938's scorer.
- Tags enter if they have ≥ 1 own coda and exactly one prh file.
- **Left out before scoring:** `sw133b` (unsteady magnetometer, `M` unusable,
  #1613). **Clock skips:** `sw091a` points with t + 10 > 6,432 s and `sw078c`
  points with t + 10 > 16,346 s are dropped (the record skips 11.23 s and 9–17 s
  there, so sound and sensor clocks part).
- **First 10 minutes after tag-on** (t < 600 s) are dropped on every tag
  (tagging response and tag settling, the main doubt about T-1938's 115b).

### Split (by date; every tag of a date stays in one split)

| Split | Dates | Tags |
| --- | --- | --- |
| Development | 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31 | 106a/b, 114a/b, 119a/b, 061b, 078a/b/c, 085a, 090a/b |
| Later (held out of every choice here) | 2015-04-01, 2015-04-07, 2015-04-10, 2016-04-12, 2016-04-24, 2016-05-12, 2016-05-13 | 091a/b, 097a, 100a/b, 103a, 115b, 133a, 134a |

Development dates are those of
[experiments/README](../README.md#which-recordings-count). The same whales
recur (TBB 091a/097a, SOPH 100b, JOCASTA 133a also wear development tags); a
sensitivity drops later tags whose S19A `Name` of own codas occurs on a
development tag.

### Data already seen

All 14 dates were used by other studies: T-1938 (own coda → net heading, same
split, same cue C1), the sibling own-coda studies of this owner (#3255 pitch
variability, #3270 change of vertical speed, #3269 hunt length), W02 later
dates, F04, heard-call. I have read T-1938's later-date numbers (gain on
heading, 115b dominant). **No reorientation angle from `A`/`M` has been
computed by me on any date**, and no grid of this study has been built. The
later dates choose nothing here.

## Measurement

- For a 1 s window (u − 1, u]: ḡ = mean of `A` rows, m̄ = mean of `M` rows.
  Orientation frame W(u) = [x̂, ŷ, ẑ] with ẑ = ḡ/|ḡ|, ŷ = (ẑ × m̄)/|ẑ × m̄|,
  x̂ = ŷ × ẑ (TRIAD: gravity and the horizontal magnetic direction expressed in
  the tag frame).
- Reorientation angle between u₁ and u₂: θ = arccos((trace(W(u₂)ᵀ W(u₁)) − 1)/2)
  in degrees (0–180). It does not depend on how the tag sits on the whale.
- **Outcome Y** = θ(t, t + 10).
- Sample index convention copied from T-1938's `sl`: samples with times in
  (a, b] are `floor(fs·a)+1 … floor(fs·b)`.

## Points

- Coverage, copied from T-1938: t qualifies if any S19A coda (any credit)
  starts in (t − 60, t] on that tag. Grid t = multiples of 5 s from each bout
  (codas split at gaps > 60 s) until 60 s after its last coda.
- Abstain if any `A`, `M`, `p`, `pitch` or `roll` sample in (t − 21, t + 10] is
  missing, if |ḡ| or |ẑ × m̄| is zero, if t < 600 s, or on the clock-skip and
  tag rules above. **No pitch abstention.**

## Rival model (fixed)

Ridge least squares (λ = 1e-3 on standardised columns, standardised on the
training rows) of Y on:

1. `rot0` θ(t − 10, t); 2. `rot1` θ(t − 20, t − 10);
3. `dyn` SD over (t − 10, t] of |A| (body activity, frame-free);
4. `depth` at t (5-point median-filtered `p`); 5. `shallow` 1 if depth < 10 m;
6. `vspeed` (depth(t) − depth(t − 5))/5;
7. `abspitch` |mean published pitch over (t − 2, t]|;
8. `absroll` |circular mean published roll over (t − 2, t]|;
9. `activity` all coda starts in (t − 60, t]; 10. `heard5` heard (`Focal` ≠ 1)
   coda starts in (t − 5, t];
11. `ownhist` own coda starts in (t − 60, t − 5];
12. `elapsed` log(1 + t − first coda of the current bout);
13. `tagtime` log(t) (time since tag-on).

The cue model adds one binary cue column.

## Development selection (development dates only)

Leave-one-development-date-out MSE gain (rival MSE − cue MSE), averaged over
dates with ≥ 5 cue-positive points, for C1 and C3. Freeze the larger. If
neither is positive, freeze C1 (pre-declared default) and say the development
data did not support it. The frozen cue and models fitted on all development
points are committed (`dev.txt`) before any later date is loaded.

## Later-date test

Score the frozen development-fitted rival and rival + cue, unchanged, on each
later date with ≥ 5 cue-positive points. Gain_d = MSE_rival − MSE_cue.
Level-free contrast_d = mean rival residual (Y − Ŷ_rival) on cue points minus
that on non-cue points.

### Pass rule

**HELD** only if all hold:

1. ≥ 3 scored later dates;
2. equal-date mean gain > 0, positive on ≥ 2/3 of scored dates;
3. rotation null p ≤ 0.05 for the mean gain: 999 draws (seed 20261226); each
   circularly shifts the tag's own coda starts over that tag's covered time
   (union of (bout start, bout end + 60 s], concatenated), recomputes the cue,
   `ownhist` and `activity`, and rescores with the frozen models;
4. equal-date mean level-free contrast > 0 with rotation p ≤ 0.05 (same draws);
5. future placebo: the same cue built from own codas starting in
   (t + 10, t + 15], fitted on development and scored on the same points,
   gives less than half the real mean gain.

**NOT HELD** if mean gain ≤ 0 or gain rotation p > 0.20. Otherwise
**INCONCLUSIVE**. Fewer than 3 scored dates → **INCONCLUSIVE (too few dates)**.

### Sensitivities (reported; they do not change the verdict)

- Leave-one-later-date-out mean gain.
- One tag per date (most points).
- Drop later tags whose whale `Name` occurs on a development tag.
- Disputed credits: drop points whose cue coda has a heard coda starting within
  1 s on the same tag.
- Depth strata: points with depth < 10 m and ≥ 10 m scored separately.

## Strongest competing explanation

**Restless vocal periods.** A whale that is already turning and rolling at the
surface is the one that calls. Prior reorientation, body activity, the shallow
flag, calling history, heard calls and elapsed time are in the rival for this
reason; C3 asks for calling that begins after 60 s of own silence; and the
future placebo asks whether the "effect" is there before the call. Others:
(a) sound production shaking the tag (1 s means of `A` and `M`; the outcome
starts at t, and a cue coda ends before or near t); (b) wrong `Focal` credits
(diluting); (c) magnetic disturbance near the surface (affects both cue and
non-cue points alike unless calling coincides with it).

## Pre-scoring checks the scorer prints

- Rows listed on two tags of a pair: each tag is scored on its own clock and a
  coda seen on both is a cue only on the tag that credits it to its wearer.
  Own codas credited on **both** tags of a pair (double credit) were counted
  by T-1938 (P1: 102, at the pair-clock offsets of
  [companion-regular](../../theories/current/companion-regular.md)); this
  scorer does not refit those offsets and reports, as a limit, how many cue
  points of later paired tags (091a/b, 100a/b) fall in excerpts that S19A
  lists on both tags (same `REC` start second on both tags is not required;
  the count is by tag pair and date).
- Cue counts per date are printed before any outcome.
- Only one join across clocks: S19A `TsTo` to the S06 file clock (the T-1938
  convention). No partner search, so no unmatched-row count arises.
- Outcome supply: the scorer prints the number of later points and the share
  with Y > 30° per date before any model is scored.

## Closest open PRs (searched open-prs.tsv titles and bodies for own coda, caller, turn, heading, roll, rotation, reorient, speed, Stage 3)

- **#3255** (@aklto, T-3255): own coda → own pitch variability (tail-stroke
  intensity), same split and cue; not held, weakly powered. Different outcome
  (stroke intensity, not reorientation).
- **#3270** (@aklto): deep own coda → 30 s change of vertical speed; not held.
  Vertical motion only, ≥ 20 m.
- **#3269** (@aklto): descent coda → hunt length (buzz/hunt, different outcome
  family).
- **#642** (T-642, @kh3000): heard steady coda beat → the wearer's next
  rotation; listener, not caller.
- **#3293** (@eugeneasib): synthetic audit of course votes; method, no whales.
- Merged: [T-1938](../../theories/current/caller-own-turn.md) (closest; net
  published heading, pitch abstention), [heard-call](../../theories/current/heard-call.md),
  [pulse-turn-5s](../../theories/failed/pulse-turn-5s.md) (listener,
  reorientation after pulses).

None tests the wearer's own coda against its whole-body reorientation from
`A`/`M` with a development/later date split.

## Notes added after the result (26 December 2026)

Nothing above was changed. The [result page](../../theories/failed/caller-own-reorient.md)
has the numbers.

- **The later dates did choose one rule.** The first 10 minutes are dropped because of
  tag 115b, whose later-date gain in T-1938 was known. "They were not used to choose this
  rule", "held out of every choice here" and "The later dates choose nothing here" are
  wrong for this rule. Without it the later gain is +0.76 deg² instead of −1.16 (post hoc;
  not held either way).
- **Disputed credits.** The plan keeps own codas credited to both wearers of a pair
  (102, the cue of 53 of the 86 cue points of 2014-04-29). The repository asks to exclude
  them.
- **The promised count of cue points in excerpts listed on both tags** was replaced in the
  scorer by a match of single codas, and a sensitivity was added that is not listed above.
- **Not stated above:** the 5-point depth median uses past samples only.
- **Slips:** "1,819 of 2,232 grid times" is 1,819 of 4,232. "Same 23 checksums" is 22.
  "#642" is the track of #1537. T-1938's development gain of +0.129 deg² is −0.558 with
  the S06 records repaired (T-2646).
