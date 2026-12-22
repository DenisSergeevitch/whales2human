# Plan · Does a small caller's coda forecast the wearer rising?

22 December 2026 · @aklto with Claude Code (Opus 5.5) · track [T01](../theories/current/dive-intention.md) (listener stage) · **exploratory** (the recordings and depth records were used before; see below)

This file is committed before the scorer exists. It is not edited after scoring.

## Question

A tag wearer hears another whale's coda. The S19A table gives each coda's
inter-pulse interval (IPI), which scales with head length. Does a heard coda
from a **much smaller** caller (IPI at least 0.6 ms below the wearer's own
signature, calf or juvenile sized) forecast the wearer's vertical
displacement over the next 30 s **differently from a heard coda from an
adult-sized caller**, beyond the wearer's own depth, recent vertical speed,
pitch, own calling and bout activity?

Both arms have a heard coda, so "a call happened" and much of the bout
context are held fixed. Only the caller's size class differs.

**Expected direction:** after a small caller's coda the wearer moves up
(smaller depth at t+30) relative to the baseline forecast. Females in
Dominica units attend to calves, and calves stay near the surface.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table
  (`retag.csv`, SHA-256 `17b37605…9856`, as in
  [heard_coda_surfacing.py](heard_coda_surfacing.py)): `Tag`, `TsTo`,
  `Duration`, `Focal`, `IPI1`–`IPI40`.
- [S06](../SOURCES.md#s06-depth-and-posture) v2 prh files (`p`, `pitch`,
  `fs`), same file selection, depth filter, pitch sign rule and release cuts
  as `heard_coda_surfacing.py`. `TsTo` is seconds since tag on, the prh clock.

## Definitions (fixed now)

- **Coda IPI** = median of the coda's non-zero `IPI1..IPI40` (ms). Valid if
  0.8–4.5 ms; other heard codas count for activity but never set the cue.
- **Wearer signature** = median IPI of the tag's `Focal`=1 codas. A tag needs
  ≥10 `Focal`=1 codas and ≥1 `Focal`=0 coda and a unique prh file.
- **Heard coda** = `Focal`=0 row. Its information time is its end,
  `TsTo + Duration`.
- **Small** heard coda: valid IPI ≤ signature − 0.6 ms.
- **Anchor**: go through a tag's heard codas by end time; accept a heard coda
  end time t if it is ≥30 s after the previous accepted anchor on that tag.
  So the 30 s outcome windows on one tag never overlap.
- **Eligible anchor**: depth finite over [t−30, t+30], 2 m ≤ depth(t) ≤ 300 m,
  pitch finite over (t−2, t].
- **Cue S** = 1 if any heard coda ending in (t−10, t] is small, else 0.
- **Outcome Y** = depth(t+30) − depth(t), metres (negative = rose).
- **Baseline features at t**: depth(t); v5 = (depth(t) − depth(t−5))/5;
  v30 = (depth(t) − depth(t−30))/30; mean pitch over (t−2, t]; own = any
  `Focal`=1 onset in (t−10, t]; activity = all coda onsets in (t−60, t];
  nheard = heard codas ending in (t−10, t].
- **Model**: ordinary least squares with intercept (ridge 1e-6 on
  standardized features), baseline vs baseline + S.

## Score and comparison

- **Leave one date out.** Fit on all other dates, predict the held-out date.
  All tags of a date stay together.
- **Scored date**: ≥3 anchors with S=1 and ≥3 with S=0 on that date.
- **Gain** per date = MSE(baseline) − MSE(baseline + S), in m². G = mean over
  scored dates (equal date weight). Also report G relative to the
  equal-date baseline MSE.
- **Rotation null (999 draws, seed 20261222)**: within each tag, circularly
  shift the S labels along that tag's time-ordered anchors by a random offset
  (1 … n−1). This keeps per-tag prevalence and the run structure of small
  calls, and breaks their alignment with movement. Refit, recompute G.
  p = (1 + #null ≥ G)/(1 + draws).
- **Already started (pre-trend placebo)**: same anchors and S, outcome
  depth(t) − depth(t−30), features measured at t−30 (depth, v5, v30, pitch,
  own, activity, nheard all taken at t−30). Anchors need depth finite back to
  t−60. G_pre computed the same way.

## Verdict rule

- Fewer than 3 scored dates: **INCONCLUSIVE**.
- **SUPPORTED (exploratory)** if all hold: G > 0 and G ≥ 1% of baseline MSE;
  gain positive on ≥ ⌈2/3⌉ of scored dates; the S coefficient fitted on all
  anchors is negative (rise); rotation p ≤ 0.05; G_pre < G/2.
- **NOT SUPPORTED** if G ≤ 0 or p > 0.20.
- Otherwise **INCONCLUSIVE**.

## Sensitivities (reported, do not change the verdict)

1. Delete each scored date and refit (2015-03-02 holds most small calls).
2. Small threshold 0.4 and 0.8 ms.
3. One tag per date (most anchors).
4. Ignore heard codas within 2 s of a wearer coda (possible echo or
   mislabel).
5. Anchors at depth(t) ≥ 10 m only.
6. Per-date mean Y by S, raw (descriptive).

## Strongest rival

Small callers (calves) stay near the surface, so their codas are annotated
when the wearer is close to them and shallow. The wearer may already be
rising toward them before the coda. Depth, v5, v30 and pitch are in the
baseline; the pre-trend placebo checks whether S "predicts" the past 30 s as
well. Neither excludes that the wearer and calf are simply in the same
place for another reason (shared situation), and IPI can be misread on
far or overlapped codas ([#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
estimates ~22% wrong non-wearer IPIs on one S19A tag).

## Data already examined

- By this owner on these tags: W02 excursions (#876), depth-bound credits
  (#877), the heard-coda surfacing test ([T-1174](../theories/failed/heard-coda-surfacing.md)),
  all using S06 depth. So depth behaviour is not unseen: **exploratory**.
- Before this plan: a cue-only census (no movement read) of heard-coda IPI
  against each wearer's signature. Heard codas ≥0.6 ms below signature:
  061b 170, 085a 46, 103a 29, 078a 20, 091a 8, 078c 6, 119b 6, others ≤5.
  The 0.6 ms threshold and the 30 s horizon were chosen after this census,
  not after any outcome.
- Every date here is already listed as used under
  [which recordings count](README.md#which-recordings-count) or by earlier
  listener tests. No confirmation is possible from this sample.

## Related open work (searched the open-PR list for IPI, pulse spacing, calf, size, listener depth)

- [#353](https://github.com/DenisSergeevitch/whales2human/pull/353): close
  pulse spacing → adult depth forecast, ten alerts on published plots of one
  other date; failed. Here: caller size class from S19A IPI vs the wearer,
  S06 depth on ~20 tags, rotation null.
- [#289](https://github.com/DenisSergeevitch/whales2human/pull/289):
  adult-like clicks → calf ascent (reverse direction, published curves).
- [#748](https://github.com/DenisSergeevitch/whales2human/pull/748): IPI of
  other whales' codas often wrong; a limit, not a test of this question.
- [#429](https://github.com/DenisSergeevitch/whales2human/pull/429): wearer
  movement before a companion's call (any caller).
- [#1163](https://github.com/DenisSergeevitch/whales2human/pull/1163): calf
  roll after a buzz.
- Merged [T-1174](../theories/failed/heard-coda-surfacing.md) and
  [T-514](../theories/current/surface-chorus.md): any heard coda vs none;
  the 80% cue prevalence there motivates the two-arm contrast here.

No open PR uses heard-caller size class as the cue for wearer movement.
