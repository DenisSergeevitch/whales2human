# Do the Gulf dawn dips line up on the same mornings?

2027-01-02 · @ComradeLV with OpenAI Codex · exploratory reuse

Closest is [#2802](../../discoveries/before-sunrise.md). On its same
SRHGOM deployment 2 mornings at S3 and S9, would matching each
recorder to the other on the correct date beat swapping adjacent dates?
Separate average dips could persist without this local agreement.
Expect the correct pairing to win. A short-lived shared change in
detectability could produce the same result as common whale activity.

I know the published site and crowd results. I inspected the schema,
slot labels and date ranges before committing this plan. No new audio,
identity, range, recipient, clock fit or behavioral forecast. This is
a comparison of recorded peaks around each site's own sunrise.

## Input and eligibility

Only [S3](../twilight/pieces/dep02_s3.csv) and
[S9](../twilight/pieces/dep02_s9_2.csv) from #2802. Git blobs
83ffd5e7d92008293ad18a3fe368a0affbc44480 and
9fc6acf20189d05eb1e535e2ccf73e97da53f517 with CRLF.
Use Nov 6 2018 through May 6 2019 inclusive, the common printed
span. All dates already used. No S9 spring 2020 duplicates (#2700),
no other depth or deployment. Keep a calendar date together. Days at
different stations are paired observations, never independent samples.

Follow [plan 3](../twilight/plan-3.md) and
[plan 7](../twilight/plan-7.md). Require exactly one positive-duration
snippet per offset at each site. Before offsets are −2.1 and −1.5 h,
middle −.60, −.45, −.30, −.15, after +.75 and +1.35. Reject a whole
date on any missing or duplicated slot. Do not shift offsets or assume
silence. Positive means sperm >=3. Dip D = total positives before
and after minus total in the middle, divided by four. A positive D
means fewer detections around dawn than on the two sides together.

## Decision and uncertainty

Anchor consecutive four-calendar-day blocks on Nov 6. Compare days
1 vs 2 and 3 vs 4 separately. Skip a pair unless both dates qualify.
Retain valid pairs in a partial block. For each pair (a,b), score
(D3a−D3b)(D9a−D9b). Sum within block. This is the matched sum of
products minus the sum with S9 dates exchanged. Report matched and
swapped products per date. Positive block = win, negative = loss,
zero = tie. Use one vote per non-tied block. Print all block counts,
example wins and reversals. No weighting by number of clicks.

Pass only if the upper binomial tail under fair independent signs
is <=.05 and wins exceed losses after deleting any one block.
Report 95% Wilson interval on non-tied votes. Flipping both pair
orders at S9 together within a block preserves ties, marginal rates
and the two-day pairing. This assumes exchangeability under that
flip and independent blocks. Calendar trends or persistent noise
can break it. Repeat at anchor shifts +1,+2,+3 days, retaining dates
in the partial first block, and with eight-day blocks at shift zero.
Treat these as sensitivity checks, never substitute them for primary.

## What could the comparison detect?

Condition on the realized number of non-tied blocks. Enumerate binomial
probabilities for the whole decision under fair signs and a 75% win
chance (three wins per loss, a strong shared pattern). If recovery
is below 80%, treat a miss as inconclusive even for that alternative.
This is sign sensitivity only. No absence claim about animals.

## Challenges

At the original anchor repeat using (i) before mean minus middle,
(ii) after mean minus middle, (iii) the mean of all eight binary
values, (iv) the same dip formula on the printed noise dB column
and (v) the crowded rule of #2802, sperm >4 times sec. Require no
new thresholds. These are diagnostics, not extra votes. Check the
primary using a separate implementation of the crossed products,
calendar grouping and tail. Stop after the frozen comparisons.
