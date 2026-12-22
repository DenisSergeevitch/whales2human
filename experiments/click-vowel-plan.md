# Plan: does another whale's click in the gap change the vowel of the tag wearer's next click?

Frozen before any association between the cue and the outcome was computed. Branch commit 1.
**Exploratory**: the recordings (S19A and S58B, 2014–2016 DSWP tags) have been used in many
earlier tests. Before freezing we looked at three things. We counted how often the cue occurs:
about 1,400 of 5,700 click transitions in S58B-labelled wearer codas have another voice's
click in the preceding gap, before any duplicate or abstention rule. We looked at the
marginal distribution of the automated per-click vowel strings: 1,077 of 1,375 codas have no
mismatched click. We also checked that 1,357 strings match their row's click count. We did
not look at cue against outcome.

## Question and the explanations

Beguš and colleagues ([S2B](../SOURCES.md#s2b-click-spectra),
[S58B](../SOURCES.md#s58b-spectral-labels)) describe two spectral "vowel" categories (*a*,
*i*) in sperm whale coda clicks. Their automated labels change between clicks inside
some codas (diphthong-like patterns). `codasp.csv` stores the automated label of every click
in each tagged-whale (wearer) coda as a string such as `iiaaa`. If a whale adjusts the
spectrum of its clicks to what it hears, an incoming click from another whale during a coda
could be followed by a change of vowel at the wearer's next click. There is a measurement rival
that does not involve any reaction. A click from another whale that lands on top of the
wearer's click can distort that click's measured spectrum and flip its automated label.

- **H_react (reaction):** an annotated other-voice click arriving in the gap before the
  wearer's click k, clear of both wearer clicks, raises the chance that click k's vowel
  differs from click k − 1's. **Prediction:** β_z > 0 (odds ratio above 1).
- **H_contam (measurement):** label changes go with other clicks that *coincide* with the
  wearer's clicks. A click in the gap matters only through its correlation with
  coincidences. **Prediction:** β_z ≈ 0 once coincidence proxies are in the model, and a
  positive coincidence effect in the audit below.
- **H_context:** label changes go with busy, overlapping exchanges in general, whatever their
  timing. This rival is tested by the rotation null and by the future-gap placebo.
- A negative β_z (fewer changes after an incoming click) is **not** support for H_react.

Unit: one click transition (click k − 1 → click k, k ≥ 2) in a wearer coda. The prediction is
made at click k's emission time t_k. The recipient is the tag wearer (`Focal` = 1). The callers
are annotated non-wearer roles on the same tag. The behavior is the wearer's vowel at click k,
and the horizon is one inter-click interval. Cases are transitions, not animals.

## Why this is not a near-variant of our recent runs

Our run auto-20261221-0225 (upstream #445) asked whether an *intervening other coda between
two wearer codas* predicts a switch of the *human coda-level* vowel (`handv`) from one coda to
the next. Switches were rare (6%) and that test cannot separate a reaction from a
measurement artifact. This plan differs in four ways. The outcome is the automated vowel of
**each click** inside a coda, on a time scale of 0.05–0.5 s rather than seconds. The cue is
a single annotated click inside the gap rather than a whole coda. The main rival is spectral
contamination by coinciding clicks, which has a specific timing signature: it acts at the
coinciding click, not after a click in the gap. The question is therefore whether
within-coda vowel changes respond to other whales at all, or whether they are partly an
overlap artifact. That question matters to the published diphthong claims, and the
coda-level test could not answer it. Our click-level timing runs (#451 click avoidance,
#532 entered-coda prolongation, #435 tempo) used click *times* as outcomes, never spectra.

## Prior work checked

- #445 (ours, auto-20261221-0225): coda-level human vowel switch after an intervening coda.
  Inconclusive. The unit and rival differ, as explained above.
- #58 (T-58): spectral category of a wearer coda as a **cue** for the next voice. The vowel
  is not an outcome there.
- #215, #517: spectral change used to identify callers or match clicks across tags. No
  behavior outcome.
- #293: the same coda can carry different spectral labels on two tags (measurement
  conflict). No overlap timing.
- #327: tempo mismatch as a cue for the *next coda's* spectral peak, at coda level.
- #345: S58B coda vowels against depth within `1+1+3` codas. Coda level, depth, no overlap.
- #467, #244, #168: vowel against tilt, and vowel matching between two tagged whales.
- #451, #457, #319: click-level timing in overlaps (avoidance, shared clicks, interior
  coincidences). No spectra.

No PR or local result uses the per-click vowel string (`autovpkcodastr`) as an outcome, or
other-voice click timing as a cue for it.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) `S19A/dswp-2014-2016-retagged-maor-2025.csv`
  (Assayag, Gero, Paradise and Diamant 2026). Columns: `Tag`, `REC`, `Whale`, `TsTo`,
  `nClicks`, `ICI1`–`ICI40`, `Focal`, `codaNUM2018`.
- [S58B](../SOURCES.md#s58b-spectral-labels) `S58B/codasp.csv` (Beguš, Dąbkowski, Sprouse,
  Gruber and Gero 2026): `codanum`, `autovpkcodastr`, `focal`. `codamd.csv` is hashed but
  not used for scoring.
- [S01](../SOURCES.md#s01-dominica-dialogues) `S01/DominicaCodas.csv` (Sharma et al. 2024):
  only `Date` (day/month/year), joined on `codaNUM2018`. A tag's date is the most common S01
  date among its rows. The script asserts that sw115b, sw133b and sw134a fall in 2016.
- Hashes are checked against `experiments/click-vowel.sha256` before reading.

## Rows and click times

- Times are exact rationals (Python `Fraction`) from the stored decimal strings. Click
  times are `TsTo` plus cumulative ICIs. Accumulation stops at the first missing or
  non-positive ICI. A row is **complete** if `nClicks` ≤ 40 and all `nClicks − 1` gaps are
  present and positive. Otherwise it has an **unknown end**, and only its stored clicks are
  known. Missing ICIs are never filled with 0.
- Wearer rows: `Focal` = 1.0. Other-voice rows: `Focal` = 0.0. Blank `Focal` (sw133b): no
  cases. Those rows are used only for cross-view flags.
- W = 20 ms (exact 1/50 s).

## Flags (row properties, applied before any selection)

1. **Cross-view duplicate:** a wearer row and a row of any role on **another tag of the same
   date** are **both** flagged when they have equal `nClicks` and every stored gap (up to
   40) differs by at most 2 ms (exact).
2. **Same-tag shared clicks:** an other-voice row with at least 2 clicks within 1 ms
   (exact, inclusive) of clicks of wearer rows on the same tag is flagged as a possible
   double annotation.

Flagged rows never contribute cue or covariate clicks. A **flagged target** (the wearer coda
itself flagged) excludes all its transitions. A transition is **history-blocked** if any
flagged row on the same tag has a click in (t_k − 60 s, t_k], or if the previous coda used
for `own` (below) is flagged. Flags are judged on whole rows, as duplicate rules allow, but a
transition is only blocked by clicks at or before t_k. The script reports how many codas
and transitions each flag rule removes.

## Candidate codas and transitions; exclusion accounting

Candidate codas: every row of `codasp.csv`. Each is counted once, under the first reason that
applies:

1. `no S19A match`: no S19A row, or more than one S19A row, with `codaNUM2018` = `codanum`;
2. `not wearer`: the S19A row is not `Focal` = 1.0;
3. `unknown end`: the row is not complete;
4. `string length`: the length of `autovpkcodastr` ≠ `nClicks`, or a character outside
   {a, i};
5. `flagged target`;
6. otherwise the coda supplies `nClicks − 1` candidate transitions.

Each candidate transition is counted once, under the first reason that applies:

1. `history blocked` (above);
2. `unknown other clicks`: the observed z is 0 and an unflagged other-voice row with unknown
   end has a stored click at or before t_k − W and a last stored click at or after
   t_{k−1} + W − 3 s (its unstored clicks could fall in the cue window);
3. otherwise `retained`.

The script prints a reconciled total for codas and for transitions.

## Features at t_k (only marks at or before the stated cutoffs)

Other-voice clicks are the clicks of unflagged other-voice rows on the same tag.

- **Cue** z = 1 if an other-voice click lies in (t_{k−1} + W, t_k − W], else 0. It is 0 when
  the gap is at most 2W.
- Base (wearer's own history and the shared situation):
  1. `k2` = 1 if k = 2;
  2. `logk` = ln k;
  3. `lgap` = ln(t_k − t_{k−1}) in seconds;
  4. `prev_i` = 1 if click k − 1 is *i*;
  5. `sw` = ln(1 + number of label changes at transitions before k in this coda);
  6. `own` = fraction of label changes in the wearer's previous S58B-valid coda (passing
     reasons 1–4) on the same tag that ended at or before t_1 and at or after t_1 − 60 s,
     else 0; `own_na` = 1 if there is no such coda;
  7. `cprev` = 1 if an other-voice click lies in [t_{k−1} − W, min(t_{k−1} + W, t_k − W)]
     (a coincidence at the previous click);
  8. `proj` = 1 if, for some other-voice row, the clicks at or before t_k − W include at
     least two, and the last such click plus the last such gap falls in [t_k − W, t_k + W]
     (a projected coincidence at click k from past clicks);
  9. `act` = ln(1 + number of distinct other-voice rows with a click in (t_k − 10 s,
     t_k − W]).
- Edges are compared exactly.

No feature uses the coda's click count, type or end. Those are not known at click k.

## Model and scores

- Penalized logistic regression. Features are standardized with training-set means and SDs
  (population SD; a zero-SD feature is set to 0). The intercept is not penalized. The
  objective is Σ log-loss + ½·λ·Σβ² over standardized coefficients, λ = 1. Newton
  iterations run until max |step| < 1e-10. β_z is reported on the raw scale
  (β_std / SD_z), with OR = exp(β_z).
- Full model: base + z. Base model: base only.
- **Held-out gain:** leave one date out. Fit full and base on the other dates, then score the
  held-out date's transitions. Gain = mean(ll_full − ll_base) in nats per transition over all
  transitions. It is also reported per date. A date is scored if it has ≥ 10 label changes.
- **Rotation null:** R = 199 rotations, seed 20261221. Clusters per tag: sort all rows (any
  role) by (start, file line). A row joins the current cluster if its start is at most 30 s
  after the cluster's latest reach (last known click). L = cluster end − cluster start. In
  each cluster, all wearer rows shift by u = j·L/10⁶ (j uniform in 0..999999). A row whose
  start + u ≥ cluster end shifts by u − L instead, and all its clicks move by the same
  amount. Draw order: Python `random.Random(20261221)`. For each rotation, tags go in sorted
  name order, clusters in start order, one `randrange(1000000)` per cluster with L > 0.
  Other-voice clicks stay fixed. z, `cprev`, `proj` and `act` are recomputed from the
  shifted wearer click times. Wearer-only features, labels and the retained set stay as
  observed. p_upper = (1 + #{β_rot ≥ β_z}) / (1 + R), and p_lower is the same with ≤. With
  R = 0 both p values are unknown.
- **Uncertainty:** date jackknife SE of β_z (leave one date out, refit on all remaining
  transitions). The OR 95% interval is exp(β_z ± 1.96·SE). Approximate power at OR 1.5 is
  Φ(ln 1.5 / SE − 1.96).
- **Dominant date:** the date with the most cue transitions (z = 1). It is removed from the
  data and the full model refitted. The report gives its share of cue transitions and its
  tag.
- **Contamination guard:** refit the full model on retained transitions with no other-voice
  click in [t_k − W, t_k + W] (no actual coincidence at click k). This guard uses marks up
  to t_k + W. It is a measurement screen, not a forecast feature.

## Verdict (H_react), checked in this order

1. **Evidence gap** if retained transitions < 500, cue transitions < 100, or label changes
   among cue transitions < 20.
2. **Supported** only if all hold: β_z > 0; p_upper ≤ 0.05 (requires R > 0); held-out gain
   > 0; gain > 0 on at least half of the scored dates; β_z > 0 after the dominant date is
   removed and the model refitted; β_z > 0 in the contamination-guard refit.
3. **Refuted** if (β_z ≤ 0 and the jackknife OR upper bound < 1.5) or (β_z < 0 and
   p_lower ≤ 0.05).
4. Otherwise **inconclusive**.

## Audit and diagnostics (reported, not used for the verdict)

- **Contamination audit (H_contam):** a = 1 if an other-voice click lies in [t_k − W,
  t_k + W]. Report change rates by (z, a) and by date. Fit base + z + a on all retained
  transitions and give OR_a with p_upper from the same rotations (a is recomputed from the
  shifted wearer clicks). A positive, significant OR_a is *consistent with* contamination,
  not proof of it.
- **Future-gap placebo:** on transitions with k < nClicks, z_next = 1 if an other-voice
  click lies in (t_k + W, t_{k+1} − W]. Fit base + z + z_next and report OR for z_next.
  This uses a later gap on purpose. If it matches the cue's OR, the association is
  consistent with general overlap context rather than a reaction to the earlier click.
- **Sensitivity:** cue window ending 100 ms before t_k, (t_{k−1} + W, t_k − 0.1 s]; W = 10 ms
  throughout; per-tag change rates.

## Self-tests (run before any data)

- No look-ahead: a click at t_k − W + ε never enters z, and no click after t_k − W enters
  z, `cprev`, `proj` or `act`.
- Selection path: each coda and transition exclusion reason, including a flagged target, a
  flagged row in the 60 s history, a flagged previous coda, unknown other clicks, and a
  string-length mismatch.
- Cross-view flags mark both sides.
- A planted reaction gives β_z > 0. A planted **reverse** effect gives β_z < 0 and is never
  "supported".
- Zero rotations leave p unknown and never give "supported".
- The Newton fit matches a coarse grid optimum.

## Limits stated in advance

Other voices are local annotated roles, not identified whales. Their annotation is partial,
so an unannotated click in the gap is coded z = 0. That dilutes but does not reverse a
reaction effect, unless annotators marked other clicks preferentially near label changes.
The automated vowel labels are a model of the spectrum, not a vocal gesture, and the recorder
is on the wearer, so the wearer's clicks are heard through the tag. A tag recording a click
does not show that the wearer attended to it. A positive result would be consistent with
spectral adjustment after an incoming click. It would not identify the mechanism (for
example, a change of the wearer's posture or orientation). Transitions are not animals, and
the report gives the dominant tag's share.

## Independent check

A separate agent writes `experiments/click_vowel_check.py` from this plan alone, without
reading the scorer. It implements the same model, objective, penalty, standardization,
features, rotation seed and draw order through a separate code path. Scorer and checker must
agree on every count, on the verdict, and on β_z and the gain to 1e-6. Any remaining
difference must be explained.
