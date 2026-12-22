# Plan: are other-voice onsets inside the tag wearer's codas re-annotated wearer clicks?

Frozen before any overlap count was computed. Branch commit 1. Exploratory: the
recordings (S19A, 2014–2016 DSWP tags) have been used by many earlier tests, so this is
a check on reused data, not a replication.

## Question and the two explanations

Earlier work ([#104](https://github.com/DenisSergeevitch/whales2human/pull/104), with the
allocation caveat in [#129](https://github.com/DenisSergeevitch/whales2human/pull/129))
reports that a second voice starts a coda **during** another voice's coda more often than
chance. On a tag, the cleanest version is: another annotated voice starts while the tag
wearer itself is calling. This would mean that whales choose to overlap (chorus) rather
than wait. That matters to every recipient test that treats an overlapping coda as a cue
the wearer heard.

- **H_dup (annotation explanation):** part of the excess comes from rows that are not a
  second whale at all, but the wearer's own clicks annotated a second time under a
  non-wearer role (shared clicks), or an echo-like copy of a wearer coda. Such a row
  starts inside the wearer's coda by construction. **Prediction:** removing these rows
  removes at least half of the excess.
- **H_real (overlap by another voice):** the excess remains among other-voice rows whose
  clicks are independent of the wearer's clicks. **Prediction:** after screening, the
  observed/expected ratio stays above 1 and less than half of the excess is removed.

No forecast is fitted. The unit of comparison is an **other-voice coda onset** (a case,
not an animal), on the wearer's own tag.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) `S19A/dswp-2014-2016-retagged-maor-2025.csv`
  (Assayag, Gero, Paradise and Diamant 2026). Columns used: `Tag`, `TsTo`, `nClicks`,
  `ICI1`–`ICI40`, `Focal`, `codaNUM2018`; `Bout` only in one sensitivity analysis.
- [S01](../SOURCES.md#s01-dominica-dialogues) `S01/DominicaCodas.csv` (Sharma et al. 2024),
  only its `Date` column, joined on `codaNUM2018`. A tag's date is the most common S01
  date of its codas. Dates are never taken from memory or from S19A's `Date` column.
- Hashes are checked against `experiments/shared-overlap.sha256` before reading.
- Already examined: in an earlier local run (click avoidance), we noticed post hoc that
  some non-wearer rows share clicks with a wearer row (13 near-collision cases, mostly on
  sw091a). We have not counted onsets inside wearer codas, their expected counts or any
  ratio for this question.

## Rows and click times

- Click times: `TsTo` plus cumulative stored ICIs, all in exact `Fraction` arithmetic of
  the stored decimal strings. Stop at the first non-positive ICI. A row is **complete**
  only if it has `nClicks` ≤ 40 and all `nClicks` clicks are known. Its end is then the
  last click. Rows with more than 40 clicks store only 40 ICIs, so their end is unknown.
  Missing ICIs are never filled with 0.
- Wearer row: `Focal` = 1.0. Other-voice row: `Focal` = 0.0. A blank `Focal` is unknown.

## Duplicate, echo and shared-click flags

1. **Cross-view duplicate (rule applied before any selection):** a wearer row and a row
   on another tag of the same date with equal click count and every stored ICI within
   2 ms (exact) are both flagged. Flagged rows are never cases and never retained wearer
   time, wherever they lie.
2. **Shared clicks (the screen under test):** an other-voice row shares clicks with a
   wearer row on the same tag if at least **2** of its known clicks each lie within
   **1 ms** (|difference| ≤ 0.001 s, exact) of some known click of that wearer row.
3. **Echo-like copy:** an other-voice row with the same click count as a wearer row on
   the same tag, every stored ICI within 2 ms, and a start within 1 s of it.

The **screened** set removes cases flagged by 2 or 3. Flags 2 and 3 use the wearer rows
of the whole tag, including excluded ones.

## Activity clusters and the comparison

- **Clusters (primary):** on each tag, sort all rows (any role, flagged or not) by start.
  A row starts a new cluster when its start is more than **G = 30 s** after the cluster's
  reach so far. Reach is the maximum over the cluster's rows of the end (complete rows)
  or last known click. The span is [first start, reach], length L. Clusters with
  L < 10 s are excluded.
- **Retained wearer time:** the union of [start, end] of complete, unflagged wearer rows.
- **Blocked time:** wearer rows with unknown end, from start to last known click + 5 s;
  flagged wearer rows over the same extent (their end if complete); blank-`Focal` rows over
  the same extent. Blocked time is removed from retained time where they intersect.
- **Observed O:** the number of cases whose onset lies in retained wearer time (closed
  intervals).
- **Expected E (exact, no random draws):** rotate the cluster's other-voice onsets
  circularly within the span by δ uniform on [m, L − m], m = 2 s, keeping wearer time
  fixed. For a case at position u, the rotated onset covers the circle except the open
  arc of half-width m around u. Let q be the retained measure on that set and b the
  blocked measure, both divided by L − 2m. The case contributes q / (1 − b). Then E is
  the sum over cases.
- R = O / E and D = O − E, for all cases (`all`) and for the screened set (`scr`).
- **Share of the excess removed by the screen:** F = (D_all − D_scr) / D_all, defined only
  when D_all > 0.

## Who qualifies (every other-voice row is counted once, in this order)

1. focal unknown (blank `Focal`), 2. cross-view duplicate flag, 3. cluster shorter than
10 s, 4. no retained wearer time in the cluster, 5. onset in blocked time, 6. **retained
case**. Retained cases are split into shared, echo-only and screened. The script prints a
reconciled total and also accounts for every wearer row (retained, unknown end,
duplicate flag). It reports how many other-voice rows the cross-view rule removes.

## Uncertainty and dominant group

- Date bootstrap: B = 10,000 draws with `random.Random(20261221)`. Dates sorted as ISO
  strings. Each draw picks n dates with `rng.randrange(n)`, n times, and sums O and E of
  the chosen dates. The 95% interval is the sorted draws at 0-based indices 249 and 9749.
  This applies to R_all, R_scr and F. Draws with D_all ≤ 0 leave F undefined. If more
  than 5% of draws are undefined, the F interval is unknown. With B = 0, every interval
  is unknown.
- Dominant date: the date with the most retained cases. All its tags are dropped, and R
  and F are recomputed. Nothing is fitted, so there is nothing to refit.
- Stratified tables by date and by tag: cases, shared, echo, O and E for all and screened.

## Verdict (checked in this order)

1. Any interval unknown → **inconclusive**.
2. R_all interval lower bound ≤ 1 → **no reliable excess** (the question cannot be
   answered; neither explanation is supported).
3. **Annotation explains (H_dup supported):** F ≥ 0.5, R_scr lower bound ≤ 1, and F ≥ 0.5
   after dropping the dominant date.
4. **Annotation does not explain (H_dup refuted; consistent with real overlap):** F < 0.5,
   R_scr lower bound > 1, and after dropping the dominant date R_scr > 1 and F < 0.5.
5. Otherwise **inconclusive**.

Gates test the predicted direction. A screen that *raises* the excess (F < 0) does not
support H_dup, and a deficit (R < 1) never counts as real overlap.

## Sensitivity analyses (reported, not used in the verdict)

G = 15 s and 60 s. S19A `Bout` column as the cluster (by tag and bout). Shared tolerance
0.5 ms and 2 ms. Shared needs only 1 click. m = 1 s.

## Self-tests (`--test`, synthetic data)

- Planted shared rows produce all of the excess → "annotation explains".
- Independent other voices overlap more than chance → "does not explain".
- Reverse direction: other voices avoid wearer codas → "no reliable excess", never
  "does not explain".
- Shared rows placed outside wearer codas (F < 0) → never "annotation explains".
- B = 0 → inconclusive.
- Selection path: a duplicate-flagged row is rejected even when it lies outside every
  cluster with wearer time. An unknown-end wearer row blocks time and is not retained.
  A click exactly 1 ms from a wearer click counts as shared (exact arithmetic). An ICI
  difference of exactly 2 ms counts as a duplicate.
- The exact expectation matches a dense Monte Carlo rotation on a synthetic cluster.

## Independent check

A second program, written from this plan without importing the scorer, must reproduce
the exclusion counts, O and E (exact fractions), F, the intervals and the verdict.

## Prior work checked

- **#104** (closest; S01 and S19A overlap ratio, 1.77× and about 1.4× within bouts, with
  strict voice controls moving it toward 1). It does not screen for click sharing between
  roles. This plan differs in its unit (other-voice onsets inside the **wearer's own**
  codas), its click-level shared-click and echo screen, its exact within-cluster rotation
  expectation and the cross-view block.
- **#129** (an allocation rule can create 1.77) addresses track assignment, not
  double-annotated clicks.
- **#183** (shared clicks counted an ending twice, S01 interruption test) and **#126**
  (56 shared clicks in a CETI23 annotation) show that the shared-click problem exists in
  other tables. Neither measures its effect on the overlap excess in S19A.
- **#124** and **#138** study the reply gap *after* a coda ends, not onsets during it.
- **#416** (our chorus-join evidence gap), **#435** and **#451** (our overlap and
  projected-click tests) use other-voice clicks during wearer codas as a cue. This audit
  asks whether that cue is contaminated. It is not a mirror or re-threshold of those
  tests, because it uses a different outcome (the existence of the overlap itself) and
  a different explanation (annotation).
- Our local results (overlap → tempo, click avoidance) used overlap as a cue. None
  measured whether overlap onsets are independent voices.
