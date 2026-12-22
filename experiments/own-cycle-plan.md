# Plan: does the post-coda reply shortage survive the tag wearer's own calling cycle?

Frozen before any interval, hazard or count for this question was computed. Branch
commit 1. Exploratory: the recordings (S19A, 2014–2016 DSWP tags) have been used by many
earlier tests, so this is a check on reused data, not a biological replication.

## Question and the two explanations

Earlier timing work reports that a whale seldom starts a coda in the first ~2 s after
another whale's coda ends: about 0.55× chance in
[#104](https://github.com/DenisSergeevitch/whales2human/pull/104), and O/E 0.49 for the
tag wearer in [#124](https://github.com/DenisSergeevitch/whales2human/pull/124). Both
compare against shifted or rotated trains. A rotation keeps the wearer's own train but
moves the other voice away from it. If other whales tend to call right after the wearer
finishes, the other coda's end falls when the wearer itself has only just stopped calling.
A whale that rarely restarts within a few seconds of its own coda would then show a
"shortage" after other codas that it never reacted to.

- **H_turn (the wearer holds back after another coda):** at the same time since the
  wearer's own last coda ended, the wearer is less likely to start a coda in the 2 s after
  another voice's coda ends than at moments without such an ending.
  **Prediction:** hazard ratio for the cue below 1 (coefficient β_cue < 0).
- **H_own (own cycle):** the shortage is the wearer's own pause after calling. Once the
  elapsed time since its own last coda end is matched, the other voice's ending adds
  nothing. **Prediction:** β_cue ≈ 0, hazard ratio near 1.

[#359](https://github.com/DenisSergeevitch/whales2human/pull/359) matched elapsed time
since a local voice's own last **start** on S01 and noted, post hoc, that the 0.25–2 s
shortage "remains partly unexplained" (73 vs 89.06). This plan tests that remaining part
as a frozen question, with a different recipient definition, clock and method (below).

## Prior work checked

- #104, #124: the shortage against rotations/shifts. Not conditioned on the recipient's own
  elapsed time since its own coda ended.
- #359: own-cycle matching (time since own last *start*, local S01 roles, no identified
  recipient). The shortage was a side count, not a frozen test; no forecast of it.
- #138, #213: the delayed 2.5–3.5 s peak, not the 0–2 s shortage.
- #404: the 2018 audio held no unmarked wearer codas after another coda, so missing marks
  did not explain #124's shortage there. That supports treating wearer starts on its own
  tag as reasonably complete, but it covers other recordings.
- #129: allocation of starts to tracks can create overlap ratios; here the recipient is
  the tag wearer, not an allocated track.
- Our own local runs on S19A asked whether specific cue features (identity coda, larger
  whale, the voice just answered, overlap, calling pace, audience size) changed the
  wearer's reply. None conditioned on the wearer's own elapsed time with a free baseline,
  and none tested the generic post-coda shortage. This is not a re-threshold or mirror of
  those: the cue is the bare ending of any other coda and the question is whether the
  established shortage is a reaction at all.

What is new: identified recipient (S19A tag wearer, `Focal` = 1), elapsed time since the
wearer's own last coda **end** as the time scale, a stratified proportional-hazards
(partial likelihood) model whose baseline hazard is left completely free per tag, held-out
date scoring and an exact-seeded within-cluster rotation null.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) `S19A/dswp-2014-2016-retagged-maor-2025.csv`.
  Columns used: `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `codaNUM2018`.
- [S01](../SOURCES.md#s01-dominica-dialogues) `S01/DominicaCodas.csv`, only `Date`, joined
  on `codaNUM2018`. A tag's date is the most common S01 date among its codas. No date is
  taken from memory or from S19A's `Date` column. (Tags sw115b, sw133b, sw134a must come
  out in 2016; the script asserts it.)
- Hashes checked against `experiments/own-cycle.sha256` before reading.
- Already examined (earlier local runs on the same file): click counts, roles, duplicate
  flags, activity clusters and per-tag coda counts. No wearer start hazard or count of
  wearer starts after other codas has been computed for this question.

## Rows and click times

- Click times: `TsTo` plus cumulative stored ICIs, exact `Fraction` arithmetic of the
  stored decimal strings. Stop at the first non-positive ICI. A row is **complete** if
  `nClicks` ≤ 40 and all clicks are known; its end is the last click. Rows with more than
  40 clicks (or missing ICIs) have **unknown end**; missing ICIs are never filled with 0.
- Wearer row: `Focal` = 1.0. Other-voice row: `Focal` = 0.0. Blank `Focal` = unknown
  (tag sw133b); such a tag supplies no wearer and no cases, but its rows count for the
  duplicate flags.

## Duplicate flags (applied before any selection)

A wearer row and a row on **another tag of the same date** with equal click count and
every stored ICI within 2 ms (exact) are **both** flagged. Flagged rows never enter a
case, wherever they lie (see blocking below). The script reports how many intervals this
removes.

## Clusters and follow-up

- Per tag, sort all rows by (start, file line). A row joins the current cluster if its
  start is at most **30 s** after the latest known reach so far (end if complete, else
  last known click). Cluster end = largest reach in the cluster.
- **Wearer silence interval** (the case). Origin: the end `E` of a wearer row `W` that is
  complete and not flagged. Target: the next wearer row `W'` on the same tag (by start,
  then line). Follow-up runs from `E` until the first of:
  1. `W'` starts at `S'`, if `S'` is in the same cluster and `S' − E` ≤ 60 s → **event**
     at elapsed time `e = S' − E`;
  2. 60 s elapsed (censored);
  3. cluster end (censored; missing annotation after the cluster is not silence);
  4. entry into a **blocked span** (censored): for each other-voice row with unknown end,
     the span from its last known click to that click + 7 s (assume ≤ 5 s of unknown
     clicks plus the 2 s cue window).
- Exclusions (every candidate wearer row is counted once, first reason that applies):
  `focal unknown` (tag without wearer labels), `unknown end` (W has unknown end),
  `duplicate flag` (W or W' flagged, or any flagged row on the tag with
  [start, reach] intersecting [E − 60 s, end of follow-up]),
  `own overlap` (W' starts at or before E), `origin blocked` (E inside a blocked span),
  `no follow-up` (follow-up length 0), else `retained`. Wearer rows with no later wearer
  row are retained if follow-up > 0 (censored). The script prints a reconciled total.
- The wearer is never "already calling" inside follow-up: the interval starts at its own
  last end and stops at its next start.

## Covariates at time t (absolute tag time, t = E + elapsed)

Only codas that have **finished** by t (end ≤ t) enter; starts of unfinished codas are
not used. Window edges are compared exactly in fractions.

- **Cue** `z = 1` if some complete other-voice row has end in (t − 2, t], else 0.
- Base 1 `a = log(1 + n)`, n = number of complete other-voice rows with end in
  (t − 60, t − 2].
- Base 2 `w = log(1 + m)`, m = number of complete wearer rows with end in (t − 60, t]
  (unflagged; this includes W itself).
- The time scale is elapsed time since the wearer's own last end, and each tag has its
  own free baseline hazard (stratum = tag). This is the own-cycle control.

## Model and score

Stratified Cox partial likelihood, Breslow ties. For event i in stratum s at elapsed e_i,
the risk set R_i = intervals j in stratum s whose follow-up length ≥ e_i (including i).
Each j is evaluated at its own time t_j = E_j + e_i.

- Objective (maximised): Σ_i [x_i·β − log Σ_{j∈R_i} exp(x_j·β)] − (λ/2)‖β‖², λ = 1
  (absolute, not scaled by n), Newton–Raphson from β = 0, stop when max |step| < 1e-10
  (at most 100 iterations), float64.
- **Full model** x = (z, a, w). **Base model** x = (a, w).
- **Held-out gain**: leave-one-date-out. Fit both models on the other dates; for each
  held-out event compute log p_i = x_i·β − log Σ_{R_i} exp(x_j·β) (risk sets from the
  held-out tag only). Gain = mean over all held-out events of (log p_i full − log p_i
  base), nats per event. Per-date gains are also printed. A date is **scored** if it has
  ≥ 10 events.
- **β_cue** from the full model fitted on all dates; HR = exp(β_cue).
- **Jackknife 95% CI**: β_(−d) refitted without each date d (all dates with ≥ 1 event);
  SE = sqrt((D−1)/D · Σ (β_(−d) − mean)²); CI = β_cue ± 1.96 SE, reported as HR.
- **Dominant date**: the date with most events is removed from the data (training) and
  the full model refitted; report β_cue without it.

## Descriptive counts (premise and own-cycle expectation)

- O = number of events with z = 1 at the event time.
- E_own = Σ_i mean_{j∈R_i} z_j(e_i): the expected count if the wearer's start were
  unrelated to the cue at equal elapsed time in the same tag (β = 0).
- E_rot = mean over rotations (below) of the number of events with z = 1.
- Stratified by date and by tag: intervals, events, O, E_own. Report how many events
  and cue events come from the dominant tag (sw061b expected).

## Rotation null

For each rotation r = 1..499, for each cluster (tags in sorted order, clusters in start
order), draw k = `random.Random(20261221)` `.randrange(1000000)` (one shared generator,
rotation-major, then tag, then cluster) and offset u = k/1000000 · L, L = cluster end −
cluster start (exact). Every other-voice row (complete or not) in the cluster is shifted by
u as a block; a row whose shifted start is ≥ cluster end is moved back by L (all its clicks).
Wearer rows, flags, intervals, follow-up and blocked spans stay as observed; in rotations,
unknown-end rows contribute nothing to covariates. Refit the full model (all dates) and
record β_cue,r and the count of cue events. Clusters with L = 0 are not rotated.

- p_lower = (1 + #{β_cue,r ≤ β_cue}) / 500 (predicted direction);
  p_upper = (1 + #{β_cue,r ≥ β_cue}) / 500 (opposite direction).
- With 0 rotations, p is unknown and "supported" is impossible.

## Verdict (checked in this order)

1. **Evidence gap** if fewer than 100 events or fewer than 30 events with z = 1, or if the
   premise fails: O/E_rot ≥ 1 (no shortage against rotations in this cohort).
2. **Supported (H_turn)** only if all hold: β_cue < 0; p_lower ≤ 0.05 (rotations ≥ 1);
   held-out gain > 0; gain > 0 on at least half of scored dates; β_cue < 0 after removing
   the dominant date and refitting.
3. **Refuted (H_turn)** if β_cue ≥ 0 and the jackknife CI lower bound for HR > 0.70
   (a reduction to 0.70× or stronger excluded), or if β_cue > 0 with p_upper ≤ 0.05
   (association in the opposite direction is never support).
4. Otherwise **inconclusive**.

Whatever the verdict, the page states O/E_rot and O/E_own side by side. A supported result
is "consistent with" the wearer holding back; it does not identify the mechanism (another
whale could equally time its coda to end when the wearer is about to stay quiet).

## Sensitivity (reported, not used for the verdict)

- Cue window (0.25, 2] s instead of (0, 2].
- Without tag sw061b (removed from the data and refitted).
- Base model plus the cue but without `w`.

## Self-tests (`--test`, synthetic, run before the data)

- A complete other-voice row ending after t never sets z(t) (no look-ahead), and a row
  ending exactly at t does.
- Selection path: a flagged W, a flagged W', a flagged row inside the history window,
  an unknown-end W, an origin inside a blocked span and an own-overlap each exclude with
  the right reason; an unknown-end other row censors follow-up at its last known click.
- Planted shortage (synthetic wearer that never starts within 2 s after another end)
  gives β_cue < 0; a planted **reverse** effect (starts concentrated after other ends)
  gives β_cue > 0 and the verdict function never returns "supported" for it.
- Rotations = 0 gives p = None and the verdict cannot be "supported".
- The Newton fit matches a brute-force grid optimum on a small example.

## Independent check

A separate agent receives only this plan (not the scorer) and writes
`experiments/own_cycle_check.py` with the same model, objective, penalty and covariates.
Counts must match exactly; β, gains and E_own within 1e-6; the rotation statistic with
the same seed and draw order.

## Unit and limits stated in advance

Unit: a wearer silence interval on one tag (a case, not an animal). Dates group the
folds; several tags share dates and some whales were tagged more than once. "No annotated
wearer start" is not silence; follow-up stops at cluster ends. Other voices are not
identified; an other-voice end is an annotated end on the wearer's tag, which need not be
what the wearer heard.
