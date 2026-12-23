# Plan: does a coda with steady pulse spacing draw the tag wearer's next coda sooner?

Frozen before any hazard, interval or wearer-start count for this question was
computed. Branch commit 1. Exploratory: the recordings (S19A, 2014–2016 DSWP tags) have
been used by many earlier tests, so this is a check on reused data, not a biological
replication.

## Acoustic distinction and the question

Each sperm whale click is a train of pulses, and the interval between the pulses (IPI)
is set by the size of the head. Measured from a recorder in front of the head, the
pulses are regular. Off the axis of the head, the pulse structure gets distorted and
the measured interval wanders ([Zimmer et al. 2005](../SOURCES.md#s-oax-off-axis-pulse-structure),
usual clicks). The S19A table stores one IPI per click for every annotated coda, from
every voice the tag heard. On the wearer's own codas (tag on its back) the first three
IPIs almost always agree within 0.09 ms. On other voices' codas they often do not.

**Cue.** Another voice's coda is **steady** if its first three stored IPIs span at most
0.09 ms (max − min ≤ 0.09 ms, exact arithmetic on the stored decimals). Otherwise it is
**unsteady**. A coda with fewer than three positive IPIs among IPI1–IPI3 is **unrated**.

- **H_dir (steady codas draw replies):** at the same time since the wearer's own last
  coda ended and with the same recent activity, the wearer is more likely to start a coda
  in the 5 s after a steady other-voice coda ends than after an unsteady one.
  **Prediction:** β_steady > 0 (hazard ratio above 1).
- **H_null (steadiness is irrelevant):** once the wearer's own cycle, the recent
  activity and the recent share of steady codas are matched, the steadiness of the coda
  that just ended adds nothing. β_steady ≈ 0.

Caller: an unidentified other voice on the wearer's tag (`Focal` = 0). Recipient: the
tag wearer (`Focal` = 1, identified by the tag). Behaviour: the start of the wearer's
next annotated coda. Prediction time: every moment t of a wearer silence interval;
features use only codas that have **ended** by t. Horizon: the cue counts for 5 s after
the other coda's end. Unit: a wearer silence interval (case), grouped by tag (stratum)
and recording date (fold).

**Strongest competing explanation: distance and recording quality.** A nearby caller
gives a louder, cleaner click, so its IPIs are steadier, and nearby whales may be the
ones that interact. A stretch with good recording conditions could also have steady IPIs
and more complete annotation. The design controls the recent share of steady codas
(segment quality), but it cannot separate direction from distance. A supported result
would be **consistent with** directed codas drawing replies, or with a closer caller
drawing replies. It would identify neither. A second rival is masking by the wearer's
own clicks: an other-voice coda overlapping the wearer's coda is harder to measure and
falls in the wearer's own pause. The time scale (time since the wearer's own end) and
the own-activity covariate address this, and a sensitivity analysis treats overlapped
cue rows as unrated.

## Prior work checked

- **#403** (ours, T-403): the IPI *level* of the other voice (larger whale) vs the
  wearer starting within 3 s. Failed. That cue is the mean IPI compared with the
  wearer's; here it is the *spread* of IPIs within one coda, a measurement-quality /
  direction cue, not size.
- **#386** (ours, T-386): the IPI of the coda matching the answered voice (voice
  identity) vs a faster reply. Failed. Different cue (match of IPI level between codas).
- **#120**: pulse spacing in an intervening click vs return timing (5% timing rule).
  Different cue (spacing level ratio) and different outcome (return time error).
- **#59, #60, #85, #192**: changes in pulse spacing between calls vs turns, or repeat
  measurements. Turn outcomes or measurement checks, not a reply hazard.
- **#542, #423**: received level changes vs coda duration or gaps. Level, not pulse
  consistency.
- **#465 / our own-cycle run (auto-20261221-0413)**: the Cox own-cycle model for the
  reply shortage. We reuse its case definition and time scale as the *base* model. The
  question differs: there, does any other coda ending change the wearer's hazard; here,
  among other codas, does a steady one change it relative to an unsteady one. The cue
  is a property of the click structure that no earlier test used, so this is not a
  re-threshold or mirror of that result.
- Our other local runs (overlap tempo, audience, vowel, click avoidance, prolongation,
  join cycle) use timing or labels, never within-coda IPI spread.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) `S19A/dswp-2014-2016-retagged-maor-2025.csv`.
  Columns: `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI3`, `Focal`, `Whale`,
  `codaNUM2018`.
- [S01](../SOURCES.md#s01-dominica-dialogues) `S01/DominicaCodas.csv`, only `Date`, joined
  on `codaNUM2018`. A tag's date is the most common S01 date among its codas (never from
  memory or the S19A `Date` column). The script asserts sw115b, sw133b and sw134a fall
  in 2016.
- Hashes checked against `experiments/ipi-clarity.sha256` before reading.
- **Already examined:** in earlier local runs, click counts, roles, duplicate flags,
  clusters and the own-cycle hazard (HR 0.78 for any other end within 2 s). For this
  plan we looked only at the distribution of the full-coda IPI range by `Focal`:
  wearer rows median 0.025 ms (90th percentile 0.083 ms), other-voice rows median
  0.083 ms (75th 0.51, 90th 2.0 ms), and that IPIs are present on almost every click.
  The 0.09 ms edge was set from that look (between 10 and 11 steps of the 1/120 ms
  grid, and between 11 and 12 steps of the 1/125 ms grid used on sw115b, sw133b,
  sw134a, so no grid value lands on the edge). No outcome was examined.

## Rows and click times

- Click times: `TsTo` plus cumulative stored ICIs in exact `Fraction` arithmetic.
  Stop at the first non-positive ICI. A row is **complete** if `nClicks` ≤ 40 and all
  clicks are known; its end is the last click. Rows with more than 40 clicks (only 40
  ICIs stored) or missing ICIs have **unknown end**; missing ICIs are never filled.
- Steadiness: from the stored strings of `IPI1`–`IPI3` as exact fractions. Rated only if
  all three are > 0 and `nClicks` ≥ 3. Steady iff max − min ≤ 9/100 ms.
- Wearer row: `Focal` = 1.0. Other-voice row: `Focal` = 0.0. Blank `Focal` (sw133b) =
  unknown; such a tag supplies no cases but its rows count for duplicate flags.

## Duplicate flags (rule applied before any selection)

A wearer row (`Focal` = 1) and a row on **another tag of the same date** with equal click
count and every stored ICI within 2 ms (exact) are **both** flagged. Flagged rows never
enter a case or a feature:

- a flagged row whose span [start, reach] intersects the history window [E − 60 s, E]
  excludes the case (reason `duplicate flag`), as does a flagged origin W;
- a flagged row starting after E (including a flagged next wearer row W') **censors**
  follow-up at its start (it never becomes an event). Eligibility thus uses only marks
  available at E.

The script reports how many cases the rule excludes and how many follow-ups it censors.

## Clusters and follow-up (as in the own-cycle model)

- Per tag, sort rows by (start, file line). A row joins the current cluster if its start
  is at most 30 s after the latest reach so far (end if complete, else last known
  click). Cluster end = largest reach.
- **Case**: the end E of a complete, unflagged wearer row W. Target: the next wearer row
  W' on the tag (by start, then line). Follow-up from E until the first of:
  W' starts in the same cluster within 60 s → **event** at e = S' − E; 60 s (censored);
  cluster end (censored: no annotation after the cluster is not silence); start of a
  flagged row (censored); entry into a **blocked span** (censored): for every other-voice
  row with unknown end, [last known click, last known click + 10 s] (≤ 5 s of unknown
  clicks plus the 5 s cue window).
- Exclusion reasons, first that applies, every candidate wearer row counted once:
  `focal unknown`, `unknown end`, `duplicate flag`, `own overlap` (W' starts at or
  before E), `origin blocked`, `no follow-up`, else `retained`. The script prints a
  reconciled total.

## Covariates at time t (t = E + elapsed; only rows with end ≤ t)

Window edges compared exactly. "Other rows" = complete other-voice rows.

- `s` (test) = 1 if some **steady** other row has end in (t − 5, t], else 0.
- `z` = 1 if any other row (rated or not) has end in (t − 5, t], else 0.
- `q` = steady share among **rated** other rows with end in (t − 60, t − 5] (0 if none).
- `a` = log(1 + number of other rows with end in (t − 60, t − 5]).
- `w` = log(1 + number of complete unflagged wearer rows with end in (t − 60, t]).
- Time scale: elapsed time since the wearer's own last end; baseline hazard free per tag
  (stratum = tag).

## Model and score

Stratified Cox partial likelihood, Breslow ties. For event i in stratum (tag) s at
elapsed e_i, the risk set R_i = cases j in s with follow-up length ≥ e_i (including i),
each evaluated at its own t_j = E_j + e_i.

- Objective (maximised): Σ_i [x_i·β − log Σ_{j∈R_i} exp(x_j·β)] − (λ/2)‖β‖², λ = 1
  (absolute, not scaled by n), Newton–Raphson from β = 0, stop when max |step| < 1e-10
  (≤ 100 iterations), float64.
- **Full** x = (s, z, q, a, w). **Base** x = (z, q, a, w).
- **Held-out gain**: leave one date out; fit both models on the other dates; for each
  held-out event log p_i = x_i·β − log Σ_{R_i} exp(x_j·β) (held-out risk sets). Gain =
  mean over all held-out events of (log p_i full − log p_i base), nats/event. Per-date
  gains printed; a date is **scored** with ≥ 10 events.
- β_steady from the full model on all dates; HR = exp(β_steady).
- **Jackknife 95% CI**: refit without each date (all dates with ≥ 1 event);
  SE = sqrt((D−1)/D · Σ(β_(−d) − mean)²); CI = β ± 1.96 SE, reported as HR.
  Approximate power for HR 1.5: Φ(log 1.5 / SE − 1.645) (reported only).
- **Dominant date**: the date with most events is removed from the data (training) and
  the full model refitted; report β_steady.

## Descriptive counts

- Retained cases, events, censored; events with z = 1; O_s = events with s = 1; and
  E_s = Σ_i mean_{j∈R_i} s_j (expected with β = 0). Same for events with z = 1, s = 0.
- Stratified by date and by tag: cases, events, O_s, E_s, rated/steady other rows.
  Report how many events and how many s = 1 events come from the dominant tag.
- Steady share of rated other rows by tag and by local voice (`Whale`).

## Null: steadiness labels shuffled within clusters

Times, roles, flags, cases and follow-up stay as observed. For permutation r = 1..499,
one generator `random.Random(20261221)`; for each tag (sorted), each cluster (start
order), take its rated complete other-voice rows in (start, line) order and apply
`rng.shuffle` to their steady labels (only when there are ≥ 2 such rows). Recompute
s and q, refit the full model and record β_steady,r.

- p_upper = (1 + #{β_r ≥ β_steady}) / 500 (predicted direction);
  p_lower = (1 + #{β_r ≤ β_steady}) / 500 (opposite).
- With 0 permutations p is unknown and "supported" is impossible.

## Verdict (in this order)

1. **Evidence gap** if fewer than 100 events, or fewer than 20 events with s = 1, or
   fewer than 20 events with z = 1 and s = 0.
2. **Supported (H_dir)** only if all hold: β_steady > 0; p_upper ≤ 0.05 (permutations
   ≥ 1); held-out gain > 0; gain > 0 on at least half of scored dates; β_steady > 0
   after removing the dominant date and refitting.
3. **Refuted (H_dir)** if β_steady ≤ 0 and the jackknife CI upper bound for HR < 1.5
   (a rise to 1.5× or more excluded), or if β_steady < 0 with p_lower ≤ 0.05 (an
   association in the opposite direction is never support).
4. Otherwise **inconclusive**.

## Sensitivity and placebo (reported, not used for the verdict)

- Edge 0.05 ms and 0.20 ms instead of 0.09 ms.
- Cue window 2 s instead of 5 s (for s and z; history windows shift accordingly).
- Masking: other rows whose span overlaps any wearer row's span are treated as unrated.
- Without tag sw061b (removed from the data and refitted).
- **Future placebo**: replace s and z by s_f, z_f computed for the window (t, t + 5]
  (the placebo moment t + 5's own past), keeping q, a, w as at t. This uses codas that
  have not ended by t, so it is a diagnostic only: if β for s_f is as large as β_steady,
  steady codas cluster around wearer starts without order, which is consistent with a
  shared situation rather than a response.

## Self-tests (`--test`, synthetic, run before the data)

- An other row ending after t never sets s(t) or z(t); one ending exactly at t does;
  (t − 5, t] is open on the left.
- Steadiness: exact edge (range exactly 0.09 → steady; 0.0900001 → unsteady), unrated
  with a zero IPI, decimal strings compared as fractions.
- Selection path: flagged W, flagged row in the history window, unknown-end W, own
  overlap, origin in a blocked span each exclude with the right reason; a flagged W'
  and a flagged row after E censor at their start; the reconciled total adds up.
- A planted effect (wearer starts drawn after steady codas) gives β_steady > 0 and the
  shuffle p_upper small; a planted **reverse** effect (starts after unsteady codas) gives
  β_steady < 0 and the verdict is never "supported".
- Permutations = 0 gives p = None and never "supported".
- Newton fit matches a brute-force grid optimum on a small example.

## Independent check

A separate agent receives only this plan and writes `experiments/ipi_clarity_check.py`
with the same model, objective, penalty and covariates and its own parser and solver.
Counts must match exactly; β, gains and E_s within 1e-6; the permutation statistic with
the same seed and draw order.

## Limits stated in advance

Cases are wearer silence intervals, not animals; several tags share dates and one whale
(sw061b) dominates. Other voices are not identified; the IPI is the one annotated on the
wearer's tag. Steadiness is a measurement property: it can reflect direction, distance,
noise, overlap or annotation effort. "No annotated wearer start" is not silence;
follow-up stops at cluster ends. The off-axis premise comes from usual clicks, not
codas.
