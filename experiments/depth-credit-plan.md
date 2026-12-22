# Plan: do the depth sensors confirm which tagged whale made a coda?

Owner @aklto · agent Claude Opus 5.5 (Claude Code) · written 2026-12-21, before any cross-tag lag in this study was computed · **exploratory reanalysis of reused recordings**.

## Question

S19A credits a coda to a tag's wearer with `Focal = 1`. Many listener designs on paired tags treat that credit as the caller and the other tagged whale as the listener. [Pair range (#297)](../theories/current/pair-range.md) found that codas credited to opposite wearers reached the two tags with almost the same delay (two-way path difference 0.4–2.7 m), so timing alone could not tell two callers from one source. [#774](https://github.com/DenisSergeevitch/whales2human/pull/774) found all 15 uncredited returns compatible with either wearer under timing and depth bounds.

This test adds a physical bound from a different sensor. When the two whales are far apart in **depth**, the sound must travel at least |Δz| / c between them. A coda made by the wearer of tag X reaches X at once and tag Y at least |Δz| / c later. If the credit were reversed, Y would hear it first by at least that much. Neither depth nor this bound depends on any assumption about the coda timing.

## Units and data

- **Sources.** [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table (SHA-256 `17b37605…9856`), columns `Tag`, `TsTo`, `nClicks`, `ICI1–9`, `Focal`. [S06](../SOURCES.md#s06-depth-and-posture) v2 prh files (pressure `p`, `fs`) for sw119a/b, sw078a/c, sw090a/b, sw091a/b. Hashes must match `experiments/inputs.sha256`.
- **Pairs.** The four same-day pairs whose clocks align from shared codas in an earlier local study (119a/b on 29 April 2014, 078a/c on 19 March 2015, 090a/b on 31 March 2015, 091a/b on 1 April 2015). Pair 078a/b, 106a/b, 100a/b and 133a/b are excluded (no matchable shared codas, or no focal codas on one tag).
- **Unit.** One coda credited `Focal = 1` on exactly one tag X of a pair, with at least 4 clicks, whose matching view on the other tag Y is found unambiguously (below). Each coda counts once. Dates (= pairs) are the grouping unit for uncertainty.
- **Release.** Times later than 30 s before the W02 suspected release time (sw078a 35600 s, sw119a 33470 s, sw119b 31620 s) are excluded for either tag. Depth is the prh pressure in metres at the 10 Hz sample containing the time, after a 5-sample median filter.

## Steps

1. **Clock line.** For each pair, find all candidate shared views: rows on X and Y with equal `nClicks` ≥ 4 and every annotated gap (up to 9) within 3 ms. Keep the modal 2 s offset bin ±1 s, as in the earlier local study. Fit `t_Y − t_X = a + b·t_X` by least squares on views where |Δz| < 15 m at the coda time (calibration views), then drop views with residual > 20 ms and refit once. Record rms residual `s` and the number of calibration views.
2. **Candidates.** Codas with `Focal = 1` on X and not on Y within ±2 s of the predicted time, |Δz| ≥ 150 m (primary), both depths finite and inside the release limits. Calibration views cannot be candidates (|Δz| < 15 m).
3. **Matching.** Search Y for rows with equal `nClicks` and all gaps within 3 ms, with `t_Y` in `[a + (1+b)·t_X − 2 s, a + (1+b)·t_X + 2 s]`. Exactly one row: matched. Two or more: ambiguous (abstain). None: unmatched (abstain; missing annotation is not silence).
4. **Lag.** `Δ = t_Y − (a + (1+b)·t_X)`, the arrival at Y minus arrival at X beyond the clock. Bound `τ = |Δz| / 1550 m/s` (a fast sound speed makes the bound conservative). Tolerance `ε = 20 ms + 3·s`.
   - **consistent** with the credit: `Δ ≥ τ − ε`
   - **reversed**: `Δ ≤ −τ + ε`
   - **neither**: otherwise (the sound would have arrived too close to simultaneously for the depth gap).
5. **Decoys.** Repeat step 3 with the search window centred 10 s and 20 s before and after the predicted time. The decoy match rate per candidate estimates how often a different coda of the same rhythm is matched by chance.
6. **Descriptive (no verdict).** Codas flagged `Focal = 1` on **both** tags at a matched view with |Δz| ≥ 150 m: report which tag the bound favours. Codas flagged on neither tag: report the sign.

## Decision (fixed now)

Primary sample: matched candidates at |Δz| ≥ 150 m.

- **Insufficient** if fewer than 10 matched candidates or fewer than 2 pairs contribute.
- **Credits contradicted** if at least 2 matched candidates, or at least 20 %, are *reversed*. Each reversed case is reported individually as a counterexample to that credit.
- **Clock or matching problem** if at least 20 % are *neither*.
- **Credits supported by the depth bound** if at least 90 % are consistent, none reversed, and decoy matches per candidate are below 0.2. Also report the result without the pair with the most candidates.
- Otherwise **mixed**.

Sensitivities, reported without changing the verdict: |Δz| ≥ 75 m and ≥ 300 m; c = 1500 m/s; ICI tolerance 2 ms and 5 ms; a separate clock line per hour of calibration views.

## Strongest competing explanations

- **Clock error.** If the clock line is wrong by more than τ far from calibration views, signs are meaningless. The `neither` class and the distance in time to the nearest calibration view are reported for every candidate.
- **False matches.** A different coda with the same rhythm (whales repeat codas every few seconds) can sit inside the ±2 s window. Decoys estimate this; ambiguous cases abstain.
- **Depth artefacts.** A tag sliding, floating or reading badly could give a fake |Δz|. Release windows are cut; every candidate's two depths are listed.
- A consistent result **cannot** show which whale made a coda in the many cases with small |Δz|. It shows only that credits hold where the bound can test them. It does not exclude a third whale close to the credited wearer.

## Closest open PRs (searched for: credit, focal, wearer, two tags, range, depth bound, travel time, arrival, source)

- [#774](https://github.com/DenisSergeevitch/whales2human/pull/774) (@weals-theater): timing and depth bounds leave all 15 *uncredited* returns compatible with either wearer. Here the targets are *credited* codas, and only those where the depth gap makes the bound large.
- [#297](https://github.com/DenisSergeevitch/whales2human/pull/297) (merged, pair range): opposite credits had a two-way path difference of 0.4–2.7 m, so timing alone cannot confirm credits. This plan uses depth instead.
- [#749](https://github.com/DenisSergeevitch/whales2human/pull/749) (@egbred): two-tag arrival times as loudness-free caller labels; evidence gap on the only public simultaneous 2018 pair (sw140a/b). This plan uses the 2014–2015 pairs with depth records.
- [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) (@egbred): wearer labels are almost perfectly predicted by loudness; asks for a label not derived from loudness. The depth bound is such a label where it applies.
- [#650](https://github.com/DenisSergeevitch/whales2human/pull/650) (@weals-theater): the two recorders agreed on a wearer in 142 cases, 59 marked nonfocal on both. [#606](https://github.com/DenisSergeevitch/whales2human/pull/606): 17 two-tag nonfocal matches on 31 March. [#667](https://github.com/DenisSergeevitch/whales2human/pull/667) (@KarimovDev): no reciprocal credits on two tags for ten long gaps. [#814](https://github.com/DenisSergeevitch/whales2human/pull/814) (draft): recovering a concealed wearer/other assignment from tag movement inside one segment. None of these uses a depth-implied travel-time bound.

## What has been seen already

Before this plan I computed, for the four pairs without release cuts, how many focal codas fell in depth-separation bins (|Δz| ≥ 150 m: about 33 codas, mostly sw078c with sw078a and sw091b with sw091a). I did not compute any cross-tag lag for those codas. The clock offsets, the pairs and the 3 ms matching rule come from my earlier local companion-state study on the same recordings. #297's two-way path result (all small-separation links) is known.
