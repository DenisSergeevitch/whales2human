# Which training minutes support the side forecast?

27 December 2026 · T-1286 · exploratory audit by @valeriyischenko with OpenAI Codex

[The repaired forecast](clock.md) and this audit share all seven
groups. If discarding any 132 consecutive training windows on the 2005
pair has much the same cost as discarding the flagged stretch, sample
size alone might suffice. Compare all later blocks on exactly the
same test cases. The original, corrected and pilot results, including
eight later deletions, were seen before this plan. No fresh holdout.

## Replay before refitting

Follow [T-1286](plan.md) and its [screen](README.md#views-and-screening).
Fit both directions on S148M 199a/b (18–19 July 2005), 182a/b and
186a/b (1–2 and 5–6 July 2017). Test on S160W 241a/b, 244a/245a,
255b/c and 259a/b (29–30 August, 1–3, 12–13 and 16–17 September
2019). Keep nights, directions and reannotations together. These
are wearer marks. Zero allows ongoing activity. Only 241 has good
evidence of sustained proximity [per T-401](../../theories/failed/norway-pair-separation.md).
No measured arrivals, verified hearing or independent check of attachment.

Use Start_UTC and datetime in integer tenths of a second, no adjustment
to attachment times. The recorded 2005 offset is common to the tags.
Require uninterrupted 60 s grids. Starting with the first left minute,
pair each target k with the nearest right within 30 s, ties earlier.
On each tag take k−6 through k−2 with finite first depths, strokes
(fl_rate or fluken) and marks (nBUZZ > 0 or BUZZ_pres). Require
finite first depth ≥20 m at k−1. Issue at the later history end.
Hide both intervening minutes except their initial depths. Predict a
start on each tag in its next 60 s target. Require all seven minutes in
baseline (Session = Baseline or fitBool_baseline true), both target
marks known. Later exclusions only determine scoring. Baseline can
include time after exposure. Exclude all other tags, including 255d.

Compare original marks, [T-3375](../buzz-key/README.md) chart additions
on 244a and 255b applied globally by one-based table position before
selection, and [T-2964](../buzz-marks/README.md) dive exclusion.
For the latter use original marks and remove from baseline whole
maximal runs where first depth is not below 15 m (include missing)
with ≥5 restored minutes. Preserve unknown marks. Require the original
and repaired target keys to agree and the published unfiltered scores
to match to six decimals. Stop on disagreement.

## One change to training

After building eligible windows, remove both directions if either
tag has UPAS_tsince exactly zero in any of the seven bins. Also check
only the five completed bins, and omit 199 entirely. Compare the
flagged set with [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847)
at identical tag, recorded time and Baseline session. Count unknowns
separately. Check the flagged windows are ranks 1–132 of 419 on 199.
On repaired marks separately delete every consecutive 132-window
block starting at ranks 133 through 288 inclusive. These overlap.
Rank measures eligible windows, not elapsed minutes. Keep all other
eligible windows, even if they share source bins. No test exclusions
based on the flag.

Refit H, C and q from scratch per deletion. Stack both directions
once. Standardize by training population mean and SD (SD < 1e−10
becomes 1). Minimize summed logistic log loss plus 5 times the sum
of squared slopes, free intercept. Newton from zero, maximum step
below 1e−10 within 50 iterations. H uses own boundary depth, one-
and five-step changes, latest and mean strokes, latest two marks
and five-mark sum. C adds the partner's same five movement terms,
sum of the first four marks, penultimate mark, absolute depth gap
and own minus partner boundary seconds. Fit q for the partner's last
mark X using C features. F adds ln(1.5) × (X − q) to C log odds.

For single positives score the correct side using the left minus
right logits. Average negative natural log probability per single
within pair, then equally over four pairs. Positive H−F or C−F
favors F. Split H−F into H−C and C−F, report loss levels, pair wins
and pair omissions. Check whether the flagged deletion lies within
the later range and how often F beats C on ≥3 pairs. The
[original rule](plan.md#what-would-defeat-it) requires mean savings
≥.002 against both, and ≥3 wins against C, among other checks.
Do not promote a sensitivity fit. Shared hunting, time, conditions
and training composition remain confounded. This can identify
dependence on one period, never an effect of sonar or a response.
