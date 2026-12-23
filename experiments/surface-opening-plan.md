# Plan · Does the wearer's own fast opening at the surface say it will leave soon?

22 December 2026 · @aklto with Claude Code (Opus 5.5) · branch `surface-opening-departure` · track: Stage 3 (caller), parent [W02](../discoveries/dive.md), reusing the anchors of [T-514](../theories/current/surface-chorus.md).

This plan is committed before the script exists and before any opening is related to any outcome.

## Why this question

Stage 3 asks whether a call predicts what the **caller itself** does next. [W02](../discoveries/dive.md) is the only caller pattern on record: a fast opening (first to fifth click under 0.5 s) in the wearer's first coda deeper than 10 m went with a long dive. Earlier descent predicted that dive just as well. Movement and the call happen together during the descent.

This plan moves the same cue to a different decision point, **the surface**. There the whale has not yet started down. If a fast opening carries information about the caller's next step, it should tell how soon the caller leaves the surface, beyond its own elapsed surface time, depth, vertical speed, pitch and calling. If the deep W02 link is only a by-product of descending, the cue should add nothing at the surface.

**What this test can and cannot do.** Every Dominica date with caller-attributed codas and a depth record has been spent ([date rules](README.md#which-recordings-count)). The six dates from 1 April 2015 on were scored by F04 and by the W02 later-date check. sw103a was scored by that check. [T-514](../theories/current/surface-chorus.md) printed outcomes for these same surface anchors with a different cue (another whale's coda). Before this plan we searched for an unseen collection with codas, caller identity and the caller's depth: S04 (no depth and no clock), S429C (no codas), S148M and S23 (buzz and regular-click fields only), S590Z (buzzes only), S05 and S506M (no caller or no movement), S58B and S81A (the same codas as S19A), and a web search on 22 December 2026, which found only S06 and the buzz-only Azores release. None qualifies. So this test is **exploratory**. Its later-date readout is a **sensitivity check on reused dates**, not a held test, and it **cannot move the progress bar** whatever the result. It does answer a question no earlier study asked: whether the W02 cue predicts the caller's own departure at the surface beyond its own movement.

## What has already been seen

- The W02 pages, including the later-date table (fast openings 9 of 9 away, slower 4 of 9) and the finding that earlier vertical speed separates all 18 later trips. Those are deep anchors, not surface anchors.
- The T-514 page: 193 eligible surface anchors on the development dates in 13 surface intervals, 186 of them after another whale's coda. Its later-date scores for its own cue. Its code (`surface_chorus.py`).
- [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) summary: fast openings from any voice were found in the minute before 1 of 87 departures and the minute after 16. So fast openings at the surface may be rare; the abstention rules below cover that.
- I have not seen any anchor's opening span beside its departure time.

## Units and definitions

- **Caller and recipient:** the tag wearer (S19A `Focal` = 1). Its own behaviour is the outcome.
- **Anchor:** exactly the T-514 eligible anchors, produced by importing its frozen code unchanged: a wearer coda that ends while the wearer is shallower than 10 m, after an earlier 30 m dive, with an observed departure. Duplicates and record ends follow T-514.
- **Prediction time:** the end of the anchor coda (`TsTo + Duration`).
- **Cue F:** the anchor coda's own opening span `ICI1 + ICI2 + ICI3 + ICI4` (first to fifth click) is under 0.5 s. Only anchors with `nClicks` ≥ 5 and four finite gaps enter. The 0.5 s cutoff is W02's and is not tuned here. Anchors are joined to S19A by file line.
- **Outcome:** seconds Y from the prediction time until the wearer last leaves the top 10 m before reaching 30 m and staying deeper than 20 m for 60 s (T-514). Score on log(Y + 10).
- **Baseline M0:** the T-514 design without its cue: log elapsed time since the last 30 m sample, depth, 10 s vertical speed, 5 s mean pitch, log(1 + own codas in the last 60 s), log(1 + non-wearer codas 30–180 s before). **M1** = M0 + F.
- **Fit:** T-514's least squares, each surface interval weighted once. **Score:** mean absolute error of log(Y + 10), averaged within surface intervals, then over intervals, then over dates.
- **Expected direction:** fast opening → departure **sooner** (negative F coefficient), as W02's fast openings went with an imminent long dive.
- **Unit of evidence:** the surface interval within a date. Codas in one interval share one departure. Paired tags on 1 April 2015 (091a, 091b) are pooled as one date.

## Split

- **Fit:** the seven development tags of T-514: 106a (2014-04-16), 114b (2014-04-24), 119a (2014-04-29), 061b (2015-03-02), 078a (2015-03-19), 085a (2015-03-26) and 090a (2015-03-31).
- **Score once:** the T-514 later tags: 091a and 091b (2015-04-01, one date), 097a (2015-04-07), 100b (2015-04-10), 103a (2016-04-12) and 134a (2016-05-13). All reused (see above).
- No setting is chosen on any date. Nothing is refitted on the later dates.

## Primary readout (later dates)

Fit M0 and M1 on all development anchors with F defined. Score both once on each later date. G = date-mean MAE(M0) − MAE(M1).

**Supported (exploratory sensitivity, not held)** if all hold:

1. G > 0.
2. M1 better on at least two thirds of the later dates that have anchors with both F = 1 and F = 0.
3. The development F coefficient is negative.
4. Circular-shift control: within each later tag, shift the sequence of F values along the anchors (in time order) by a random nonzero offset, independently per tag, 1,000 draws, seed 20261222, coefficients fixed. Share of draws with gain ≥ G is at most 0.05.

**Inconclusive (abstain)** if any holds: fewer than 3 later dates with both F values; fewer than 10 later surface intervals with anchors; fewer than 5 later anchors with F = 1; fewer than 5 development anchors with F = 1.

**Failed** otherwise.

## Secondary readouts (reported, not used for the verdict)

- Leave-one-development-date-out gain with M1 vs M0.
- T-514's movement screen: anchors not already sinking ≥ 0.2 m/s over 5 s and not pitched ≤ −5°.
- Continuous cue log(span) in place of F.
- A W02-style table: first eligible anchor per surface interval, F against departure within 300 s, on development and later dates separately.
- Per-date and per-interval counts, and every F = 1 anchor listed with its S19A line, Y and movement.

## Strongest rival

The wearer is already getting ready to dive (head down, starting to sink, long time at the surface) and calls faster because of the same state. M0 holds elapsed time, vertical speed and pitch; the movement screen removes anchors that are already moving down. Neither excludes an unmeasured preparatory state (for example breathing rate). Another rival is chorus activity: fast openings may come in busy exchanges that end with a group departure. M0 holds own and other recent calling. The test cannot separate caller intent from either.

## Failure

The prediction fails if the frozen model adds no error reduction on the later dates (G ≤ 0) or the date or shift checks do not pass. A failure says the W02 cue gives no surface warning of the caller's own departure beyond its state, on these tags.

## Closest open PRs (searched titles and body openings for "fast opening", "departure", "surface", "W02", "caller", "own")

- [#94](https://github.com/DenisSergeevitch/whales2human/pull/94): departure-anchored census of fast openings by any voice in the minute before 87 departures (1 of 87). This plan is coda-anchored, uses only the wearer's own codas at the surface, and asks for a gain over the wearer's state.
- [#155](https://github.com/DenisSergeevitch/whales2human/pull/155) (draft): call rate in the 2 min before 78 dives against matched surface time. Rate, not opening tempo; no own-state baseline.
- [#224](https://github.com/DenisSergeevitch/whales2human/pull/224) and [#356](https://github.com/DenisSergeevitch/whales2human/pull/356): W02 against descent speed on the deep development trips. Here the anchors are at the surface.
- [#172](https://github.com/DenisSergeevitch/whales2human/pull/172): fast openings and a *recipient's* departure (listener design).
- Merged [T-514](../theories/current/surface-chorus.md): same anchors and outcome, cue = another whale's coda in the last 30 s. This plan replaces that cue with the anchor's own opening.

## Commands (to be filled after the script exists)

`python3 -I experiments/surface_opening.py "$D"`, where `$D` holds `S01/retag.csv` (S19A, SHA-256 `17b37605…9856`) and the S06 files listed in `lead-runs/motion.tsv`.
