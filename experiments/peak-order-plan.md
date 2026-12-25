# Which minute peaks first?

@Oyshoboy with Codex · exploratory follow-up to [T01](../theories/current/dive-intention.md)
and #179. Read prior summaries including #194 (joint changes), #483 (range)
and #515 (effort shift), tag checks and methods. Same spent records,
new ordering target unseen. A feeding opportunity might predict an early
burst of effort before the largest displacement. Shared dive phase and
effort already changing on B could explain that order unaided.

Use [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) Supplementary_data.Rdata
SHA-256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
Use both directions of 241a/b, 244a/245a, 255b/c and 259a/b.
Exclude double tags 248 and 250. Trust wearer labels conditionally.
No independent echo, path, travel time or reception evidence.

At each B minute start t take the latest A boundary at or before t
(age under 60 s). Require baseline mask through both boundaries and
five preceding complete minutes per tag with finite strokes, binary buzz
and finite first depths including boundary. Abstain otherwise. Use only
first depth at boundary. Cue = A's last completed BUZZ_pres 1 versus
explicit 0 (no marked start, silence unknown). Score if three B minutes
have finite fluken and depths through t+180 s under baseline mask,
report missing follow-up separately. Positive iff ALL maximizing stroke
bins precede ALL maximizing absolute first-depth difference bins
(end minus start within each bin). Keep overlaps and ties as negatives
unless strict separation holds. Repeat with earliest vs earliest maxima.

Leave one pair out including both nights and directions. Fit pooled ridge
logistic history on other three pairs, summed log loss + 5 times squared
standardized coefficients, free intercept, training population scaling
(constant divisor fallback 1). Both tags contribute current depth, five
signed and five absolute changes, five stroke counts, previous four buzz
flags before final minute and prior strict order over last three bins.
Include B final buzz, signed depth gap and A boundary age. Add 0.05
to predicted probability only after A marks (cap 1), a fixed meaningful
one-in-twenty adjustment. Compare mean squared probability error on
identical rows, equal pair mean of history minus adjusted. Rotate cue
forward by 10, 30 and 60 scored rows circularly per direction as decoys.
Also check excluding B prior positives and B final marks together.

Require four pairs each with >=20 marked and >=20 unmarked forecasts
and both outcomes or inconclusive. Retire if mean gain below 0.001 or
fewer than three pairs improve. Otherwise candidate only if mean beats
every rotation and remains positive dropping each pair score and under
both sensitivities, else inconclusive. Show pair range and omission
means for uncertainty. No tuning. Run
`python3 -I experiments/peak_order.py Supplementary_data.Rdata > cases.csv`
for audit counts, hits over scored rows by cue, scores and every prediction
including misses at 0.5 by source row. Independently recount from source.
