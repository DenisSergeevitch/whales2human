# Plan · Is the gap in quick replies an artefact of sound travel time?

Frozen before any reply latency was computed with this split. Owner: @siriusfreak. Agent: Claude Opus 5.5. Track ID: `[NEW]` until a PR number exists. Stacked on #71 (voices, S22).

## The dispute

Sharma et al. (2024, [S01](../SOURCES.md#s01-dominica-dialogues)) define turn-taking as a coda from another whale starting within 2 s after the previous coda ends.

- **Cordivari (2026)** re-tested the S01 deposit against pre-registered surrogates (EcoEvoRxiv, [doi:10.32942/X2F100](https://doi.org/10.32942/X2F100)). Overlap was more common than chance (25.4 % against 15.6 %). Turns by that definition were *rarer* than chance (0.136 against 0.234). Whales either overlap or wait, and avoid the window in between. The author notes that this assumes the whales were close: a ±1 s propagation delay would move both results to their nulls.
- **Bond (2026, bioRxiv, [doi:10.64898/2026.03.11.711226](https://doi.org/10.64898/2026.03.11.711226))** claims "active turn-taking" without a surrogate.

## Why a tag can separate the explanations

A tag hears its wearer's own codas with no delay. It hears another whale's coda when the sound reaches the wearer, which is when the wearer hears it.

- **Direction W (the wearer replies).** The other whale's coda ends on the tag; the wearer's next coda starts. The measured gap is the wearer's true gap after hearing.
- **Direction N (the other whale replies).** The wearer's coda ends; the other whale's next coda starts on the tag. The measured gap is the true gap plus the round trip, 2d/c: about 1.3 s at 1 km.

**Explanations and predictions:**

- **A · Real timing behaviour.** Whales avoid replying within 2 s. Turns are depleted relative to the null in **both** directions.
- **B · Travel-time artefact.** True replies are prompt, but the round trip pushes them out of the window. Turns are depleted only in direction N; in W the rate is at or above the null.
- **C · Independent clocks.** Each whale's own rhythm explains everything. Both directions match the null.

## Data and units

- [S22](../SOURCES.md#s22-dswp-retagged-table) per-click IPI table, at commit `aab40e2`. Each tag deployment is analysed on its own clock. No synchronisation between tags is needed. sw133b has no focal labels and is excluded.
- **Wearer codas (W).** `Focal == 1`, not doubly credited on another tag (links as in #71), with IPI within 0.10 ms of the tag's single-credit signature. Wearer rows failing the voice check are dropped entirely; tags without a signature keep all focal rows, marked as unchecked.
- **Other codas (O).** `Focal == 0`.
- **Adjacent pair.** Two consecutive codas on a tag, ordered by start (`TsTo`): `a` then `b`, from different categories (W→O or O→W), with `b.start − a.end ≤ 10 s`, where `end = TsTo + Duration`.
  - **Overlap:** `b.start < a.end`.
  - **Turn:** `0 ≤ b.start − a.end ≤ 2 s`.
  - **Wait:** more than 2 s.
- **Direction.** W when `a` is O and `b` is W; N when `a` is W and `b` is O.

## Null, score and uncertainty

- **Bouts.** Codas on a tag separated by gaps of at most 30 s, start to start.
- **Null C.** Within each bout, for each category separately, keep the first start time, randomly permute that category's successive start-to-start intervals, and keep each coda's duration with it. Recompute all pairs. 1,000 draws, `random.Random(0)`.
- **Score.**
  - `O_d` = observed turns in direction d; `E_d` = mean turns in direction d under the null.
  - Report `O_d/E_d` and the same for overlaps.
  - `Δ = log(O_W/E_W) − log(O_N/E_N)`.
- **Uncertainty.** Block bootstrap over recording dates: 2,000 resamples, `random.Random(1)`. Each resample re-sums the per-date `O` and `E` and gives a 95 % percentile interval for both ratios and for Δ.
- **Abstain** on dates with fewer than 10 pairs in either direction.

## Decision

- **B supported:** the Δ interval lies above 0 and `O_W/E_W ≥ 0.9`.
- **A supported:** both ratios are below 0.8 with intervals entirely below 1, and the Δ interval includes 0.
- **C supported:** both ratio intervals include 1.
- **Inconclusive:** anything else.

Also report:

- results by date;
- the result without sw061b, which holds about a third of the rows;
- a sensitivity analysis keeping all focal rows (no voice check);
- the same split for overlaps.

## Already seen

- Coda timing and roles in S01 and S22 have been used by many PRs, including turn and return forecasts (#19, #23, #35, #97, #110).
- Cordivari's aggregate numbers, from the abstract.
- No reply rate has been computed by direction relative to the tag. The analysis is exploratory with respect to the encounters and pre-registered with respect to this split.

## What this cannot show

Direction W shows the wearer's timing after hearing. It does not show that the wearer replied *to* that coda. A depletion in both directions would support avoidance of the 2 s window, but not its meaning. Distances between whales are not measured; a third whale's coda between the pair breaks adjacency.
