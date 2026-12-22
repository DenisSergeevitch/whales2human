# Plan: does the tag wearer start into another whale's coda beyond its own calling cycle?

Frozen before any interval, hazard or count for this question was computed. Branch
commit 1. Exploratory: the recordings (S19A, 2014–2016 DSWP tags) have been used by many
earlier tests, so this is a check on reused data, not a biological replication.

## Question and the two explanations

Codas from two whales overlap more often than shifted trains predict (#104: 1.77×, about
1.4× within bouts). Our #548 showed that **other voices** start into the tag wearer's codas
about twice as often as their own calling cycle predicts. A later review of #548 found that
much of that excess comes from "other" codas whose pulse interval matches the wearer's. That
leaves two readings open: a group-wide habit of starting into a calling whale's coda
(chorusing), or something specific to how non-wearer rows are annotated and assigned.

This plan asks the same question with the **identified tag wearer as the recipient**. Its
codas are recorded on its own tag, annotated with `Focal` = 1, and its own calling cycle is
observed directly.

- **H_join (the wearer starts into another coda):** at the same elapsed time since the
  wearer's own last coda ended, the wearer is more likely to start a coda in the second
  after another voice's coda begins (first click in (t − 1, t]) than at other moments.
  **Prediction:** hazard ratio for the cue above 1 (β_on > 0).
- **H_own (own cycle and shared activity):** wearer starts and other onsets are related only
  because both follow the same activity bursts and the wearer's own rhythm. Once elapsed
  time since the wearer's own end, recent other-voice ends and onsets, and the wearer's own
  recent calling are in the model, the onset adds nothing. **Prediction:** β_on ≈ 0.

The prediction time t is any moment in a wearer silence interval. The predicted behavior is
the wearer's next coda start. The acoustic distinction is the first click of an annotated
other-voice coda in the last second, against no such first click.

## Why this is not a near-variant of our recent runs

Rule 8 of this run forbids mirror directions unless the variant answers a different
scientific question. This one does:

- #548 (local auto-20261221-0519) had **unidentified other-voice tracks** as recipients and
  the wearer's onset as cue. Its excess may partly reflect annotation: the joining rows often
  carry the wearer's pulse interval. Here the recipient is the **identified wearer**. Its
  starts are the best-annotated events in the file, and the joining event is the wearer's
  own coda. If the wearer also joins beyond its cycle, overlap is two-way, which is
  consistent with chorusing. If it does not, the #548 excess is one-sided. That is
  consistent with an assignment effect or a role asymmetry, and it rules out a symmetric
  group norm on these tags.
- #465 (local auto-20261221-0413) used the same recipient and clock with the **end** of
  another coda as cue (the post-coda shortage). Onsets were not in that model. Here the
  shortage cue enters the **base** model, so the onset effect is measured beyond it.
- #416 (ours) used a chorus (two other voices overlapping each other) as cue and hit an
  evidence gap. Here the cue is a single other coda onset.

## Prior work checked

- #104 (overlap excess 1.77×, about 1.4× within bouts), #124 and #129: pooled overlap
  against shifts and rotations. None asks whether the identified wearer's joining survives
  its own cycle.
- #548 (ours): other voices joining the wearer beyond their own cycle. It used the opposite
  recipient and cue roles (see above).
- #465 (ours): the wearer's own-cycle shortage after other **ends**.
- #569: whether an earlier overlap predicts a reversed overlap at the next start. It
  forecasts reciprocity, with no own-cycle conditioning and no identified recipient.
- #435 (ours): the wearer's tempo when it starts into other clicks. The outcome there is
  tempo, not whether it starts.
- #416 (ours): chorus cue, evidence gap.
- #457 (ours): shared clicks do not explain the pooled excess.
- #359, #138, #213: the delayed 2.5–3.5 s peak after an end, not onsets.
- #42 and our local auto-20261221-0817: the effect of another voice entering on the
  entered coda's length. That is a different outcome.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment)
  `S19A/dswp-2014-2016-retagged-maor-2025.csv` (Assayag, Gero, Paradise and Diamant 2026;
  Dominica Sperm Whale Project recordings). Columns used: `Tag`, `TsTo`, `nClicks`,
  `ICI1`–`ICI40`, `Focal`, `codaNUM2018`, and `IPI1`–`IPI40` for one sensitivity only.
- [S01](../SOURCES.md#s01-dominica-dialogues) `S01/DominicaCodas.csv` (Sharma et al. 2024).
  Only `Date` is used, joined on `codaNUM2018`. A tag's date is the most common S01 date
  among its codas. No date is taken from memory or from S19A's `Date` column. The script
  asserts that sw115b, sw133b and sw134a come out in 2016.
- Hashes are checked against `experiments/wearer-join.sha256` before reading.
- Already examined in earlier local runs on the same file: click counts, roles, duplicate
  flags, activity clusters, the wearer's shortage after other ends (#465), and other voices
  joining the wearer (#548). **Not yet computed:** any wearer start count or hazard relative
  to other-voice onsets.

## Rows and click times

- Click times are `TsTo` plus the cumulative stored ICIs, exact integers in units of
  1e-22 s (exact `Fraction` of the stored decimal strings). Accumulation stops at the first
  non-positive ICI. A row is **complete** if `nClicks` ≤ 40 and all clicks are known, and its
  end is then the last click. Rows with more than 40 clicks, or with missing ICIs, have an
  **unknown end**. Missing ICIs are never filled with 0.
- A wearer row has `Focal` = 1.0. An other-voice row has `Focal` = 0.0. A blank `Focal` is
  unknown (tag sw133b). Such a tag supplies no wearer and no cases, but its rows count for
  the duplicate flags.

## Duplicate flags (applied before any selection)

A wearer row and a row on **another tag of the same date** with an equal click count and
every stored ICI within 2 ms (exact) are **both** flagged. The script reports how many
rows are flagged and how many intervals the flags remove.

## Clusters, cases and follow-up

- Per tag, all rows are sorted by (start, file line). A row joins the current cluster if
  it starts at most **30 s** after the latest known reach so far (the end if complete,
  otherwise the last known click). Cluster end = the largest reach in the cluster.
- **Case (wearer silence interval).** The origin is the end `E` of a wearer row `W` that is
  complete. The target is the next wearer row `W'` on the same tag, ordered by start, then
  line. Follow-up runs from `E` until the first of:
  1. `W'` starts at `S'` in the same cluster with `S' − E` ≤ 60 s. This is an **event** at
     elapsed time `e = S' − E`, unless `W'` is flagged. A flagged `W'` censors at `S'`.
  2. 60 s elapsed (censored).
  3. The cluster end (censored). Missing annotation after a cluster is not silence.
  4. Entry into a **blocked span** (censored). For each other-voice row with an unknown end,
     the span runs from its last known click to that click + 7 s, because the end-based base
     covariates cannot be computed there.
  5. The start of any flagged row (any role) that starts inside follow-up (censored).
- **Eligibility uses only marks available at E** (rule 13). Exclusions are counted once per
  candidate wearer row, taking the first reason that applies:
  - `focal unknown`: a tag without wearer labels. Its unlabelled rows are counted.
  - `unknown end`: W has an unknown end.
  - `duplicate flag`: W is flagged, or any flagged row on the tag has [start, reach]
    touching [E − 60 s, E].
  - `own overlap`: W' starts at or before E.
  - `origin blocked`: E lies inside a blocked span.
  - `no follow-up`: the follow-up length is 0.
  - otherwise `retained`.

  Wearer rows with no later wearer row are retained as censored if follow-up > 0. The script
  prints a reconciled total. It also prints how many intervals the duplicate rule removes,
  as an exclusion, and how many it censors.
- By construction the wearer is silent throughout follow-up: the interval starts at its own
  last end and stops at its next start. A wearer coda still running at t cannot occur.

## Covariates at time t (absolute tag time, t = E + elapsed)

Only **clicks at or before t** are used. Window edges are compared exactly.

- **Cue** `z_on = 1` if some other-voice row (complete or not) has its **first click** in
  (t − 1, t]. Only that first click is used. Its later clicks, click count and end are not
  used. That first click is the information a listener has at t.
- Base 1, `z_end = 1` if some complete other-voice row has its **end** in (t − 2, t]. This is
  the #465 shortage cue. It uses only codas that have finished by t.
- Base 2, `a = log(1 + n_end)`, where n_end is the number of complete other-voice rows with
  end in (t − 60, t − 2].
- Base 3, `b = log(1 + n_on)`, where n_on is the number of other-voice rows with first click
  in (t − 60, t − 1].
- Base 4, `w = log(1 + m)`, where m is the number of complete, unflagged wearer rows with end
  in (t − 60, t]. This includes W itself.
- The time scale is elapsed time since the wearer's own last end. Each tag has its own free
  baseline hazard (stratum = tag). This is the own-cycle control.

## Model and score

Stratified Cox partial likelihood with Breslow ties. For an event i in stratum s at elapsed
time e_i, the risk set R_i is the set of intervals j in stratum s whose follow-up length is
≥ e_i, including i. Each j is evaluated at its own time t_j = E_j + e_i.

- The maximised objective is Σ_i [x_i·β − log Σ_{j∈R_i} exp(x_j·β)] − (λ/2)‖β‖², with
  λ = 1 (absolute, not scaled by n). Newton–Raphson starts from β = 0 and stops when
  max |step| < 1e-10, after at most 100 iterations, in float64. Identical covariate rows
  within a risk set may be merged with multiplicities. This gives the same objective.
- The **full model** is x = (z_on, z_end, a, b, w). The **base model** is
  x = (z_end, a, b, w).
- **Held-out gain**: leave one date out. Fit both models on the other dates. For each held-out
  event, compute log p_i = x_i·β − log Σ_{R_i} exp(x_j·β), with risk sets from the held-out
  tags only. The gain is the mean over all held-out events of (log p_i full − log p_i base),
  in nats per event. Per-date gains are also printed. A date is **scored** if it has
  ≥ 10 events.
- **β_on** comes from the full model fitted on all dates. HR = exp(β_on).
- **Jackknife 95% CI**: β_(−d) is refitted without each date d. SE = sqrt((D−1)/D ·
  Σ (β_(−d) − mean)²). CI = β_on ± 1.96 SE, reported as HR.
- **Dominant date**: the date with the most events is removed from the data (training) and
  the full model is refitted. β_on without that date is reported.
- **Approximate power** at HR 2.0 (the size of the #548 effect): Φ(ln 2 / SE − 1.645).

## Descriptive counts

- O = the number of events with z_on = 1 at the event time.
- E_own = Σ_i mean_{j∈R_i} z_on,j(e_i), the expected count at equal elapsed time in the same
  tag under β = 0.
- E_rot = the mean over rotations (below) of the number of events with z_on = 1.
- Intervals, events, O and E_own are stratified by date and by tag. The script reports how
  many events and cue events come from the dominant tag (sw061b expected). These are cases,
  not animals.

## Rotation null

For each rotation r = 1..499, loop over tags in sorted order and clusters in start order.
For each cluster with L = cluster end − cluster start > 0, draw
k = `random.Random(20261221).randrange(1000000)`. One shared generator is used, in the order
rotation, then tag, then cluster. The offset is u = k/1000000 · L, exact. Every other-voice
row in the cluster, complete or not, is shifted by u as a block: its first click and, if
complete, its end. A row whose shifted start is ≥ cluster end is moved back by L, all of its
clicks together. Clusters with L = 0 are not rotated and draw nothing. Wearer rows, flags,
intervals, follow-up and blocked spans stay as observed. The full model is refitted (all
dates), and β_on,r and the count of cue events are recorded.

- p_upper = (1 + #{β_on,r ≥ β_on}) / 500 is the predicted direction.
  p_lower = (1 + #{β_on,r ≤ β_on}) / 500 is the opposite direction.
- With 0 rotations, p is unknown and "supported" is impossible.

## Verdict (checked in this order)

1. **Evidence gap** if there are fewer than 100 events or E_own < 15.
2. **Supported (H_join)** only if all of these hold: β_on > 0; p_upper ≤ 0.05 (rotations
   ≥ 1); held-out gain > 0; gain > 0 on at least half of the scored dates; and β_on > 0 after
   removing the dominant date and refitting.
3. **Refuted (H_join)** if β_on ≤ 0 and the jackknife CI upper bound for HR is < 1.5 (an
   increase to 1.5× or more is excluded), or if β_on < 0 with p_lower ≤ 0.05. An
   association in the opposite direction is never support.
4. Otherwise **inconclusive**.

Whatever the verdict, the result page states O/E_rot and O/E_own side by side. A supported
result is "consistent with" the wearer starting into other codas. It does not identify a
mechanism: both whales could follow a third voice or a shared cue that the model does not
see.

## Sensitivity (reported, not used for the verdict)

- Cue window (0.2, 1] instead of (0, 1]. This drops near-coincident starts, which could be
  split annotation of one train.
- Without tag sw061b: removed from the data and refitted.
- **Shared-click screen**: cue rows that have any click within 1 ms of any wearer click on
  the same tag are dropped from the cue. This uses whole rows, so it is a data-cleaning
  check, not a forecast.
- **Pulse-interval split** (the #548 review concern): a row's IPI is the median of its stored
  IPI1–IPI40 values in (0, 20) ms, exact fractions of the strings. The wearer's reference is
  the median of these row medians over the tag's complete, unflagged wearer rows. The cue is
  split into wearer-like (|difference| ≤ 0.1 ms, exact) and unlike or unknown onsets, with
  two cue indicators in one model. Both HRs are reported.

## Self-tests (`--test`, synthetic, run before the data)

- An other-voice first click after t never sets z_on(t), and a first click exactly at t
  does. An end after t never sets z_end(t). The window is open at the left edge.
- A later click of a cue row cannot enter any covariate: changing clicks after t leaves
  every covariate at t unchanged.
- Selection path: a flagged W, a flagged row in the history window, an unknown-end W, an
  origin inside a blocked span and an own overlap each exclude with the right reason. A
  flagged W' censors at its start. A flagged row starting inside follow-up censors at its
  start. An unknown-end other row censors follow-up at its last known click.
- A planted join (a synthetic wearer whose starts concentrate 0.1–0.9 s after other onsets)
  gives β_on > 0. A planted **reverse** effect (the wearer never starts within 1 s after an
  onset) gives β_on < 0, and the verdict function never returns "supported" for it.
- Rotations = 0 gives p = None, and the verdict cannot be "supported".
- The Newton fit matches a brute-force grid optimum on a small example. The compressed and
  uncompressed designs give the same log-likelihood.

## Independent check

A separate agent receives only this plan (not the scorer) and writes
`experiments/wearer_join_check.py` with the same model, objective, penalty and covariates.
Counts must match exactly. β, gains and E_own must agree within 1e-6, and the rotation
statistic must agree with the same seed and draw order. Any remaining difference must be
explained.

## Unit and limits stated in advance

The unit is a wearer silence interval on one tag: a case, not an animal. Dates group the
folds. Several tags share dates, and some whales were tagged more than once. "No annotated
wearer start" is not silence, so follow-up stops at cluster ends. Other voices are not
identified. An other-voice onset is an annotated first click on the wearer's tag, which need
not be what the wearer heard, and its arrival is delayed by the travel time from that whale
to the tag (well under 1 s at typical group spacing, but unknown).
