# Plan: does a whale's own coda at depth forecast its next climb? (caller-own-climb)

Owner: @aklto (contributor of this run; correct at submission if different). Agent: Claude Code (Opus 5.5) chose the
question, wrote this plan, the scorer and the check. Written 2026-12-25, before any outcome of this
study was computed on any date.

## Stage and check

Stage 3 (Caller), check **held** (currently found only). The check passes only if the verdict below
is **HELD**: the cue chosen on the seven development dates adds to the rival on the later dates by
every condition of the verdict rule.

**Known limit stated before scoring.** The later S19A dates (from 2015-04-01) are listed as already
scored in [Which recordings count](../README.md#which-recordings-count), and the maintainer ruled in
[#876](https://github.com/DenisSergeevitch/whales2human/pull/876) that a test on them is a
sensitivity check. sw103a (2016-04-12) is not on that list but has been used by other studies. No
other public collection pairs caller-credited codas with depth (searched in
[caller-own-turn](../../theories/current/caller-own-turn.md#next-test), the data lanes #1949, #1950 and
[SOURCES](../../SOURCES.md)). So this study holds out the dates from fitting and selection only. If
the maintainer keeps the #876 reading, even a HELD verdict will be reported as a held-out sensitivity
check and the bar will not move. We say this now so that the result cannot change the reading.

## Question

At a moment when the tag wearer is at least 20 m deep, does its own coda in the past 5 s forecast
how its vertical velocity changes over the next 30 s (does it start or speed up a climb, or keep
descending), beyond its own prior vertical speeds, depth, pitch, change of pitch, roll, maximum depth
and time since it was last near the surface, its own earlier calling, the codas it hears and the
elapsed time of the coda bout?

- **Acoustic distinction:** own coda (S19A `Focal` = 1) starting in (t − 5, t] versus none. Variant
  C2: own coda with a fast W02 opening (first four inter-click intervals sum < 0.5 s, ≥ 5 clicks).
- **Prediction time:** t, on a 5 s grid. **Caller = recipient:** the tag wearer.
- **Behavior:** change of vertical velocity, y = v₊ − v₀, ascent positive, in m/s.
  v₀ = (d(t − 10) − d(t)) / 10; v₊ = (d(t + 2) − d(t + 32)) / 30. Horizon 32 s.
- **Unit of comparison:** grid points pooled within a date; the **date** is the scoring unit.
- **Expected direction:** toward a climb (y above the rival's forecast). Reason given before any
  score: codas at depth are thought to go with rejoining the group at the end of a dive (Watwood et
  al. 2006, *J. Anim. Ecol.* 75:814; Whitehead 2003). This is weak. The score is squared error and does
  not depend on the sign; the level-free contrast below is one-sided in the sign of the coefficient
  frozen on development data.
- **Strongest competing explanation:** the coda only marks a phase of the dive (codas at depth are
  made in transit, during descent or ascent, as [T-362](../../theories/current/deep-rise.md) found
  pooled over all tags) that depth, vertical speed, time since the surface and maximum depth already
  carry. Second rival: calling and climbing co-occur in restless periods without the call leading;
  the future placebo tests this. Third: annotation coverage differs by depth.

## Data and splits

- [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table (`TsTo`, `Focal`, `nClicks`,
  `ICI1`–`ICI4`), SHA-256 `17b37605…069856` (checked by the scorer, as in
  [caller_own_turn.py](../caller_own_turn.py)). `TsTo` is taken as seconds on the tag's movement
  clock, as in caller_own_turn.py.
- [S06](../../SOURCES.md#s06-depth-and-posture) v2 prh files, checksums as in caller_own_turn.py,
  opened with [`tools/s06.py`](../../tools/s06.py) `loadmat` with its default repairs
  (`faults,end,compass`, accelerometer blamed): pressure faults bridged, the record ends where the tag
  came off, the sign error of 106b, 114b and 119b turned. **Pitch drift** ([drifting
  posture](../../discoveries/drifting-posture.md)) is **not** repaired: `put_right` is not used.
  Absolute pitch carries that drift (≤ 20° in most dives); the 10 s pitch change and the depth-based
  features do not. Roll has no repair; we use |roll|, which the mirror repair does not change.
  Heading is not used. 115b is kept (only depth and short pitch changes are read); a sensitivity
  drops it.
- **Development (fit and choose):** the seven development dates 2014-04-16, 2014-04-24, 2014-04-29,
  2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31 (tags 106a, 106b, 114a, 114b, 119a, 119b, 061b,
  078a, 078b, 078c, 085a, 090a, 090b).
- **Held out (scored once):** 2015-04-01, 2015-04-07, 2015-04-10, 2016-04-12, 2016-04-24, 2016-05-12,
  2016-05-13 (tags 091a, 091b, 097a, 100a, 100b, 103a, 115b, 133a, 133b, 134a). Tags with no own coda
  are excluded (they cannot carry the cue). All views of one date stay in one split.

## Who qualifies

For each tag, coda bouts are runs of S19A codas (any `Focal`) with gaps ≤ 60 s. Grid times run from
the first multiple of 5 s after a bout's first coda to its last coda + 60 s. A grid time t qualifies
if all of these hold:

1. at least one annotated coda (any caller) starts in (t − 60, t] (annotated coverage; missing
   annotation is not silence);
2. the prh samples for (t − 61, t + 33] lie inside the (repaired) record and are finite;
3. d(t) ≥ 20 m;
4. no listed pressure-fault interval of `tools/s06.py` overlaps (t − 61, t + 33].

Depth d is the prh `p` after a 5-sample running median; d(u) is the sample at floor(10·u).

## Rival features (all known at t)

depth d(t); v₀; v₁ = (d(t − 30) − d(t − 10)) / 20; pitch = mean pitch over (t − 2, t] in degrees
(sign set so that the steepest 60 s descent has negative pitch, as in caller_own_turn.py); dpitch =
that mean minus the mean over (t − 12, t − 10]; absroll = |circular mean roll over (t − 2, t]| in
degrees; maxd = maximum d since the last sample with d ≤ 10 m (or since the record start);
tsurf = log(1 + seconds since that sample); ownhist = own codas starting in (t − 60, t − 5];
heard = codas with `Focal` ≠ 1 starting in (t − 60, t]; elapsed = log(1 + t − start of the bout).

## Model, score and selection

Ordinary least squares with ridge 1e-3 on standardised features (intercept unpenalised), as in
caller_own_turn.py. Score: mean squared error of y. Gain = MSE(rival) − MSE(rival + cue), per date.
A date is scored when it has ≥ 5 cue points. G = equal-date mean gain over scored dates.

**Selection on development only.** Leave one development date out for C1 and C2. Choose the variant
with the larger positive G; if neither is positive, take C1 and expect failure. The choice is
written into the scorer and committed before the first held run, which refuses to run otherwise.
Then fit rival and rival + cue on all development points and freeze both models.

## Held test and controls (all fixed now)

- **Held gain** G on the held dates with the frozen models; count of scored dates with gain > 0.
- **Rotation null**, 999 draws, seed 20261225: shift each held tag's own codas (with their fast
  flags) by one uniform offset in [60, L − 60] s around that tag's covered time (bout start to last
  coda + 60 s, concatenated, length L), recompute the cue and ownhist; heard codas, bouts and
  elapsed stay. p = (1 + #null ≥ G) / (1 + draws).
- **Future placebo:** the same frozen pipeline with the cue replaced by "own coda (same variant)
  starting in (t + 10, t + 15]", fitted on development, scored on the held scored dates.
- **Level-free contrast** (pre-declared because of the level effect seen in caller-own-turn): per
  scored held date, mean rival residual (y − rival forecast) on cue points minus that on non-cue
  points; equal-date mean K. One-sided rotation p in the sign of the frozen cue coefficient, same
  draws.

## Verdict rule

- **HELD** if: ≥ 3 scored held dates, G > 0, gain > 0 on at least ⌈2/3⌉ of scored dates, rotation
  p ≤ 0.05, placebo gain < G / 2, and K has the sign of the frozen coefficient with p ≤ 0.05.
- **NOT HELD** if G ≤ 0 or rotation p > 0.20.
- **INCONCLUSIVE** otherwise, or with fewer than 3 scored held dates.

What would make the prediction fail: G ≤ 0, or a gain that random own-coda placements match
(p > 0.20), or a later coda doing as well as the real one.

## Sensitivities (reported, never change the verdict)

Without each scored date; without 115b; without absolute pitch in rival and cue models; dropping cue
points where a heard coda starts within 1 s of the cue coda (disputed credit); deep only (d ≥ 100 m);
the other compass blame (`S06_COMPASS=mag`, affects only |roll| on dev tags 106b, 114b, 119b).

## Data already examined

Before this plan I had read (not computed) the published results on these dates of
[caller-own-turn](../../theories/current/caller-own-turn.md) (turning after own codas), T-362
([deep-rise](../../theories/current/deep-rise.md): codas at ≥ 50 m come during descents or ascents,
never level, pooled over all tags), W02/F04 (fast openings and long dives) and the pressure-fault and
posture audits. I have not computed the vertical-velocity change after own codas on any date.

## Closest work

- [caller-own-turn](../../theories/current/caller-own-turn.md) (merged, same owner): same design and
  dates, outcome heading change. Here the outcome is vertical velocity, read from pressure only.
- Claims `caller-deep-stay` and `caller-dive-coda-rate` (same owner, not public): own codas and time
  to the surface or 20-min absence. Here the horizon is 30 s and the outcome is the change of
  climb rate, not dive end.
- [T-362 deep-rise](../../theories/current/deep-rise.md): a heard coda and a deep listener rising.
  Here the coda is the wearer's own.
- Open [#2932](https://github.com/DenisSergeevitch/whales2human/pull/2932) and
  [#2935](https://github.com/DenisSergeevitch/whales2human/pull/2935) (@loglapa): a presumed caller's
  vertical travel or final gap and another whale's vertical travel or reversal, on paired tags.
  Listener outcomes; here the caller's own.
- Open [#356](https://github.com/DenisSergeevitch/whales2human/pull/356): W02 fast onset beyond
  continuous descent speed for the 20-min absence. Different outcome and horizon.
- Open [#41](https://github.com/DenisSergeevitch/whales2human/pull/41): another voice's opening and
  the wearer's 5 s vertical-speed variation (listener).

Encounters shared with all of these: the S19A/S06 dates above. The observation that would separate
the rivals: a gain on held dates that rotated own codas and a later placebo coda do not reach.

## Commands

```sh
D="$HOME/whales-data"
python3 -I experiments/caller-own-climb/score.py --retag "$D/S01/retag.csv" --tags "$D/S06" --dev
python3 -I experiments/caller-own-climb/score.py --retag "$D/S01/retag.csv" --tags "$D/S06" --held
python3 -I experiments/caller-own-climb/check.py --retag "$D/S01/retag.csv" --tags "$D/S06"
```

Source files stay outside the repository. No rows are written.
