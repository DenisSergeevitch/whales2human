# Plan: does the wearer's start into other codas transfer to the May 2018 tags?

Frozen before any wearer-start hazard, count or rate relative to non-wearer onsets was
computed on S04. Branch commit 1. Status: **exploratory transfer check** (see "Data
already seen").

## Question and the two explanations

On the 2014–2016 Dominica tags (S19A), #737 found that the tag wearer starts a coda in the
second after another voice's coda begins about 2.5× as often as its own calling cycle
predicts (hazard ratio 2.54, rotation p 0.002). A post hoc split showed the excess was
already present 0–0.2 s after the other onset. That is too fast for a heard reaction and
leaves annotation (one train split across two roles, or a wearer coda logged twice)
as a live rival. All of it comes from one collection and one annotation pipeline.

**Does the excess hold on independent encounters: the May 2018 tags sw140a, sw140b
(20 May 2018) and sw143a (23 May 2018) in the [S04](../SOURCES.md#s04-may-recordings)
worksheets of Gubnitsky et al. (2025)?** These are other whales on other days, with a
different annotation team and method. On these tags the wearer marks were checked
against the audio in #404.

- **H_join (the wearer starts into another coda):** at the same elapsed time since the
  wearer's own last coda ended, the wearer is more likely to start a coda in the second
  after a non-wearer coda's first click than at other moments.
  **Prediction:** β_on > 0 (HR > 1).
- **H_own (own cycle and shared activity):** once elapsed time since the wearer's own
  end, recent non-wearer ends and onsets, and the wearer's own recent calling are in
  the model, the onset adds nothing. **Prediction:** β_on ≈ 0.

- **Acoustic distinction (cue):** the first click of an annotated non-wearer coda
  (`Focal` = 0) in (t − 1, t], against no such first click.
- **Prediction time:** every moment t of a wearer silence interval. Only the first
  click of a cue row is used. Base covariates use only codas whose last click is ≤ t.
- **Caller:** any non-wearer voice. Voices are not separated in S04. **Recipient:** the
  tag wearer (`Focal` = 1).
- **Behavior and horizon:** the wearer's next coda onset (first click), within 60 s of
  its own last end, inside the same activity cluster.
- **Unit:** a wearer silence interval in one worksheet. This is a case, not an animal.
  Folds are recording dates (two). Counts are reported per date and per tag.
- **Expected direction:** HR > 1. A shortage (HR < 1) is never support.

## Why this is not a near-variant of our recent runs

Rule 8 of this run forbids mirror directions, re-thresholds and same-cue/same-outcome
variants without a concrete reason. This run keeps #737's cue, outcome and model unchanged
and changes only the **data**, to independent encounters. It answers a different
scientific question: does the wearer's joining exist beyond the encounters where it was
found (the progress bar's "transferred" check)? None of our earlier S04 runs tested it:

- auto-20261221-0711 / #493 transferred #548. There the **non-wearer** stream was the
  recipient and the wearer onset was the cue, and there was no own-cycle model (a raw
  count against rotation).
- auto-20261221-0728 transferred #465. That run used the same recipient (the wearer)
  and the same time scale, but the cue was a non-wearer **end**. Onsets were not in
  the model. Here that end cue enters the **base** model.

## Prior work checked

- #737 (ours, S19A, 2014–2016): the method transferred here, unchanged except for the
  S04 reader, the two-date gates and the screens noted below.
- #740 (weals-theater, plan only): tests on the **same S19A** starts whether an onset
  0.2–1 s before a wearer start beats one 0.2–1 s after it. That is a timing-symmetry
  diagnostic on the original data, not a transfer.
- #548 (ours) and #493 / auto-20261221-0711 (ours): the opposite recipient role (see
  above).
- #465 and auto-20261221-0728 / #738 (lemonleks, plan only): the shortage after
  non-wearer **ends** on S04. That is a different cue.
- #104, #124 and #129: pooled overlap and shortage against shifts and rotations, with
  no own-cycle time scale and no identified recipient. #404: an audio check of S04
  wearer marks. We use its conclusion only to motivate the transfer.
- #569 (reciprocity of overlaps) and #435 (tempo when starting into clicks): different
  outcomes.

## Data

- [S04](../SOURCES.md#s04-may-recordings): the 27 first-sheet worksheets listed in
  `experiments/inputs.sha256`, SHA-256 checked before reading. sw140b clips 19, 21
  and 26 are not in that inventory (overlapping views, repository rule) and are not
  used. Columns: `Coda size` (col 0), `Focal` (col 1), and click arrival times in s
  from col 4. Times are exact binary fractions of the stored doubles (`Fraction`).
- **Dates:** S04 has no date column. The S04 source record gives 20 and 23 May 2018.
  Tag names follow the DSWP day-of-year convention (sw140 = day 140 of 2018 =
  20 May). The scorer checks this convention against the data. For every S19A tag,
  the most common [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`
  `Date` among its codas (joined on `codaNUM2018`) must equal the day-of-year date.
  The scorer aborts otherwise, and it asserts that sw115b, sw133b and sw134a fall
  in 2016.
- [S19A](../SOURCES.md#s19a-retagged-deployment): `Tag` and `codaNUM2018` only, used
  for the date check.

## Rows and screens (whole annotations, before any case)

1. **Sheet without roles:** a sheet with any `Focal` value other than 0 or 1 supplies
   no case and no covariate (`focal unknown`). Its rows still count for duplicate
   flags and for clusters.
2. **Unknown end:** a row whose coda size differs from its number of listed times, or
   with fewer than 2 times. A blocked span runs from its first listed click to its
   last listed click + 7 s. Entering a blocked span censors follow-up. An origin
   inside one is excluded (`origin blocked`). An unknown-end **non-wearer** row still
   supplies its first click to the onset cue and the onset count, as in #737. It
   never enters an end-based covariate. An unknown-end wearer row never enters `w`.
3. **Cross-view duplicates (rule 7):** a wearer row and a row of **any** role on
   **another tag of the same date** (all sheets, including those without roles) with
   equal click count and every gap within 2 ms (exact) are **both** flagged.
4. **Screens (sensitivity only, not in the primary):**
   - *Shared clicks:* a non-wearer row with ≥ 2 clicks within 1 ms of the clicks of
     one wearer row in the same sheet, or whose first click is within 1 ms of any
     wearer click.
   - *Echo copy:* a non-wearer row with the same click count as a wearer row in the
     same sheet, every gap within 2 ms, and its onset 0–1 s after that wearer onset.

   The screens use whole rows, including clicks after t, so they are data cleaning,
   not a forecast. The primary keeps every known-role non-wearer row, as #737 did. The
   shared-click screen does enter the verdict as a **gate** (below): a "supported"
   result must survive it, because a non-wearer first click within 1 ms of the
   wearer's own first click would trivially set the cue at the event.

## Clusters, cases and follow-up

- Per sheet, sort all rows (any role) with times by (first click, line). A row joins
  the current cluster if its first click is at most **30 s** after the latest last
  click so far. Cluster end = the largest last click in the cluster.
- **Case:** the origin is the last click `E` of a wearer row `W` with a known end. The
  target is the next wearer row `W'` in the same sheet (by first click, then line).
  Follow-up runs from E to the first of:
  1. `W'` starts at S' in the same cluster with S' − E ≤ 60 s. This is an **event**
     at e = S' − E.
  2. 60 s elapsed (censored).
  3. The cluster end (censored). Beyond the cluster, annotation coverage is unknown,
     not silence.
  4. The first click of any flagged row in the sheet with first click in (E, stop)
     (censored). A flagged `W'` therefore censors at its start and is never an event.
  5. Entry into a blocked span (censored).
- **Exclusions.** Each candidate wearer row is counted once, under the first reason
  that applies:
  - `focal unknown`: every row of a sheet without roles.
  - `unknown end`: W is an unknown-end row.
  - `duplicate flag`: W is flagged, or a flagged row in the sheet has
    [first click, last click] meeting [E − 60 s, E]. Only marks available at E are
    used (rule 13).
  - `own overlap`: W' starts at or before E (the wearer is still calling).
  - `origin blocked`.
  - `no follow-up`: the follow-up length is 0.
  - otherwise `retained`. A retained row with no later wearer row is censored.

  The scorer prints a reconciled total. It also prints how many cases the duplicate
  rule removes, as an exclusion, and how many it censors.
- The wearer is silent throughout follow-up: the interval starts at its own last click
  and stops at its next first click.

## Covariates at time t (sheet time, t = E + elapsed)

Window edges are compared exactly. "Non-wearer rows" means every `Focal` = 0 row of a
role sheet in the primary, and the unscreened rows in the screen sensitivity.

- **Cue** `z_on = 1` if some non-wearer row has its **first click** in (t − 1, t].
- Base 1, `z_end = 1` if some non-wearer row with a known end has its last click in
  (t − 2, t]. This is the #465 shortage cue.
- Base 2, `a = log(1 + n_end)`, where n_end is the number of known-end non-wearer rows
  with last click in (t − 60, t − 2].
- Base 3, `b = log(1 + n_on)`, where n_on is the number of non-wearer rows with first
  click in (t − 60, t − 1].
- Base 4, `w = log(1 + m)`, where m is the number of known-end wearer rows with last
  click in (t − 60, t]. This includes W.
- The time scale is elapsed time since W's last click. Each tag has its own free
  baseline hazard (stratum = tag). This is the own-cycle control.

## Model and score (same as #737)

Stratified Cox partial likelihood with Breslow ties. For an event at elapsed time e in
stratum s, the risk set is every interval in s with follow-up length ≥ e, including the
event. Each member is evaluated at its own t_j = E_j + e in its own sheet.

- The maximised objective is Σ_i [x_i·β − log Σ_{j∈R_i} exp(x_j·β)] − (λ/2)‖β‖², with
  λ = 1 (absolute, not scaled by n). Newton–Raphson starts from β = 0 and stops when
  max |step| < 1e-10, after at most 100 iterations, in float64.
- The **full model** is x = (z_on, z_end, a, b, w). The **base model** is
  x = (z_end, a, b, w).
- **Held-out gain:** leave one date out. Fit both models on the other date and score
  the held-out date. For each held-out event,
  log p_i = x_i·β − log Σ_{R_i} exp(x_j·β). The gain is the mean over all held-out
  events of (full − base), in nats per event. Per-date gains are printed.
- **β_on** comes from the full model fitted on both dates. HR = exp(β_on).
- **Per-date fits:** the full model is refitted on each date alone. With two dates
  this is the same as dropping the other date from training (the dominant-group
  check). The full model is also refitted without the tag with the most events.
- **Profile-likelihood 95% interval** for β_on: the set where twice the drop in the
  penalised log partial likelihood (other coefficients re-maximised) is ≤ 3.8415,
  found by bisection to 1e-6. It is model-based and treats risk-set contributions as
  independent. It is reported as such.
- **Approximate power** at HR 2.0: Φ(ln 2 / SE − 1.6449). SE is the square root of the
  z_on diagonal of the inverse penalised information at β̂. Reported as approximate.

## Descriptive counts

- O = the number of events with z_on = 1. E_own = Σ_i mean_{j∈R_i} z_on,j: the expected
  number of cue events at equal elapsed time in the same tag if β = 0. E_rot = the mean
  of O over rotations.
- By date and by tag: intervals, events, O and E_own. The scorer reports the share of
  events and cue events from the dominant tag.
- **Lag split (pre-registered, no gate):** the lag of a cue event is t minus the latest
  non-wearer first click in (t − 1, t]. O and E_own are reported by lag bin [0, 0.2],
  (0.2, 0.5] and (0.5, 1] s. Here E_own per bin is Σ_i mean_{j∈R_i} [latest lag of j
  falls in the bin]. This repeats the #737 post hoc split, now stated in advance.

## Rotation null

For r = 1..499, use one `random.Random(20261221)` generator. Draws are taken in the
order rotation, then role sheet (sorted by stem), then cluster (start order). Sheets
without roles draw nothing. For each cluster, k = `randrange(1000000)` and the offset
is u = k/1000000 · L, with L = cluster end − cluster start (exact). Every non-wearer
row of the cluster used in the primary is shifted by u as a block: its first click and,
if it has a known end, its last click. A row whose shifted first click is ≥ the cluster
end is moved back by L. Wearer rows, flags, intervals, follow-up and blocked spans stay
as observed. Clusters with L = 0 are not rotated and draw nothing. The full model is
refitted, and β_on,r and O_r are recorded.

- p_upper = (1 + #{β_on,r ≥ β̂_on}) / 500 is the predicted direction.
  p_lower = (1 + #{β_on,r ≤ β̂_on}) / 500 is the opposite direction. With 0 rotations
  p is unknown and "supported" is impossible.

## Verdict (checked in this order)

1. **Evidence gap** if there are fewer than 100 events or E_own < 15.
2. **Supported (transferred, exploratory)** only if all of these hold: β_on > 0;
   p_upper ≤ 0.05; pooled held-out gain > 0; β_on > 0 on each date fitted alone; and
   β_on > 0 with the shared-click screen applied (refitted).
3. **Failed transfer** if β_on ≤ 0 and the profile upper bound for HR is < 1.5 (an
   increase of 1.5× or more is excluded), or if β_on < 0 with p_lower ≤ 0.05. A
   shortage is never support.
4. Otherwise **inconclusive**. If approximate power < 0.5, the page says the test was
   underpowered.

A supported result is only "consistent with" the wearer starting into other codas.
Both whales could follow a third voice or a shared cue that the model does not see, and
a lag-split excess concentrated in [0, 0.2] s would be consistent with annotation or
near-simultaneous starts rather than a heard reaction.

## Sensitivity (reported, no gate except the shared-click screen above)

- Cue window (0.2, 1] instead of (0, 1].
- Shared-click screen, and shared-click plus echo-copy screens, applied to every
  non-wearer covariate and refitted.
- Without the tag with the most events, removed from the data and refitted.
- The 0711 duplicate rule (wearer rows compared only with wearer rows).

## Self-tests (`--test`, synthetic, run before the data)

- A non-wearer first click after t never sets z_on(t). One exactly at t does. One
  exactly at t − 1 does not (the window is open at the left). An end after t never
  sets z_end(t).
- Clicks after t cannot enter any covariate: moving a cue row's later clicks (and so
  its end) beyond t leaves z_on, b and w unchanged, and it can only remove that row
  from z_end and a.
- Selection path: a flagged W, a flagged row in [E − 60, E], an unknown-end W, an
  origin inside a blocked span and an own overlap each exclude with the right reason.
  A flagged W' and a flagged row starting inside follow-up censor at that row's first
  click and never exclude the case. Accounting reconciles.
- A planted join (wearer starts 0.1–0.9 s after non-wearer onsets) gives β_on > 0. A
  planted **reverse** effect (the wearer never starts within 1 s after an onset) gives
  β_on < 0, and the verdict function never returns "supported" for it.
- Rotations = 0 gives p = None and no "supported". A failing shared-click gate blocks
  "supported".
- The Newton fit matches a grid optimum on a small example.

## Independent check

A separate agent receives only this plan, not the scorer, and writes
`experiments/may_wearer_join_check.py`. It has its own reader, screens, intervals and
Cox fit, with the same model, objective, penalty and covariates. Counts must match
exactly. β, gains, E_own and profile bounds must agree within 1e-6, and the rotation
statistics must agree with the same seed and draw order. Any difference is explained.

## Strongest competing explanation and limits stated in advance

The strongest rival is shared activity plus annotation. Both streams start codas in
the same bursts, and a near-coincident pair of first clicks may be one train split
across two roles. The own-cycle time scale, the onset count `b`, the rotation, the
shared-click gate and the lag split address parts of this. A third whale driving
both cannot be excluded by timing. Non-wearer voices are not separated. A
non-wearer onset annotated on the wearer's tag need not be what the wearer heard,
and travel time is unknown. The worksheets are excerpts, and "no annotated wearer
start" is not silence, so follow-up stops at cluster ends. There are only two
dates. Cases are not animals, and sw140a and sw140b may record the same whales.

## Data already seen

S04 has been used by many earlier tests, including our auto-20261221-0711 (non-wearer
onsets after wearer onsets) and auto-20261221-0728 (the wearer's own-cycle Cox model
with non-wearer **ends** as cue: 258 cases, 248 starts). So the case set, the clusters
and the duplicate flags (2 rows under the any-role rule) are known. No wearer start
count, rate or hazard relative to non-wearer **onsets** has been computed on S04 by us,
and we know of no upstream PR that has. Hence exploratory.
