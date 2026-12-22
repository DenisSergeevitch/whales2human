# Other-role pause as a cue for a role change (pre-score plan)

**Owner:** @i-nlald-dev (local author `i-nlald-dev <i-nlald-dev@users.noreply.github.com>`)
**Date:** 22 December 2026
**Status:** pre-score; no outcomes examined when this was written
**Parent:** role-clocks line; reusable recordings from S19A
**Type:** exploratory, reanalysis of reused recordings — **not** an independent replication

## Question

At the marked onset **X** of a new coda by focal role **C**, does the
*other* local role's most recent pause (the silence between its last two
completed codas) improve the forecast of whether **X** changes C's local
role relative to the previous coda, **beyond** C's own prior pause, C's own
last-ICI, C's own count, and the two roles' shared rhythm?

This is a **listener** question: can one whale's click timing predict what
another whale does next, beyond the listener's own earlier behavior and the
shared situation.

## Rival explanation (must be beaten, or the claim fails)

Role changes are driven by each animal's **own** repetition schedule and the
**shared** activity state. A cue that merely re-encodes the other role's
recent pause, the current shared silence, or the focal's own history should
add nothing once the model knows the focal's own prior pause, the focal's
own last-ICI, the focal's own count, and the shared rhythm terms. A genuine
listener cue requires the **other** role's internal pause to carry
information about the other's next start that is not already in those
quantities.

The baseline **B** therefore includes the focal's own prior pause, the
focal's own last-ICI, the focal's own count, and the shared rhythm
(repeat indicator + a within-pair phase term). The test cue **O** is the
other role's most recent pause. We compare **B** vs **B+O**.

## Data and version

- S19A: Assayag, Gero, Paradise & Diamant (2026),
  `dswp-2014-2016-retagged-maor-2025.csv`, pinned SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Verified against the pinned value before scoring.
- Fields used: `Tag`, `Date`, `TsTo`, `nClicks`, `ICI1..ICI40`, `Focal`,
  `Whale`. `Focal` and `Whale` agree on all 3933 rows (checked), so the
  local role label is unambiguous.
- No derived `retag_context.csv` / `deployments.csv` are required; the test
  is self-contained on the raw file so it reproduces anywhere the raw file
  is.

## Cohort

Group by `(Tag, REC)`. Within each group, sort codas by `TsTo`. A mark is
**clean** if:

- `TsTo` is unique within its `(Tag, REC)` group (no ties),
- `Focal` is exactly `0.0` or `1.0`,
- `2 <= nClicks <= 41` and all stored `ICI1..ICI(nClicks)` are > 0,
- the sum of those ICIs equals `Duration` to 1e-3 s (annotation
  consistency),
- the gap from the previous clean mark in the same group is <= 10 s
  (segment continuity; a larger gap closes the segment).

This is a deliberately simple, fully reproducible screen. Rows failing a
condition are counted, not silently dropped.

A **start X** qualifies if it is the 4th-or-later clean mark in its segment
(so there are at least three prior completed codas A, B, C), and the two
local roles are both present in the prior history (so "the other role" is
defined). All views of one `Date` stay in one split fold.

Dates with a `???` day are kept but counted separately; the primary result
is reported on fully-dated dates and the `???` dates are reported as a
sensitivity check.

## Features

For each qualifying start X (focal role C = the role of mark i-1, prior to X):

- `u` = X.start - C.end  (focal's current pause, available at X)
- `v` = C.start - B.end  (focal's own prior pause, if B is C's role)
- `last_ic` = log(C.last_ICI)
- `count` = C.count
- `repeat` = 1 if the two prior roles are the same, else 0
- `phase` = within-pair alternating indicator (1 if the pattern A,B alternated)

**Cue O** (the other role's most recent pause): if the other role's last
completed coda before X is O_coda and the one before that is O_prev, then
`O = O_coda.start - O_prev.end`. If the other role has fewer than two
completed prior codas, O is undefined and the row is excluded from the
primary sample (counted).

All continuous features are standardised on the training fold only.

## Models

- **B** (baseline): `u, v, last_ic, count, repeat, phase` (focal's own
  history + shared rhythm). Ridge .05, leave-one-date-out Brier, averaged
  by test date. Fit on training dates only.
- **B+O**: B plus the other-role's most recent pause `O`.

## Baseline fairness

B is the strongest reasonable "no-communication" explanation: it uses the
focal's own repetition schedule (its own prior pause, its own last-ICI, its
own count) and the shared rhythm (repeat, phase). It does **not** use the
other role's internal timing. B+O adds exactly one other-role quantity.

## Control (breaks the link, preserves rhythm)

A **permuted** version of B+O where `O` is replaced by the other role's
pause from a *different* random start within the same date and same focal
role count stratum. This preserves the marginal distribution of O and the
focal's own history but breaks the specific pairing. If B+O(permuted)
matches or beats B+O(actual), the pairing is not doing the work.

## Consistency rule (what would make the claim hold)

The cue **O** is accepted only if, **all** of the following hold on the
primary (fully-dated) sample:

1. mean Brier gain (B - B+O) is positive,
2. the gain is positive on a **strict majority** of test dates,
3. the gain stays positive after deleting each single test date in turn,
4. the permuted control does **not** match or beat the actual gain,
5. at least **6** test dates and **30** starts qualify, and both outcome
   classes (switch / no-switch) are present in the scored subset.

If any guard fires, the test **abstains** and the result is reported as
inconclusive / a coverage failure, with the denominator.

## What would disprove the claim

- B+O does not beat B under the consistency rule (cue adds nothing beyond
  the focal's own schedule and shared rhythm).
- The permuted control matches or beats the actual gain (timing
  structure, not the specific other-role value, drives it).
- The gain is carried by fewer than 3 dates.
- The other-role control is unavailable on most starts (coverage failure).

## What this does and does not say

- A positive result would be **exploratory**: reanalysis of reused
  recordings, not an independent replication, and local role labels only.
- It would **not** establish causation, identity, or that the other whale
  *heard* the cue.
- A negative result is a legitimate finding: the other role's pause, as
  measured here, does not add beyond the focal's own schedule and shared
  rhythm on these recordings.

## Reproduction

```sh
python3 -I experiments/other_pause.py <retagged.csv>
python3 -I experiments/other_pause_check.py <retagged.csv>
```

Both must reproduce the same cohort counts, per-date table and verdict.
The `_check` script is a separate implementation for an independent
count of the decisive rows.


## Correction after review (2026-12-22, [#1625](https://github.com/DenisSergeevitch/whales2human/pull/1625), review 6466494687)

The pre-score text above is preserved as written. After review, two
reading errors were corrected in the scorers, definitions made explicit,
and the result re-run. The verdict is unchanged.

- **Role:** from `Whale` only — `Whale == 1` is the tag wearer (role 1);
  every `Whale >= 2` is merged into the other role (role 0). `Focal` is
  required only as a screen (it is blank on all 157 sw133b rows, which are
  excluded, leaving 3,762 rows on 22 tags); where present `Focal == 1.0`
  exactly when `Whale == 1`. The earlier claim that `Focal` and `Whale`
  agree on all rows was wrong. Excluding sw133b changes no qualifying
  start, so the corrected cohort and scores are unchanged from the
  previous correction.
- **Sensitivity:** `--sensitivity` reruns the test with distinct Whale
  ids (change of Whale; pauses from the two most recent codas of the
  same Whale). Gain **-0.000023**, 7/14 dates positive, delete-one minimum
  -0.000112 — FAIL as well.
- **Dates:** the month may be a Hebrew name, מרץ = 03 and מאי = 05.
  Those dates are known; the earlier run treated them as open and dropped
  26-03-2015. All 14 dates are now in the primary result.
- **Cohort:** series are split when a start is more than 10 s after the
  previous mark's *start* (start-to-start, within one `(Tag, REC)`
  group); duplicate starts keep the first row in file order. A start
  qualifies with at least three prior marks in the series (`i >= 3`),
  both roles present before it, the focal role with at least two prior
  codas and the other role with at least two prior codas.
- **Features:** `v` is the pause between the two most recent codas of the
  focal role (C and the previous coda of the same role), regardless of
  B's role; `count` is the click count of C. Ridge standardisation uses
  training means and population SDs (scale 1.0 if SD < 1e-10), response
  centred, penalty 0.05, predictions clipped to [0, 1].
- **Permuted control:** seed `20261222`, stratum `(date, count)`.

Corrected result: 2,092 parent starts, 1,912 primary starts, 1,198 switches
over 14 dates; date-mean Brier gain **-0.000381**, 7/14 dates positive,
delete-one minimum -0.000444, FAIL; permuted control beats the actual
pairing in both implementations.
