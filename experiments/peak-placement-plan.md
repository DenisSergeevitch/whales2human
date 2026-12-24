# Does a new feeding buzz bring a stroke peak forward?

2026-12-22 · [T01](../theories/current/dive-intention.md) · owner and PR unassigned

Exploratory follow-up to [#1241](../theories/failed/buzz-pulse.md).
I saw its 37/319 vs 28/319 peaks and losses before planning. Its recent
and older windows can flank the very same mark. Forecast both minutes
at once, without conditioning on whether a peak happens or on A's next
flag. Contrast 01 with 00 to ask whether a fresh start predicts an
earlier peak beyond ordinary swimming cycles. No new outcome scored.
Open PRs #194 and #1248 concern joint movement or relative peak order.

Use the ledger SHA of [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
mtab, all rows of each view below, with #1241's coverage and prior uses.
Rotate whole groups out, fitting on the other three. Both directions,
overnights and any shared views stay together. No reserved dates,
partial dates, other releases or double devices 248/250 (S164F).

| 2019 UTC group | tag and covered dates |
| --- | --- |
| 241 | 241a and b Aug 29–30 |
| 244 | 244a Sep 1–3, 245a Sep 2–3 |
| 255 | 255b Sep 12–13, 255c Sep 12 |
| 259 | 259a Sep 16, 259b Sep 16–17 |

At every B minute boundary t with depth ≥20 m take latest A boundary
u at least 30 and under 90 s earlier. Require five preceding consecutive
baseline minutes each with finite strokes, binary attributed buzz starts
and finite depth through each boundary. Require penultimate A flag zero.
Use study wearer IDs independent of synchrony. Zero means no marked
start. Unknown propagation, attachment and clock errors preclude claims
of hearing. Shared prey or B's ongoing acceleration could explain timing.

Require three subsequent baseline B minutes with finite strokes.
A peak exceeds both neighboring counts by ≥2 strokes. Y = first minute
peak (+1), second peak (−1), neither (0). Predict a higher Y after 01.
H uses B's five counts, flags, depth increments and current depth.
C adds A's analogous inputs except final flag, absolute depth gap and lag.
Ridge regression, training population z scores, free intercept, summed
squared error plus 10 times sum squared slopes. F adds to C's prediction
0.05 × (last A flag minus its C ridge prediction), a five percentage
point contrast in net early peaks. No clipping. Score equal-group MSE.

Require ≥20 per class per group or inconclusive. Retire if F fails to
save ≥0.0005 vs both or fails to beat C in ≥3 groups. For a candidate
also require positive C gains after each group deletion without refit,
among B not already increasing strokes, at ±30 s A clock shifts with
realignment and refits, and above 95% of 999 circular rotations of the
flag within direction and UTC half-hour (fixed fits, seed 241). Otherwise
inconclusive. Check pre-cue peak placement in B minutes −4 and −3
(descriptive, possible overlap at long lags, report separately).
Recount from original rows independently. Run python -I
experiments/peak_placement.py INPUT OUTPUT.csv for counts, losses,
exclusions and all errors. Keep output and source outside the checkout.
