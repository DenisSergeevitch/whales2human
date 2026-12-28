# T02 · Does an extra marked turn bring back the earlier rhythm?

At the fifth marked click of role 2 (A), forecast the first four gaps of the
next marked role-1 opening (B). After an ongoing alternation gets an extra
A (`B A B A A`), predict a shift toward the older of A's last two openings,
which occupied the regular slot. The rival is B's own persistence, shared
activity, and an influence of A's old and new openings that does not
preferentially retain the earlier one after the extra A.

[#1240](https://github.com/DenisSergeevitch/whales2human/pull/1240) uses
fixed older and newer template weights and reports 615 broader returns on
these dates. [#1354](https://github.com/DenisSergeevitch/whales2human/pull/1354)
predicts unsigned B change from A's gap reordering and reports 56 scored
turns. [#1224](https://github.com/DenisSergeevitch/whales2human/pull/1224)
tests uptake of the new A across three returns. The signed prediction here
uses the earlier A at the first B return and is conditional on the extra
turn. [#3216](https://github.com/DenisSergeevitch/whales2human/pull/3216)
uses a third role and predicts start order. The published results are
known. The new scores have not been computed.

## Input and opportunity

Verify the pinned [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue
CSV, revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
The article and matching Zenodo release 10.5281/zenodo.10817697 list
CC BY 4.0. Keep the CSV external. Use one view per reused #1240 date:
2014-04-16 sw106a, 2014-04-24 sw114b, 2014-04-29 sw119b, 2015-03-02 sw061b,
2015-03-19 sw078a, 2015-03-26 sw085a and 2015-03-31 sw090a. March 19 and 26
share a wearer. Keep all views of a date together. April 1 potentially
overlaps March 31 and is excluded together with the rest of F04. No S19A
rows or reserved groups.

Use exact REC and order by finite `TsTo` then CSV row (header row 1).
Any nonfinite onset excludes that REC. Preserve short and invalid calls
as starts. For each row build marks by accumulating consecutive finite
positive ICI fields from onset up to the declared list limit, stopping
at the first unusable gap. The declared count bounds reconstruction.
It is not a feature or a completed-length filter. Use only the first
five observed marks for each measured rhythm.

At each A start identify its immediately preceding A and the two most
recent B starts. All three start in the prior 30 s inclusive and each's
fifth click is more than 2 ms before current A onset. The history window
begins at the earliest of those starts. Through current A, allow only
local roles 1 and 2 and require adjacent onsets to differ by more than
2 ms. No skipped starts in the role strings. The strict panel accepts
exactly `B A B A A` or ordinary `B A B A` in that window. The wider panel
accepts final suffix `B A A` or `A B A` in the same window, keeping both
prior B openings and the previous A. The wider panel includes the strict
one and has a separately calibrated contrast.

Issue at the fifth mark of current A, D. Any other start simultaneous
with current A or after it through D disqualifies the issue. For each
of the four used prefixes, reject any click within 2 ms inclusive of
a different row's click. At issue consider only marks at or before D.
A prefix's fifth mark must precede any #1354 release flag minus 30 s:
sw061b 26830, sw078a 35600, sw085a 34260, sw106a 30655, sw114b 23390 and
sw119b 31620 (seconds). An omitted flag supplies no boundary estimate.
Log every issued opportunity without deduplication by future target.
Clipping after D must preserve the issue and features. Adding a new
start at D must invalidate the issue. Changing later A marks while
preserving its visible prefix must leave the forecast unchanged.

Only the first marked start after D is a candidate outcome. Score B
starting 0.25–8 s after D inclusive, more than 2 ms from any other start,
with five usable marks satisfying the release and conflict rules through
its fifth click. Record absent, outside horizon, early, other-role, tied,
short and competing targets separately. Do not replace censored cases
with later starts. No marked target does not establish silence. The
shared recorder clock gives no calibrated clock or travel-time bounds
at B. Direct paths, echoes, named callers, independent source validation,
prior movement, continuous observation and receipt remain unresolved.

## Fixed forecasts and decisions

Each shape is the vector of four natural-log gaps minus their mean. That
mean supplies the tempo. The common model is multioutput ridge minimizing
mean squared error over cases summed across coordinates plus 0.2 times
the squared standardized coefficients, with unpenalized intercept.
Fit independently for each panel on the other dates, weighting dates
equally and then rows equally. Use weighted training means and population
standard deviations for features, with constant features set to zero.

Common inputs are the four shapes and tempos, current A onset minus each
history onset, D minus last B onset, last minus penultimate B onset,
(D minus last B onset) divided by that period, within-role A and B RMS
shape changes, counts of all, A and B starts in `[A onset−30 s,A onset)`,
and the extra-turn indicator. Include the indicator times each B shape
and the mean of both A shapes. Both models know order, the shapes and
elapsed times. The common model allows effects of A's older and newer
shapes, B's persistence, history and a change in shared activity.

The restoration forecast adds `0.25*(older A − newer A)` to that
same vector prediction after an extra A; the mirror subtracts it.
The score is squared per-coordinate prediction error averaged over
coordinates, then cases within date, then dates. The main contrast is on
scored extra turns with A-to-A RMS at least 0.02 (roughly a two-percent
RMS log-ratio change). All usable outcomes train the common forecast,
and the all-case loss table includes ordinary turns and both near-identical
and differing templates. Apply both signed updates as an ordinary-turn
specificity check on the ordinary targets with the same 0.02 separation.
For movable extra-turn issues above 0.02, rotate the signed update one
issue each way within the same REC in onset order, including censored
issues. Score real and shifted updates on the same movable targets,
keeping their baseline predictions fixed. These are local diagnostics.

Require at least 20 distinguishing scored extra turns on four dates and
at least 10 movable scored targets on three dates per panel. To count
as a candidate, the signed update must lower equal-date loss by 2% or
more versus both the common forecast and mirror, beat both shifts,
and keep the common-model gain positive on each date deletion and on
joint removal of March 19 and 26, refitting in each case. Report 95%
descriptive percentile intervals for mean paired date differences by
resampling fixed held-date differences 10,000 times (seed 44). Shared
training and repeat wearers limit these intervals. If adequately supported
but equal to or worse than the common forecast, retire the fixed update
in the tested panel. Insufficient support, smaller gains or instability
are inconclusive. The wider comparison does not replace an infeasible
strict test. Published counts do not establish extra-turn support.

Repeat the contrast with a 0.5 s minimum lead and with a 4 ms separation,
each separately. As a retrospective source sensitivity exclude if a
used prefix has all four gaps within 2 ms of a prefix in a different tag's
view that date. For that screen the alternatives to sw106a, sw114b,
sw119b, sw078a and sw090a are respectively sw106b, sw114a, sw119a,
sw078b/sw078c and sw090b. The cross-view screen does not decide issuance.
Report issue and score coverage by panel, exposure and date, and report
direction before and after omitting the largest scored extra-turn date.

## Replay

Run from a regular checkout with Python 3.11+, NumPy and the CSV outside
the tree. Write exclusions, decisions, target and history pointers,
predictions and individual losses to a private case file. Independently
reconstruct decisive row selections and losses.

```sh
python -I -X utf8 experiments/recheck-double-turn-rhythm/score.py PATH_TO_S01 --cases PATH_TO_PRIVATE_CASES
python -I -X utf8 experiments/recheck-double-turn-rhythm/check.py PATH_TO_S01
```
