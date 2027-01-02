# Can one fixed pattern of missing clicks imitate the EC1 five-click shape?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory error test

[@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/pull/5808)
reports the shape of the Dominica EC1 1+1+3 in 3,261/5,692
five-click EC1 calls and 10/1,813 clear Gulf and Pacific Islands
calls. A lost interior click merges two intervals. Could the same
fixed set of lost positions turn many longer calls into matches?
This is a specificity check on a timing rule, with no assumption
that a detector makes these errors. The old counts, length rosters,
other timing studies and pace splits on named EC1 callers are known.
No test of caller, listener, behavior, meaning or progress.

## Choose once from an ideal train

Use the full EC1 template in [known.py](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/experiments/patterns-again/known.py).
Include every five-click Clan=EC1 row with positive used gaps in
DominicaCodas.csv and build the center from rows labelled CodaType
1+1+3. Log each of four gaps, subtract their row mean then average
the resulting vectors. A match has maximum absolute difference from
that center **strictly below .2**. Reproduce the original totals,
including all views as in the parent. No assumption of independent
EC1 calls. A second template drops duplicate later views using
[#3074](../../tools/coda-pairs.csv) click_twice or larger line and
omits schema anomalies codaNUM2018 5734, 6574 and 6754.

Start from ideal equal gaps at lengths six through ten. Keep first
and last clicks and choose three distinct interior positions in
order. Select the single length and five positions with minimum
maximum absolute centered log difference from the main template.
Resolve ties by shortest length then lexicographically first indices.
No outside rows used to choose. Apply these positions to each outside
row at the chosen length, without adjusting to its shape. Compare
against exact uniform selection among every such interior triple
on the same calls. Also give uniform rates and rates under the
best fitting **ideal** mask at each length. Count rows where *any*
interior triple could meet the rule.

## Outside rows

Use [#5722](../coda-catalogue/README.md) clear rows of the Gulf and
Pacific Islands, positive used ICI fields and 5–10 clicks. Omit any
dep04_s9 from 20200402 on. Group by UTC start date, linking date
and first eight recording digits transitively across qualifying
rows within sea. Also test the Pacific catalogue S02, 5–10 clicks,
complete ISO date agreeing with year, all used gaps ≥15 ms, no
[coarse records](../pacific-steps/coarse.py) from June 1992 to
April 1993 with all used gaps strictly within .051 ms of multiples
of 5 ms. No use of type, clan, coordinates or row order. Ignore
padding, coda_number and duration. Group by date. All three tables
are spent. No pooling of the two Pacific archives.

In each panel require ≥100 calls with the selected length and ≥5
date groups. Require the fixed positions to produce matches in at
least 10% of calls and at least three times as often as uniform
loss overall and after every single group omission. All three
supported panels must pass. A miss with support defeats the claim,
otherwise absent support leaves it open. Describe the minimum number
of lost clicks that makes the ideal equal-gap train a match, if any.
Report how many matches also satisfy maximum uncentered log difference
below .2 relative to the corresponding uncentered EC1 log mean.
Check the second center on the original positions. For each panel
verify matches by direct sums of gaps and a ratio calculation from
cumulative times. Include a constructed example. No new data.

[S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv
SHA-256 53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45
from Sharma, Gero and colleagues, CETI and DSWP.
[S02](../../SOURCES.md#s02-pacific-codas) Hersh, Gero, Rendell, Cantor,
Weilgart and Pacific field and archive teams,
[OSF v2](https://osf.io/download/9hwmj/?version=2) SHA-256
96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf.
Separate data terms unclear. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
BOEM, Cornell and WHOI via NOAA NCEI. [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
NOAA PIFSC, CC0. No rows redistributed. Run
`python3 -I experiments/thinned-rhythm/analysis.py DominicaCodas.csv pacific_coda_data.csv`.
