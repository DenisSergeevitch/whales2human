# Can five earlier dates beat the constant and the second gap?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory timing forecast

[@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/theories/current/patterns-again.md)
reports 56 vs 74 ms in Dominica EC1 for constant vs second gap, but
38 vs 27 and 49 vs 35 in the Gulf and Pacific Islands. On the same
recording families a single rule using actual opening pairs from
earlier dates, beating both in all three panels, would separate a cue
usable across repertoires from a local advantage of those two baselines.
This follows [@ilyakaznacheev’s #44](../../discoveries/watkins-pace.md)
and [#4834](../watkins-past-year-median/README.md). Published summaries,
table structure, examples and other studies of these gaps are known.
No reserved data, biological replication or progress claim.

## Slices fixed before scoring

Use [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv
at 7228c8eed2cc27ddd23b74c51aeccec9d762389e by Sharma, Gero and
colleagues, Project CETI and DSWP. Use EC1 only. Remove the second
views in [@lemonleks’s #3074 list](../../tools/coda-pairs.csv)
(DominicaCodas table, click_twice if given else higher line, even if
the other view later fails). Normalize both date separators day first.
Exclude codaNUM2018 5734, 6574 and 6754. No name, role, attachment or
row-order inference. Retain only the 5–10 click range of this capped
table. Later calls overlap S19A. Train on 2005–2012 and test 2014–2016.

Separately take the clear rows of codas-gulf and codas-pacific in
[#5722](../coda-catalogue/) at 7c3fa798c083ac31a72abbe86505265e0ee5d7d3.
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI, and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC via NOAA NCEI. Exclude Gulf dep04_s9 files from 20200402 on.
Group each sea transitively by UTC day and first eight recording digits
for each retained row. Missing UTC uses that file date. Sort blocks by
first date. Train on first floor(half) of the blocks, test the rest.

Check hashes. In every panel require nClicks 5–10 and all n−1 gaps at
least 15 ms, ignore padding and total duration. Thus the forecast at
click three is **conditional** on later eligibility, never a prediction
of reaching five. Training calls must also qualify. No fitting on test
blocks, no cross-sea pooling, no chronology within dates.

## Prediction, controls and decision

From the two elapsed gaps forecast the mean of the next two, in ms.
For each training date block find the row minimizing the largest of
the two corresponding gap ratios, taking larger over smaller at each
position. Choose five closest blocks, ties by earlier first date then
earlier CSV line. Take the median of the five chosen outcomes. Five
permits two unusual donors without using a majority from one block.
Repeat using only the ratio of first-two-gap sums to check the value
of opening shape. Baselines are the unweighted median training outcome,
the current second gap, and #44's max(0, twice the second minus first).
As a diagnostic compare intact forecasts with their expected error under
uniform reassignment inside each test block and click count (including
self). This keeps retrospective length mix. Do not use this assignment
at prediction time.

Average absolute errors within test block then blocks equally. Require
at least five training and five test blocks per panel. The common rule
must beat **each** of the constant and second gap by at least 5% (as in
#44), overall and under every single test-block omission. Otherwise
retire that common gain. Report 95% percentile intervals from 5,000
uniform test-block resamples with replacement (NumPy PCG64, seed 44
reset per panel, linear endpoints) for relative gains, largest-block
omission by calls, chronological rosters and individual misses.
They condition on training. Repeat callers and related dates may narrow
the intervals. Check ties and a synthetic disagreement, and independently
recount donor choices and errors. Report outright lack of support.

Use Python 3.12 with NumPy and run
`python3 -I experiments/opening-donors/analysis.py DominicaCodas.csv`.
No source rows redistributed. This is an analysis of annotated timing
without speaker, listener, response or absence claims.
