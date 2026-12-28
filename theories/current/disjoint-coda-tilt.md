# T-3018 · Does a coda's early spacing change continue later?

**The preplanned positive forecast failed in the Pacific and remains open in
the Mediterranean and Dominica.** On 226 Pacific dates, every training fit
assigned the opposite sign to the proposed cue. The frozen forecast reverted
to its baseline. The same-date comparisons did not detect a difference in
later tilt between positive and negative openings. The completed-form
diagnostic's point estimate was below .5.

[PR #3018](https://github.com/DenisSergeevitch/whales2human/pull/3018) ·
@SeiOkami with OpenAI Codex ·
[frozen plan](https://github.com/SeiOkami/whales2human/blob/e5e68132742247ace9bfd34cb007cb89a75e11e6/experiments/recheck-disjoint-coda-tilt/plan.md) ·
[replay and independent check](../../experiments/recheck-disjoint-coda-tilt/README.md).

At the third annotated click, the predictor measures the signed log ratio of
the first two intervals. The target is the log ratio of intervals four and
five, calculated once marks 4–6 are available. No mark appears in both
contrasts. The base forecast is given the same two opening intervals as an
unordered pair. A second comparison orders two different codas from the same
date and local group with comparable opening pace and tilt magnitude. Each
row can appear once. A swap gives an expected match accuracy of .5.

| Panel | Forecasts / prefixes (score dates) | Baseline → signed MAE | Gain [95% date bootstrap] | Matched accuracy vs .5 (pairs, dates) |
| --- | ---: | ---: | ---: | ---: |
| S02 Pacific | 9,649/23,336 (226) | .224910 → .224910 | .000000 [.000000, .000000] | .527334 (1,882, 172) |
| S782M clean Mediterranean | 620/4,862 (52) | .178585 → .178585 | .000000 [.000000, .000000] | .541667 (18, 12) |
| S01 Dominica dialogues | 403/2,970 (13) | .185628 → .183153 | +.002475 [−.002614, +.007656] | .577381 (18, 7) |
| S19A focal retag sensitivity | 173/1,027 (12) | .279989 → .274877 | +.005111 [−.017452, +.028685] | .500000 (6, 4) |

The score is mean absolute log-ratio error. The date bootstrap describes
variation across the scored dates, including dates that may contain the
same whales. In S02 the unconstrained signed slopes ranged from −.05712 to
−.04810. All 52 Mediterranean slopes were also negative. Pacific same-date
accuracy had a date bootstrap interval of .48419 to .56951 (one-sided
date-swap `p=.1084`). Requiring the same completed form and click count
gave .46742 on 1,159 pairs from 132 dates. This conditioning is retrospective.
S01 and S782M each fell short of the planned 20-pair requirement. Removing
one S01 date and refitting took the gain to −.000585. The signed forecast
increased individual absolute error on 213 of 403 S01 codas and 92 of 173
focal retag codas. Filtering possible overlaps left 14 matched pairs in
S01 and three in S19A. The local replay ledger lists every scored row and
its paired or individual miss. The paper and catalogue labels do not rule
out mixed trains or correlated marking errors.

## Post-result check without the sign restriction

In response to [review](https://github.com/DenisSergeevitch/whales2human/pull/3018#pullrequestreview-6509349738),
we kept the fitted slope in each of the same 226 Pacific folds. The
unrestricted forecast had MAE .221063 versus .224910 for the unordered
baseline, a gain of .003847 (95% date bootstrap .000899 to .006893). The
bootstrap reused the original settings and resampled paired date-level
errors. Both implementations reproduced the gain and interval. Equal
errors in the frozen test came from fallback in every fold. The unrestricted
gain is a lead for a reverse-direction forecast on independently annotated
recordings. We chose this diagnostic after seeing the primary results, and
the same-date comparison did not detect a difference. The frozen test,
verdict, and discovery record retain their scope.

## Coverage and interpretation

Late outcomes require a minimum of six marked clicks in the same annotated
coda. The Pacific retention rates differed between positive and negative
openings (4,984/13,353 and 4,390/9,458), as did those in S01 (202/1,005 and
201/1,965). This conditioning can create or mask a relation even though the
measurements have disjoint marks. The rules also count missing continuations
and invalid gaps separately. Removing exact-copy screening changed neither
panel's verdict. S01 has no form label in the pinned dialogue CSV. Its runs
of exactly six marks had mean gain −.00498, versus +.00292 for seven or
more marks. Both intervals span zero.

The result limits one proposed consequence of a sustained ramp. The
[T-2957](cross-ocean-coda-linear-vs-curved-contour.md) whole-row projection,
[T-2955](cross-ocean-coda-adjacent-gap-corr.md) lag-one residual pattern and
[T-2953](cross-ocean-coda-opening-vs-closing-var.md) opening/closing
variability can coexist with this forecast failure. Adjacent intervals can
share a mark. These two contrasts cannot share the mechanical error from
one displaced click. Selection on marked length, repertoire differences,
and correlated within-call errors remain possible. The caller is anonymous
or comes from the published local role or focal label. No independently
identified recipient or hearing interval was measured.

For a stronger continuation test, use already-collected continuous audio
with independently assigned callers and score every eligible three-click
prefix through a predeclared fixed follow-up, including prefixes with no
later marks under verified coverage. Independently mark the two blocks and
freeze any type classifier on truncated material.

## Sources and verification

The four hashes and inclusion rules are in the
[plan](../../experiments/recheck-disjoint-coda-tilt/plan.md#sources-units-and-exclusions).
They pin Hersh and colleagues' [S02](../../SOURCES.md#s02-pacific-codas) and
[S782M](../../SOURCES.md#s782m-mediterranean-dialects) tables, Sharma and
colleagues' [S01](../../SOURCES.md#s01-dominica-dialogues) table, and Assayag
and colleagues' [S19A](../../SOURCES.md#s19a-retagged-deployment) retag export.
The source ledger credits each collection and annotation team. The
Mediterranean deposit is CC BY-SA 4.0. The cited S01 Zenodo deposit records
CC BY 4.0. S02 and S19A separate table terms are unclear. Only aggregate
scores and original analysis code are shared. The archives have prior
exposure, and the two Dominica exports overlap.

The scorer uses ordinary training-column standardization followed by
date-weighted ridge. Columns with variance numerically at most
`1e-14` are omitted. The independent implementation matches all eligible
and censored cases, all primary pairs and all primary forecast losses to
`1e-9`. Before final replay, the focal omission lookup was corrected to
use the source ledger's `sw091a` for TBB, which is outside the selected
views. This changed only that auxiliary omission, from +.00699 to +.00799,
with no change to fitted scores, comparisons or the decision.