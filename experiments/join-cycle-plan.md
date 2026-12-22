# Plan: do other voices start into the tag wearer's codas beyond their own calling cycle?

Frozen before any hazard, interval or event count for this question was computed. Branch
commit 1. **Exploratory**: the recordings (S19A, 2014–2016 DSWP tags) have been used by many
earlier tests. An earlier local run of ours (auto-20261221-0356, open as #457) already
counted other-voice onsets inside wearer codas on this file: 313 against 179.2 expected under
a within-cluster rotation (1.75×). So the raw excess is known. What has not been computed is
whether it survives each other voice's own calling cycle.

## Question and the two explanations

[#104](https://github.com/DenisSergeevitch/whales2human/pull/104) reports that another
voice starts a coda inside an ongoing coda more often than rotated trains predict (1.77×,
about 1.4× within bouts). #457 showed that double-annotated shared clicks do not explain it.
A rotation moves the wearer's train relative to the others and destroys every alignment,
including alignments that neither whale produced in reaction to the other. Suppose each
other voice calls on its own schedule (a coda, a pause of a typical length, the next coda),
and the wearer's codas tend to fall at the points where those schedules come due. Then other
voices would start inside wearer codas more often than under rotation, without any reaction
to the wearer's onset.

- **H_join (reaction to the wearer's onset):** at the same time since the other voice's own
  last coda ended, that voice is more likely to start a coda in the 1 s after a wearer coda
  onset than at other moments. **Prediction:** hazard ratio for the cue above 1
  (coefficient β_cue > 0).
- **H_own (own cycle):** the excess reflects other voices' own pauses. Once elapsed time since
  the voice's own last coda end is matched, the wearer onset adds nothing.
  **Prediction:** β_cue ≈ 0.
- A negative β_cue (others avoid starting just after a wearer onset) is **not** support for
  H_join.

Prediction time t is any moment in the other voice's silence. The predicted behavior is the
other voice's next coda start. The acoustic distinction is the onset (first click) of a tag
wearer coda within the last second, against no such onset.

## Why this is not a near-variant of our recent runs

Our run auto-20261221-0413 (own-cycle reply shortage) had the **wearer** as recipient, the
**end** of another coda as cue and a reply after the end as outcome. This plan has
**other voices** as recipients, the **onset** of a wearer coda as cue and starts *during*
the coda (joining or overlap) as outcome. It answers a different question from #104. The
overlap excess is the main evidence for coordinated overlap or chorusing. The shortage
concerns turn-taking after a coda. A reaction explanation of the overlap excess needs other
voices to respond within about a second of an onset. The shortage result says nothing about
that. Earlier tests of our own (#435 tempo at overlap, #451 click avoidance, #457
shared clicks) took the overlap as given. None asked whether the overlap is a reaction.

## Prior work checked

- #104 (overlap excess 1.77×, 1.4× within bouts) and #124: rotation and shift nulls only;
  no conditioning on the joining voice's own elapsed time.
- #129: assigning starts to tracks can create a 1.77 ratio; the original effect against
  independently rotated trains survived. Here roles are taken as annotated (limitation).
- #359: matched time since the other voice's own last start for the **delayed 2.5–3.5 s
  peak after an end** (93 expected vs 97 observed), not for onsets inside a coda.
- #213 and #138: the delayed peak; #319: interior click coincidences inside overlaps;
  #42: another voice entering did not predict an early ending of the entered coda (outcome
  is the entered coda, not the joiner's timing).
- #416 (ours): two other voices overlapping each other and the wearer joining. The
  recipient there was the wearer.
- #457 (ours, local auto-20261221-0356): shared clicks do not explain the excess. Used
  rotation only.
- #435, #451 (ours): consequences of overlap for the wearer's tempo and click timing.

New here: the recipient is the joining voice, its own elapsed time since its own last coda
end is the time scale, and the baseline hazard is free per tag. Scoring is on held-out
dates with an exact, seeded within-cluster rotation of the wearer.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment)
  `S19A/dswp-2014-2016-retagged-maor-2025.csv` (Assayag, Gero, Paradise and Diamant 2026).
  Columns used: `Tag`, `REC`, `Whale`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`,
  `codaNUM2018`.
- [S01](../SOURCES.md#s01-dominica-dialogues) `S01/DominicaCodas.csv` (Sharma et al. 2024),
  only `Date`, joined on `codaNUM2018`. A tag's date is the most common S01 date among its
  codas. No date is taken from memory or from S19A's `Date` column. The script asserts that
  sw115b, sw133b and sw134a come out in 2016.
- Hashes checked against `experiments/join-cycle.sha256` before reading.

## Rows and click times

- Times are exact integers (units of 1e-22 s) from the stored decimal strings. Click times
  are `TsTo` plus cumulative ICIs. Accumulation stops at the first non-positive ICI. A row is
  **complete** if `nClicks` ≤ 40 and all `nClicks − 1` gaps are present. Its end is then the
  last click. Rows with more than 40 clicks (only 40 ICIs stored) or missing gaps have
  **unknown end**. Missing ICIs are never filled with 0. Every row's **start** is known.
- Wearer row: `Focal` = 1.0. Other-voice row: `Focal` = 0.0. Blank `Focal` (tag sw133b):
  the tag has no wearer and supplies no cases. Its rows count only for duplicate flags.
- **Voice** = (Tag, REC, Whale) for other-voice rows. Role numbers are local, so one voice
  never spans two RECs or two tags.

## Duplicate flags (rule applied before any selection)

A wearer row and a row on **another tag of the same date** are **both** flagged when they
have equal click count and every one of the n − 1 gaps is within 2 ms (exact). A flagged
row never enters a case as origin, target or covariate. If a flagged row starts at or
before the origin and reaches the 60 s history window, the interval is excluded. If a
flagged row starts after the origin, follow-up is censored at its start. Eligibility
therefore uses only marks available at the prediction time. The script reports how many
intervals the rule excludes and how many it censors.

## Clusters, intervals and follow-up

- Per tag, sort all rows by (start, file line). A row joins the current cluster if its start
  is at most **30 s** after the latest reach so far (end if complete, else last known click).
  Cluster end = largest reach in the cluster.
- **Case = other-voice silence interval.** For each voice, take its rows in (start, line)
  order. Origin: the end `E` of row `A`, which must be complete and unflagged. Target: the
  voice's next row `B`. Follow-up runs from `E` until the first of:
  1. `B` starts at `S`, with `S` in the same cluster and `S − E` ≤ 60 s → **event** at
     elapsed `e = S − E`;
  2. 60 s elapsed (censored);
  3. cluster end (censored: no annotation after the cluster is not silence);
  4. start of a flagged row on the tag (censored);
  5. entry into a **blocked span** (censored): for each **wearer** row with unknown end,
     from its last known click to that click + 3 s (assume ≤ 1 s of unknown clicks plus
     the 2 s end window).
- Exclusions. Every candidate other-voice row is counted once, under the first reason that
  applies:
  - `focal unknown`: the tag has no wearer labels;
  - `unknown end`: A has an unknown end;
  - `duplicate flag`: A or B is flagged and B starts at or before the stop, or a flagged
    row with start ≤ E and reach ≥ E − 60 s exists;
  - `own overlap`: B starts at or before E;
  - `origin blocked`: E lies inside a blocked span;
  - `no follow-up`: follow-up length 0;
  - otherwise `retained`.
  A row with no later row of its voice is retained if its follow-up is positive (censored).
  The script prints a reconciled total over all other-voice rows.

## Covariates at absolute tag time t = E + elapsed

Edges are compared exactly. Only marks available at t enter. Onsets need only the first
click, at or before t. Ends count only when the end is at or before t.

- **Cue** `z = 1` if a wearer row (unflagged) starts in (t − 1 s, t], else 0.
- `c` = 1 if a complete unflagged wearer row **ended** in (t − 2 s, t] (the known post-coda
  shortage, kept as a rival).
- `w` = log(1 + number of unflagged wearer onsets in (t − 60, t − 1]) (wearer activity).
- `o` = log(1 + number of onsets of other-voice rows **of other voices** (not this voice),
  unflagged, in (t − 60, t]) (shared activity).
- `q` = 1 if another voice (not this voice) has an unflagged onset in (t − 1, t]
  (joining any coda, not only the wearer's).

## Model and scores

- Stratified Cox partial likelihood, one stratum per tag, time scale = elapsed time since the
  voice's own last coda end. At each event, the risk set holds the same tag's retained
  intervals with follow-up ≥ e. Each is evaluated at its own absolute time E_j + e. Ties use
  Breslow, with each event its own term. Ridge penalty ½·λ·Σβ², λ = 1, Newton iterations
  to |step| < 1e-10.
- Full model: (z, c, w, o, q). Base model: (c, w, o, q).
- **O** = events with z = 1. **E_own** = Σ over events of the risk-set mean of z
  (expected under equal own-cycle hazard). **E_rot** = mean O over rotations.
- **Rotation null:** 499 rotations, seed 20261221. In each cluster of each tag, all wearer
  rows shift by u = k·L/10⁶ (k uniform in 0..999999, L = cluster length) with wrap-around
  inside the cluster. Intervals, risk sets and other-voice covariates stay as observed.
  z, c and w are recomputed from shifted wearer times. Rotated unknown-end wearer rows
  give onsets only. Blocked spans stay as observed. Draw order: Python
  `random.Random(20261221)`; for each rotation, tags in sorted name order, clusters in start
  order, one `randrange(1000000)` per cluster with L > 0 (clusters with L = 0 draw nothing
  and stay fixed). A shifted row whose start + u ≥ cluster end moves by u − L (all its
  clicks by the same amount). p_upper = (1 + #{β_rot ≥ β}) / (1 + R).
  p_lower is defined the same way with ≤. With R = 0 both p values are unknown.
- **Held-out gain:** leave one date out. Fit full and base on the other dates. Score the
  held-out date's events by their log partial likelihood terms. Gain = mean(full − base)
  in nats per event over all events. Report it per date; dates with ≥ 10 events are scored.
- **Uncertainty:** date jackknife SE of β (leave one date out, refit); HR 95% interval
  exp(β ± 1.96·SE).
- **Dominant date:** the date with most events, removed from training and refitted.

## Verdict (H_join), checked in this order

1. **Evidence gap** if events < 100, O < 30, or O/E_rot ≤ 1 (no excess to explain in this
   unit).
2. **Supported** only if all hold: β_cue > 0; p_upper ≤ 0.05 (requires R > 0); held-out gain
   > 0; gain > 0 on at least half of the scored dates; β_cue > 0 after removing the dominant
   date from training and refitting.
3. **Refuted** if (β_cue ≤ 0 and the jackknife HR upper bound < 1.4) or (β_cue < 0 and
   p_lower ≤ 0.05).
4. Otherwise **inconclusive**.

The 1.4 margin is #104's within-bout ratio. A refutation therefore means the data exclude
an own-cycle-adjusted effect as large as the excess it is meant to explain.

## Self-tests (run before any data)

No look-ahead: an onset after t never enters z, and an end after t never enters c.
Selection path: each exclusion reason, the flagged-row censor at a later start, history
blocking, wearer unknown-end blocks. A planted joining effect gives β > 0. A planted
**reverse** effect (others avoid onsets) gives β < 0 and is never "supported". Zero
rotations leave p unknown and never give "supported". The Newton fit is checked against a
grid optimum.

## Sensitivity (reported, not used for the verdict)

Cue window 0.5 s and 2 s. Without sw061b (removed from training). The own clock taken from
the voice's own last **start**. Event rows that share any click within 1 ms with a wearer
click treated as censored at their start (possible double annotation).

## Limits stated in advance

Other voices are local annotated roles, not identified whales. Their annotation is partial:
a voice's unannotated codas lengthen its apparent own cycle. If annotators marked other
voices more (or less) readily when they overlapped wearer codas, the cue effect would be
biased, and timing cannot separate that. Track assignment can itself create overlap (#129).
A positive result would be consistent with joining in response to an onset. It would not
show that the joiner heard the wearer or why it called. Cases are not animals. The report
gives how many come from the dominant tag.

## Independent check

A separate agent writes `experiments/join_cycle_check.py` from this plan alone, without
reading the scorer. It implements the same model, objective, penalty, covariates, rotation
seed and draw order. Scorer and checker must agree on counts and on β to 1e-6, and on the
verdict.
