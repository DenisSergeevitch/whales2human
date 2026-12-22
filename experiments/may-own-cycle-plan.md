# Plan: does the own-cycle reply shortage transfer to the May 2018 tags?

Frozen before any interval, hazard or count for this question was computed on S04.
Branch commit 1. Status: **exploratory transfer check** (see "Data already seen").

## Question and the two explanations

On the 2014–2016 Dominica tags (S19A), a tag wearer seldom starts a coda in the 2 s
after another whale's coda ends. [#465](https://github.com/DenisSergeevitch/whales2human/pull/465)
showed that most of that shortage (0.46× against rotation) is the wearer's own pause
after calling: at equal time since the wearer's own last coda ended, the rate was
0.78× (hazard ratio, HR), a small residual. That residual is the only part that could
be a reaction to the other whale. It comes from one set of deployments, dominated by
one tag (sw061b).

**Does the residual hold on independent encounters: the May 2018 tags sw140a, sw140b
(20 May 2018) and sw143a (23 May 2018) in the [S04](../SOURCES.md#s04-may-recordings)
worksheets of Gubnitsky et al. (2025)?** Other whales, other days, a different
annotation team and method.

- **H_turn (the wearer holds back after another coda):** at the same time since the
  wearer's own last coda ended, the wearer is less likely to start a coda in the 2 s
  after a non-wearer coda ends than at moments without such an ending.
  **Prediction:** β_cue < 0 (HR < 1).
- **H_own (own cycle only):** once elapsed time since the wearer's own last end is
  matched, a non-wearer ending adds nothing. **Prediction:** β_cue ≈ 0.

- **Acoustic distinction (cue):** the last click of an annotated non-wearer coda
  (`Focal` = 0) in the last 2 s.
- **Prediction time:** every moment t of a wearer silence interval. Only codas that
  have finished by t (last click ≤ t) enter any covariate.
- **Caller:** any non-wearer voice (not separated in S04). **Recipient:** the tag wearer
  (`Focal` = 1).
- **Behavior and horizon:** the wearer's next coda onset (first click), within 60 s of
  its own last end, inside the same activity cluster.
- **Unit:** wearer silence interval in one worksheet (a case, not an animal). Folds are
  recording dates (two). Counts are reported per date and per tag.
- **Expected direction:** HR < 1. An excess (HR > 1) is never support.

## Prior work checked

- #465 (our own-cycle test on S19A, 2014–2016): the method transferred here. This run
  uses different whales, dates and annotators; it is not a re-threshold or mirror. The
  concrete reason it answers a different question: whether the residual transfers
  beyond the encounters where it was found (the progress bar's "transferred" check).
- #124 (shortage O/E 0.49 on tags, including a 2018 replication) and #104 (0.55×):
  raw shortage against shifted or rotated trains; no own-cycle time scale.
- #404: S04 audio holds no loud unmarked wearer codas in the 2 s after another coda, so
  the 2018 shortage is not a missing-mark artefact. It did not condition on the
  wearer's own elapsed time.
- #359 (own last *start* on S01, side count), #138 and #213 (the 2.5–3.5 s delayed
  peak), #69 (own rhythm beat equal delays on May dates; a timing forecast of the
  returning voice, not a hazard ratio for the cue at matched elapsed time).
- Our local runs: auto-20261221-0711 transferred the *onset-join* rule to S04 (a
  different cue and outcome: other voices starting after a wearer onset). The
  shortage residual was never tested on S04 by us or upstream.

## Data

- [S04](../SOURCES.md#s04-may-recordings): the 27 first-sheet worksheets listed in
  `experiments/inputs.sha256` (SHA-256 checked before reading). sw140b clips 19, 21 and
  26 are not used (overlapping views, repository rule). Columns: `Coda size` (col 0),
  `Focal` (col 1), click arrival times (s) from col 4. Times are exact binary fractions
  of the stored doubles (`Fraction`).
- **Dates:** S04 has no date column. The S04 source record gives 20 and 23 May 2018.
  Tag names follow the DSWP day-of-year convention (sw140 = day 140 of 2018 = 20 May).
  The scorer checks the convention against the data: for every S19A tag, the most
  common [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` `Date` among
  its codas (joined on `codaNUM2018`) must equal the day-of-year date; it aborts
  otherwise and asserts sw115b, sw133b and sw134a fall in 2016.
- [S19A](../SOURCES.md#s19a-retagged-deployment): `Tag`, `codaNUM2018` only, for the
  date check.

## Rows and screens (whole annotations, before any case)

1. **Sheet without roles:** a sheet with any `Focal` value other than 0 or 1 supplies
   no case and no covariate (`focal unknown`). Its rows still count for duplicate flags.
2. **Unknown end:** a row whose coda size differs from its number of listed times, or
   with fewer than 2 times. A blocked span runs from its first listed click to its last
   listed click + 7 s. Entering a blocked span censors follow-up; an origin inside one
   is excluded (`origin blocked`). Such a row never enters a covariate.
3. **Cross-view duplicates (rule 7):** a wearer row and a row of **any** role on
   **another tag of the same date** (all sheets, including those without roles) with
   equal click count and every gap within 2 ms (exact) are **both** flagged. This is
   broader than auto-20261221-0711, which compared wearer rows only with wearer rows.
4. **Shared clicks:** a non-wearer row with ≥ 2 clicks within 1 ms of clicks of one
   wearer row in the same sheet, or whose first click is within 1 ms of any wearer
   click, is removed from covariates (possible double annotation).
5. **Echo copy:** a non-wearer row with the same click count as a wearer row in the
   same sheet, every gap within 2 ms, and onset 0 < lag ≤ 1 s after that wearer onset,
   is removed from covariates.

## Clusters, cases and follow-up

- Per sheet, sort all rows (any role, including screened rows) by (first click, line).
  A row joins the current cluster if its first click is at most **30 s** after the
  latest last click so far. Cluster end = largest last click in the cluster.
- **Case:** origin is the last click `E` of a wearer row `W`. Target: the next wearer
  row `W'` in the same sheet (by first click, then line). Follow-up runs from E to the
  first of:
  1. `W'` starts at S' in the same cluster with S' − E ≤ 60 s → **event** at e = S' − E;
  2. 60 s elapsed (censored);
  3. cluster end (censored: beyond the cluster, annotation coverage is unknown, not
     silence);
  4. the first click of any flagged row in the sheet with first click in (E, stop)
     (censored). A flagged `W'` therefore censors at its start and is never an event;
  5. entry into a blocked span (censored).
- **Exclusions**, each candidate wearer row counted once, first reason that applies:
  `focal unknown`; `unknown end` (W is an unknown-end row); `duplicate flag` (W
  flagged, or any flagged row in the sheet with [first click, last click] meeting
  [E − 60 s, E], i.e. only marks available at E); `own overlap` (W' starts at or
  before E: the wearer is still calling); `origin blocked`; `no follow-up` (length 0);
  else `retained`. A retained row with no later wearer row is censored. The scorer
  prints a reconciled total, and how many cases the duplicate rule removed or censored.
- The wearer is never already calling inside follow-up: the interval starts at its own
  last click and stops at its next first click.

## Covariates at time t (sheet time, t = E + elapsed)

Window edges are exact.
- **Cue** z = 1 if some retained non-wearer row (not screened, not unknown-end) has its
  last click in (t − 2, t], else 0.
- Base 1 a = log(1 + n), n = retained non-wearer rows with last click in (t − 60, t − 2].
- Base 2 w = log(1 + m), m = wearer rows (not unknown-end) with last click in
  (t − 60, t], including W.
- Time scale: elapsed time since W's last click. Stratum: tag (free baseline hazard per
  tag). This is the own-cycle control.

## Model and score (same as #465)

Stratified Cox partial likelihood, Breslow ties. For an event at elapsed e in stratum
s, the risk set is every interval in s with follow-up length ≥ e (including the event),
each evaluated at its own t_j = E_j + e in its own sheet.

- Objective (maximised): Σ_i [x_i·β − log Σ_{j∈R_i} exp(x_j·β)] − (λ/2)‖β‖², λ = 1
  (absolute, not scaled by n). Newton–Raphson from β = 0, stop when max |step| < 1e-10,
  at most 100 iterations, float64.
- Full model x = (z, a, w). Base model x = (a, w).
- **Held-out gain:** leave-one-date-out (fit on one date, score the other). For each
  held-out event, log p_i = x_i·β − log Σ_{R_i} exp(x_j·β). Gain = mean over all
  held-out events of (full − base), nats per event; per-date gains printed.
- **β_cue** from the full model on both dates; HR = exp(β_cue).
- **Per-date fits:** the full model refitted on each date alone (= dropping the other
  date from training). 20 May has the most rows, so its removal is the dominant-group
  check. Also refit without the tag with most events.
- **Profile-likelihood 95% interval** for β_cue: the set where twice the drop in the
  penalised log partial likelihood (other coefficients re-maximised) is ≤ 3.8415,
  found by bisection to 1e-6. Model-based; it treats risk-set contributions as
  independent and is reported as such.
- **Approximate power:** Φ(|ln 0.78| / SE − 1.6449), SE = sqrt of the cue diagonal of
  the inverse penalised information at β̂. Reported as approximate.

## Descriptive counts

- O = events with z = 1. E_own = Σ_i mean_{j∈R_i} z_j: expected cue events at equal
  elapsed time in the same tag if β = 0. E_rot = mean over rotations of O.
- By date and by tag: intervals, events, O, E_own. Share of events and cue events from
  the dominant tag.

## Rotation null

For r = 1..499, one `random.Random(20261221)` generator, draw order rotation-major,
then sheet (sorted), then cluster (start order): k = `randrange(1000000)`, offset
u = k/1000000 · L, L = cluster end − cluster start (exact). Every retained non-wearer
row in the cluster is shifted by u as a block; a row whose shifted first click is
≥ cluster end is moved back by L. Wearer rows, flags, intervals, follow-up and blocked
spans stay as observed. Refit the full model; record β_cue,r and O_r. Clusters with
L = 0 are not rotated (no draw).

- p_lower = (1 + #{β_cue,r ≤ β̂}) / 500 (predicted direction);
  p_upper = (1 + #{β_cue,r ≥ β̂}) / 500. With 0 rotations p is unknown and
  "supported" is impossible.

## Verdict (checked in this order)

1. **Evidence gap** if fewer than 100 events, or E_own < 20 (too little exposure to the
   cue). Unlike #465 this gate uses the expected count, not O: a strong shortage
   lowers O, and must not turn into an evidence gap.
2. **Failed transfer (premise)** if O/E_rot ≥ 1: no raw shortage on these tags.
3. **Supported (transferred, exploratory)** only if all hold: β_cue < 0;
   p_lower ≤ 0.05; pooled held-out gain > 0; β_cue < 0 on each date fitted alone.
4. **Failed transfer** if β_cue ≥ 0 and the profile lower bound for HR is > 0.78 (the
   S19A residual excluded), or β_cue > 0 with p_upper ≤ 0.05 (an excess is never
   support).
5. Otherwise **inconclusive**. If approximate power < 0.5 the page says the test was
   underpowered.

A supported result is only "consistent with" the wearer holding back; another whale
could equally time its coda to end when the wearer is about to stay quiet.

## Sensitivity (reported, no gate)

- Cue window (0.25, 2] s.
- Duplicate rule of auto-20261221-0711 (wearer–wearer only).
- Full model without w.
- Without the tag with most events (removed from the data, refitted).

## Self-tests (`--test`, synthetic, run before the data)

- A non-wearer row ending after t never sets z(t); one ending exactly at t does.
- Selection path: a flagged W, a flagged row in [E − 60, E], an unknown-end W, an
  origin inside a blocked span and an own overlap each exclude with the right reason; a
  flagged W' and a flagged row starting inside follow-up censor at its first click and
  never exclude the case; screened non-wearer rows never enter z.
- Planted shortage gives β_cue < 0; planted **reverse** effect (starts concentrated
  after other ends) gives β_cue > 0 and the verdict never returns "supported".
- Rotations = 0 gives p = None and no "supported".
- The Newton fit matches a grid optimum on a small example.

## Independent check

A separate agent receives only this plan and writes `experiments/may_own_cycle_check.py`
with its own reader, screens, intervals and Cox fit (same model, objective, penalty,
covariates). Counts must match exactly; β, gains, E_own and profile bounds within 1e-6;
rotation statistics with the same seed and draw order. Any difference is explained.

## Strongest competing explanation and limits stated in advance

Shared activity and own rhythm on both sides: the non-wearer stream may end codas
when the wearer is in a slow phase of its own cycle for reasons other than reacting.
The own-cycle time scale and the rotation address parts of this; a third whale driving
both cannot be excluded by timing. Non-wearer voices are not separated, and a
non-wearer end annotated on the wearer's tag need not be what the wearer heard. The
worksheets are excerpts; "no annotated wearer start" is not silence, so follow-up stops
at cluster ends. Two dates only: cases are not animals, and sw140a and sw140b may record
the same whales.

## Data already seen

S04 has been used by many earlier tests, including our auto-20261221-0711 run (onset
join; per-sheet row counts, spans and non-wearer onsets after wearer onsets). Before
writing this plan the agent printed per-sheet row counts by role and annotated spans
(structural only). No wearer start hazard, no count of wearer starts after non-wearer
ends and no #124-style O/E for these sheets was computed in this run. #124 reported a
raw 2018 shortage, so the premise is not new. Hence exploratory.
