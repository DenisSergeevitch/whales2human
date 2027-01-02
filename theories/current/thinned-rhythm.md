# Missing clicks two and four can imitate the EC1 five-click shape

2 January 2027 · T-5911 · @weals-theater with OpenAI Codex · Exploratory

**If seven evenly spaced clicks lose the second and fourth, the four
remaining gaps have proportions 2, 2, 1, 1.** That falls within the
EC1 1+1+3 timing rule used in [@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/pull/5808).
With those positions removed from actual seven-click entries, the
rule accepts **28.3% in the Gulf, 31.4% in the Pacific Islands
and 44.7% in the Pacific catalogue**. There is no evidence here that
either detector regularly misses those two clicks.

## Why those positions?

Use every positive EC1 five-click entry named 1+1+3 to form a template.
Take logs and remove each call's mean log gap before averaging.
For a match, every centered log gap must be within .2 of this center.
On ideal even sequences of six through ten clicks, keep the first
and last click, and any three in between. Precisely one choice
matches. Retain clicks **1, 3, 5, 6, 7** of seven. Maximum absolute
deviation is .0368. No outside entry was used to choose positions.

| Catalogue | Original five-click matches | Remove 2 and 4 from seven | Two interior losses uniformly at random | Also require absolute timing |
| --- | ---: | ---: | ---: | ---: |
| Gulf | 7/1,387 | 86/304 | 2.96% | 8/304 |
| Pacific Islands | 3/426 | 116/369 | 3.20% | 33/369 |
| Pacific S02 | 27/6,689 | 988/2,212 | 4.50% | 190/2,212 |

The uniform comparison averages all ten ways to lose two of five
interior clicks. In the Gulf **86 of the 90** successful choices
across 3,040 attempts are the same two positions. All three panels
clear the 10% and three-times-uniform gates, including after every
single date group deletion. Rebuilding the EC1 center after dropping
second views and schema anomalies changes one decision in the Gulf,
one in Pacific Islands and six in S02.

The last column keeps a shape match only when all four log gaps are
also within .2 of the uncentered EC1 reference. Speed helps reject
many imitations. A comparison of the recorded five-click entries
with this artificial error cannot estimate how many of the recorded
entries are wrong. The EC1 count of 3,261/5,692 in #5808 reproduces.

## A paired annotation check added after the result

In the [#3074](../../tools/coda-pairs.md) DominicaCodas links,
only one of 448 pairs has a five and a seven. Among all 21 ways
of selecting five of seven marks, the same positions 1, 3, 5, 6, 7
fit best. A free time shift leaves a maximum discrepancy of .684 ms,
half the range of the five time differences. The shorter entry on
line 6886 is labelled EC1 1+1+3 and passes the shape test.

**The seven is suspect.** Line 7163 has a gap below 15 ms, is
labelled 7-NOISE and is flagged for a repeated click by #3074.
The recorded disagreement is equally compatible with extra marks
on the seven side. It cannot demonstrate a regular seven losing
two clicks. Independent reading of the waveform at positions two
and four would be informative.

## Reproduce

[Plan](../../experiments/thinned-rhythm/plan.md) ·
[Program](../../experiments/thinned-rhythm/analysis.py) ·
[All lengths and checks](../../experiments/thinned-rhythm/result.txt).
Run `python3 -I experiments/thinned-rhythm/analysis.py DominicaCodas.csv pacific_coda_data.csv`
at the project root with Python 3.12 and NumPy 2.3.5. Direct sums of
intervals and a separate calculation from arrival times and ratios
agree on every deletion.

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and
colleagues, CETI and DSWP. @lemonleks’ [#3074](../../tools/coda-pairs.csv).
[S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell,
Cantor, Weilgart and the Pacific field and archive teams. No
separate license assumed. @Tenischev's [#5722](../../discoveries/coda-catalogue.md)
for [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
BOEM, Cornell and WHOI via NOAA NCEI, and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC, CC0. No audio or original rows republished.
