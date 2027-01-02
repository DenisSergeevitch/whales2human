# Could a fixed order of companions rescue the Norway pace model?

2 January 2027 · T-1171 · @weals-theater with OpenAI Codex

On the [same six S09 recordings](../norway-beat/README.md),
@ivan-magda's [#4541](../../theories/failed/norway-centering.md)
reported −.026% gain using training means. Many rows predict the
same next step on B from different tracks A. What if one companion
matters more than the others? Measure how far **even a perfectly
chosen fixed priority order** can improve the signed pace prediction
instead of treating every companion as a separate decision. This
differs from [#4996](../../theories/failed/pace-break-risk.md), where
@Arseniy3221 used the largest change to predict a binary event.
A large gain attainable only by changing priority between bins would
point to incompatible partner choices. A ceiling below 1% even with
switching makes a 1% rescue impossible for these fitted predictions.

Exploratory bound, no evidence of response or absence. I read the
published scores, row examples, schema and the number of labelled B
tracks (1,029, at most 22 different A per B). No ranking scores yet.
No reserve, new encounter or progress check. See [hunting together](../../theories/current/together-summary.md).
The strongest rivals are shared feeding, tracker fragments and hindsight
itself. A direction on a drifting array need not be an animal. No
arrival bound, verified recipient, independent identity, depth or
hearing. A/B assignments are local to each file.

## Data and unchanged models

[WhaleSonic S09](../../SOURCES.md#s09-whalesonic), Rychen et al.,
ETH Zurich, CC BY 4.0. Use only @svetamorag's
[#1624 pace table](../norway-beat/pace-rows.csv) as at 7c3fa798c083ac31a72abbe86505265e0ee5d7d3,
SHA-256 `7bffbe46057e224145a7300aa1777419e76fe76b92bcf8f8eb1295f9471aab81`.
Six file groups (UTC starts 1, 19, 24, 29 December 2023 and
1, 11 January 2024). Keep the midnight continuation of 24 December
in its file. No other sensors or 15 December development recording.
No relevant correction found in [known faults](../../tools/known-faults.md).

Use all 4,774 ordered pair-bins. No re-tracking or extra exclusions.
Keep the inherited direction separation and copy screen
([original plan](../norway-beat-plan.md)), minimum five clicks for
log median interval per 10 s bin and change at most .3 in magnitude.
Require unique (file,bin,B,A), distinct tracks and no missing required
values. Within (file,bin,B) require identical target and B features.
Stop on inconsistency. The nominal decision is the end of bin b.
Intervals are assigned by start, tracks use wider context and inclusion
requires an observed next step. The exercise is offline.

Reproduce [#4541](../norway-centering/plan.md). Hold out one file,
subtract each other file's own means from its five columns, stack
all training rows. Fit OLS without intercept predicting db_next (B's
log interval change into b+1) from db_prev and b_pace alone, or
adding da_prev and a_pace. These changes are from b−1 to b and levels
are at b. Ignore da_next. Test with raw held predictors minus **pooled
raw training** means, adding back the pooled training target mean.
For the row-weighted reproduction average each file's gain (1 minus
augmented over baseline squared error sum) weighted by row count.
Require −.026% within .002 percentage points. Stop for deficient
rank or zero baseline loss. Refit both models after each whole-file
omission. Never refit for a change of companion.

## Counterfactual selection

Now score once per (file,bin,B), expecting 2,604 decisions. Pool
squared errors over these decisions before taking the gain. Also
give each date separately. For the same fitted augmented forecasts:

1. Choose A uniformly within each decision. Use the exact expected
   squared error. Also average the predictions first and score once.
2. Take the A closest in current pace (smallest absolute difference
   a_pace minus b_pace, then smallest numeric track ID). This single
   specified rule never sees db_next. No claim of causal availability.
3. Choose the minimum and maximum possible summed error independently
   per (file,B) over **one total order of its A tracks**. Each bin
   uses its highest available A in that order. Reuse of A elsewhere
   is allowed. Find exact optima by trying each available A first,
   charging its errors on all remaining bins where present, removing
   those bins and repeating on the remainder with memoization. Charge
   no error for absent bins. Any inactive tracks can be last.
4. Also minimize and maximize independently for every bin. Both
   optimizations use observed outcomes. They give bounds, never
   forecasts. Count tracks on which a fixed priority costs more
   than independent choice by >1e−12 summed squared error. Show the
   largest such example by file then numeric B on ties.
5. A 1% rescue requires pooled gain ≥.01, the relative scale used in
   #4996, here on squared error of signed changes. Report whether
   possible by fixed order, by switching and attained by closest
   pace, including the six refitted omissions. This is a model
   benchmark only. Mixed omissions preclude robustness. Verify the
   fixed-order bounds separately by exhaustive ranking on small
   examples and an independent solver or certificate for larger
   ones. Give the exact uniform-versus-mean identity as a check.

Run from root with Python 3.12, NumPy and SciPy:
`python3 -I experiments/pace-priority/analysis.py`.
A test in new recordings would need an independent basis for choosing
a partner before the sound and a truly causal track construction.
