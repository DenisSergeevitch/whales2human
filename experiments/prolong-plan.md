# Plan: does the tag wearer prolong a coda that another whale starts calling into?

Frozen before any click-count outcome for this question was computed. Branch commit 1.
**Exploratory.** The recordings (S19A, 2014–2016 DSWP tags) have been used by many earlier
tests, including our own on overlap timing. Our earlier run on this file (open as #435)
reported that 220 of 253 wearer codas that *started* into another voice's clicks also had
other-voice clicks inside them. Our runs open as #457 and the join-cycle result showed that
other voices often start inside wearer codas, mostly near the onset. Nobody has looked at
how many clicks the **entered** coda goes on to have. Before freezing this plan we counted
nothing for this design, not even how common the cue is.

## Question and the two explanations

Many animals that signal in noise lengthen or repeat a signal when another signal overlaps
it. In sperm whales the coda type largely fixes the click count, but some types vary in
length, and W04 shows that the length of a coda is partly predictable from its own opening.

- **H_prolong (response to being overlapped):** once another whale has started a coda
  during the wearer's running coda, the wearer is **less likely to stop** at each further
  click than it would be with the same opening, the same click index and the same recent
  own coda length. **Prediction:** the cue coefficient on the stop hazard is negative
  (β_z < 0), i.e. the coda gets longer.
- **H_own (no response):** the wearer's coda length is set by its own type, its own recent
  lengths and its own opening. Once these are matched, another whale's entry adds nothing.
  **Prediction:** β_z ≈ 0.
- A positive β_z (the wearer stops **earlier** when entered, a yield) is **not** support for
  H_prolong. It is reported as a reverse-direction result.

Acoustic distinction: the first click of another voice's coda arriving at the wearer's tag
after the wearer's coda has begun, against no such click. Prediction time: each wearer
click k of the running coda (time t_k). Caller: any annotated non-wearer voice on the same
tag. Recipient: the tag wearer. Behavior: whether click k + 1 follows (continue) or click k
was the last (stop). Horizon: the next click of the same annotated coda. Unit of comparison:
the step (coda × click index), with codas, tags and dates reported, and dates as the
grouping unit for every split and uncertainty measure.

## Why this is not a near-variant of earlier work

- Our #435 (overlap-tempo, refuted): cue = the wearer **starting** into clicks; outcome =
  tempo. Here the cue arrives **after** the wearer's onset, and the outcome is click count
  (when to stop), not tempo.
- Our #451 (click avoidance): outcome = placement of the next click in time, given that it
  occurs. Here the outcome is whether it occurs.
- Our #457 / join-cycle: the recipient was the *other* voice (does it start into a wearer
  coda). Here the recipient is the wearer and the outcome is the entered coda's length.
- Our own-cycle shortage (#465): wearer's next coda start after another's end. Different
  moment and outcome.
- No mirror, re-threshold or same-cue/same-outcome variant of our recent results.

## Prior work checked

- **#225, #97, #247** (count repetition after overlap): outcome is the **next** coda of the
  same role, not the entered coda. #225's effect disappeared without one date.
- **#42** (closest; another local role entering an ongoing coda did not predict an early
  annotated ending, on S01, S05 and S04). This plan is an **independent check of #42 with a
  different method on largely the same recordings**: S19A re-annotates the S01 dialogue
  tags (all 21 dialogue tags are in S19A; only sw103a is new), so it is not new data.
  Differences: (1) the recipient is the identified tag wearer (`Focal`), not a local role;
  (2) the model is a click-by-click stop hazard with a time-varying cue that switches on at
  the entry click, so codas entered late are not compared with codas entered early;
  (3) the baseline holds the wearer's own last coda length and the gaps completed so far;
  (4) the predicted direction is **prolongation** (#42 predicted early ending), and an
  early stop is reported as the reverse direction; (5) cross-tag duplicates are blocked
  on both sides. If #42's conclusion is right, this test returns β_z ≈ 0.
- **W04 / #494** (fourth-click acceleration predicts length; overlap-aware boundary audit):
  own cue, own outcome. #494 shows that overlap exclusions matter for coda-length claims.
  Here overlap is the cue, and the annotation-absorption rival is handled below.
- **#392** (extra clicks → other whale's next call), **#115/#125/#134** (ornaments): the
  extra click is the cue, not the outcome.
- **#337**, **#319**, **#328**: fourth-click speed-up and movement; interior click
  coincidences; adding 5 ms at an overlap. None model the stop decision.
- **#357**: shorter replies and restatement. Next coda, not the entered one.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment)
  `S19A/dswp-2014-2016-retagged-maor-2025.csv` (Assayag, Gero, Paradise and Diamant 2026).
  Columns used: `Tag`, `REC`, `Whale`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`,
  `codaNUM2018`.
- [S01](../SOURCES.md#s01-dominica-dialogues) `S01/DominicaCodas.csv` (Sharma et al. 2024),
  only `Date`, joined on `codaNUM2018`. A tag's date is the most common S01 date among its
  codas. No date comes from memory or from S19A's `Date` column. The script asserts that
  sw115b, sw133b and sw134a come out in 2016.
- Hashes checked against `experiments/prolong.sha256` before reading.

## Rows and click times

- Times are exact integers (units of 1e-22 s) from the stored decimal strings. Click times
  are `TsTo` plus cumulative ICIs; accumulation stops at the first non-positive ICI. A row
  with `nClicks` = n ≤ 40 is **complete** if all n − 1 gaps are present. A row with n > 40
  stores only 40 ICIs (41 clicks); its end is unknown. Missing ICIs are never filled with 0.
- Wearer row: `Focal` = 1.0. Other-voice row: `Focal` = 0.0. Tag sw133b has blank `Focal`;
  it supplies no cases and its rows count only for duplicate flags.
- **Voice** = (Tag, REC, Whale). Times are compared only within one tag (one tag clock).

## Duplicate flags (applied before any selection)

A wearer row and a row on **another tag of the same date** are **both** flagged when they
have equal click count and every one of the n − 1 gaps is within 2 ms (exact comparison).
Flagged rows never enter a case as target, history or cue. The script reports how many
codas and steps the rule removes.

## Cases, steps and exclusions

Candidate unit: every wearer row (`Focal` = 1) on a tag with wearer labels. Each candidate
is counted once under the first reason that applies:

1. `duplicate flag (target)`: the row is flagged.
2. `missing gaps`: n ≤ 40 but fewer than n − 1 positive gaps.
3. `wearer self-overlap`: the previous wearer row on the tag (by start, then line) has a
   known end after this row's start, or an unknown end with its last known click after this
   row's start.
4. `duplicate flag (history)`: a flagged row on the tag starts at or before this row's start
   and its last known click is at or after start − 60 s.
5. `ambiguous at onset`: an other-voice row has a click within 1 ms of this row's first
   click (possible double annotation of the onset).
6. otherwise `retained`.

Steps of a retained coda W with clicks c_1 < c_2 < …: for k = 2, …, K, where K = n for a
complete row and K = 40 for a row with n > 40. At step k, t_k = c_k and the outcome is
**stop** y_k = 1 if k = n, else 0 (so a row with n > 40 only contributes y = 0 steps up to
k = 40, and never an end). Each step is retained or abstains, checked in this order, and an
abstention at step k also covers all later steps of that coda (counted per step):

- `flag after onset`: a flagged row on the tag starts in (c_1, t_k].
- `ambiguous overlap`: an unflagged other-voice row X with first click in (c_1, t_k]
  either (i) has any click at or before t_k within 1 ms of any click of W at or before
  t_k, or (ii) has at least 2 clicks at or before t_k and each of its gaps up to t_k is
  within 2 ms of W's gap at the same position (echo-like copy).
- otherwise `retained step`.

Only marks at or before t_k enter these checks, except the duplicate flag itself, which is
a property of the whole row and rejects that row regardless of window (maintainer rule).
The script prints a reconciled total: candidates = Σ reasons; steps = retained + Σ
abstentions.

## Features at step k (only clicks at or before t_k; only rows that started before c_1 for own history)

- **Cue** `z` = 1 if an unflagged other-voice row has its first click in (c_1, t_k].
- Click index: indicator per k = 2, …, 8, an indicator for k ≥ 9, and `kl` = max(0, k − 9).
- `lg` = ln(ICI_{k−1} in seconds), the gap just completed (c_k − c_{k−1}).
- `lr` = ln(ICI_{k−1} / ICI_1) (slowdown since the first gap; 0 at k = 2).
- Own recent length m = n of the most recent earlier wearer row on the tag (start before
  c_1, not flagged by rule 4 above) if its start is within 120 s before c_1; otherwise m is
  missing. `eq` = 1 if k = m; `gt` = 1 if k > m; `mm` = 1 if m is missing (eq = gt = 0 then).
- Shared situation, fixed per coda: `a` = 1 if any unflagged other-voice click lies in
  (c_1 − 2 s, c_1] (the wearer started into others' calling); `act` = ln(1 + number of
  unflagged other-voice onsets in (c_1 − 60 s, c_1]).

Base model: (k indicators, kl, lg, lr, eq, gt, mm, a, act). Full model: base + z.

## Model and scores

- Logistic regression of y on the features (no separate intercept; the k indicators carry
  it). Objective: Σ log-loss + ½·λ·Σβ² over **all** coefficients, λ = 1, features
  unstandardized. Newton iterations until max |step| < 1e-10.
- **Held-out gain:** leave one date out; fit base and full on the other dates; score the
  held-out date's steps. Gain = mean over all held-out steps of (base log-loss − full
  log-loss), nats per step. Positive = the cue helps. Reported per date; dates with ≥ 20
  cue steps (z = 1) are "scored dates".
- **β_z** from the full fit on all retained steps; OR = exp(β_z) on the stop odds.
- **Rotation null:** R = 199 rotations, seed 20261221. Per tag, clusters are formed from all
  rows sorted by (start, line); a row joins the current cluster if its start is at most
  30 s after the largest last-known-click so far. In each cluster with length L > 0, every
  other-voice row (`Focal` = 0) is shifted by u = j·L/10⁶ (j = `randrange(1000000)`) with
  wrap-around: a row whose shifted start ≥ cluster end moves by u − L instead (all its
  clicks by the same amount). Wearer rows, flags, retained steps and abstentions stay as
  observed. z, a and act are recomputed from the shifted other-voice rows; flagged rows stay
  excluded from them. Draw order: Python `random.Random(20261221)`; for each rotation, tags
  in sorted name order, clusters in start order, one draw per cluster with L > 0. For each
  rotation refit base and full on all steps and record β_z.
  p_pred = (1 + #{β_rot ≤ β_z}) / (1 + R) (predicted direction, prolongation);
  p_rev = (1 + #{β_rot ≥ β_z}) / (1 + R). With R = 0 both are unknown.
- **Uncertainty:** date jackknife (leave one date out, refit full) SE of β_z; OR 95%
  interval exp(β_z ± 1.96·SE).
- **Dominant date:** the date with the most cue steps. Remove it from **training** and refit;
  report β_z, and the gain on the remaining dates by leave-one-date-out among them.
- **Descriptives:** per date and per tag: retained codas, steps, cue steps, codas with any
  cue step, raw stop rate at cue and non-cue steps. Cases are not animals; the report says
  how many cue steps come from the dominant tag (expected sw061b).

## Verdict (H_prolong), checked in this order

1. **Evidence gap** if cue steps < 100 or retained codas with at least one cue step < 50.
2. **Supported** only if all hold: β_z < 0; p_pred ≤ 0.05 (requires R > 0); held-out gain
   > 0; gain > 0 on at least half of the scored dates; β_z < 0 after removing the dominant
   date from training and refitting.
3. **Refuted** if (β_z ≥ 0 and the jackknife OR lower bound > 0.75) or (β_z > 0 and
   p_rev ≤ 0.05; reported as "reverse direction: earlier stop").
4. Otherwise **inconclusive**.

The 0.75 bound means a refutation excludes a 25% drop in the per-click stop odds.

## Self-tests (run before any data)

No look-ahead: an other-voice click after t_k never enters z or the ambiguity screen at
step k, and a wearer row starting after c_1 never enters m. Selection path: each exclusion
reason and each step abstention, including a flagged row that starts after onset and a
flagged row in history. A planted prolongation (stop odds × 0.5 after entry) gives β_z < 0;
a planted **reverse** effect (stop odds × 2) gives β_z > 0 and never "supported". Zero
rotations leave p unknown and never give "supported". Rows with n > 40 never yield a stop.
The Newton fit is checked against a direct coordinate search of the same objective.

## Sensitivity (reported, not used for the verdict)

- Without sw061b (removed from training and test).
- Cue requiring at least 2 clicks of the entering row at or before t_k.
- Cue limited to entries within the last 1 s: first click in (max(c_1, t_k − 1 s), t_k].
- Annotation absorption check (uses later marks, so diagnostic only): drop codas where any
  click of an entering row (full row) lies within 5 ms of any click of W.

## Strongest rival and limits stated in advance

The strongest rival is **annotation**: when two click trains overlap, an annotator may
assign some of the other whale's clicks to the wearer's coda (making it look longer) or
split a long wearer coda when the other voice enters (making it look shorter). Timing alone
cannot separate this from behavior; the absorption diagnostic only bounds the first case.
Other voices are local annotated roles, not identified whales; a tag recording a click does
not prove the wearer attended to it. A negative β_z would be consistent with prolongation
in response to being overlapped; it would not show why the wearer continued. Cases are not
animals.

## Independent check

A separate agent writes `experiments/prolong_check.py` from this plan alone, without
reading the scorer. It implements the same features, exclusions, model, objective, penalty,
rotation seed and draw order. Scorer and checker must agree on every count and on β_z and
the gain to 1e-6, and on the verdict.
