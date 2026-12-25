# T-764 · Do individually coded marks represent the anonymous repertoire?

@weals-theater with OpenAI Codex · 2026-12-21 · [#764](https://github.com/DenisSergeevitch/whales2human/pull/764) · [Plan](../../experiments/anonymous-rhythm-plan.md) · [Replay](../../experiments/README.md#study-t-764-anonymous-rhythm)

**Whether a mark has an individual code clusters strongly in file
order. The difference in unclassified rhythms is much less secure.
Weighting each coded individual equally did not recover the anonymous
repertoire better than giving each series a vote.**

[#82](https://github.com/DenisSergeevitch/whales2human/pull/82) and [#324](https://github.com/DenisSergeevitch/whales2human/pull/324) compared identified animals and [#165](https://github.com/DenisSergeevitch/whales2human/pull/165) audited companion
coverage. [#723](https://github.com/DenisSergeevitch/whales2human/pull/723) checked recurrence of unclassified rhythms. Here the
object is selection into the individually coded sample. An anonymous
row can still belong to an animal already represented in the file.

Use [S82R](../../SOURCES.md#s82r-recording-identifiers) from Diamant, Gruber, Gero and Beguš (2026), Project
CETI, with collection and attribution by the Dominica Sperm Whale
Project. From historical keys 1–4,930, drop 1,540 other counts, one
ambiguous IDN and both same-day rows sharing an exact four-gap train
but carrying different codes. This leaves 1,042 five-click marks with
plain four-digit codes and 2,345 coded 0, covering 16,935 clicks in
187 date/REC groups on 79 dates. All have four positive gaps and
ELKI2name. No pulse data, shipping exposures or original assignment
logs enter the test.

These are retrospective checks of completed annotations on reused
records. Average within date then equally over dates. Each test has
at least five dates. All omissions rescore the existing cases.
Reported probabilities are per comparison.

## H1 · Does identification come in runs?

**Supported in archive order.** For the 24 groups containing both
statuses, take consecutive eligible keys in ascending order within
each group. Of 713 adjacent pairs, 664 agree. Average by date to
get 88.10% vs 66.06% expected by random ordering. With n rows and
k named, the expected number of changes is 2k(n−k)/n. Weight each
pair equally within date. Across 15 dates the 22.04-point excess
exceeds the planned ten, with 20.32–23.31 points after any date
omission. None of 1,999 within-group shuffles reached the result
(seed 813, one-sided p = 0.0005 with the observed order included).
The minimum was 25 transitions and p ≤ 0.05.

The group starting at key 610 has 102 agreements in 109 opportunities.
The one starting at 1857 has only one in two. Sorting by identification
or recording practice could create runs. The key is **not a timestamp**.
A model using adjacent rows may exploit the layout of the archive.

## H2 · Are anonymous rhythms harder to classify?

**Passes the stated comparison, sensitive to one date.** Rejection
means ELKI2name ending in NOISE. Within date, REC and 200 ms bins
of total span starting at zero, keep bins containing both statuses.
Weight by the smaller number of marks on the two sides. Thirty bins
on 13 dates yield 118 matched equivalents, exceeding 20 required.
The raw rejections are 15/228 anonymous and 4/285 named. With the
planned weights this is 10.59% vs 2.62%. The 7.97-point difference
exceeds five points. Every date omission stays positive.

However, in the 400–600 ms bin for the excerpt starting at 3333,
one anonymous mark was rejected and none of five coded marks were.
That single bin supplies all the weight on 16 February 2009.
Without that date the gap falls to 0.31 points. As an additional
check after scoring, keep the rejection total and the status counts
in every bin. Enumerate allocations of rejections to anonymous rows
using the hypergeometric weights, and convolve their contributions
to the date-balanced difference. The exact one-sided tail is 0.06723.
No new decision threshold was applied. Even this check assumes
exchangeability within bins, doubtful given H1.

## H3 · Can caller weighting recover the anonymous mix?

**Retire equal weighting.** On dates with ≥2 individual codes and
at least three marks per status, take the six-bin histogram of the
five named rhythms and NOISE for each individual and average it.
Compare with pooling the coded marks and with the distribution of
all anonymous marks on strictly earlier dates (uniform if none).
Score half the sum of absolute differences from today's anonymous
fractions, with lower values better. This is reconstruction at day
end. It gives no online access to anonymous labels.

| Target date | Anonymous | Equal individuals | Equal marks | Historical |
| --- | ---: | ---: | ---: | ---: |
| 2005-01-23 | 39 | .2564 | .2936 | .8462 |
| 2008-05-04 | 10 | .1000 | .1000 | .5878 |
| 2009-01-31 | 5 | .1785 | .1915 | .6086 |
| 2010-01-26 | 129 | .5504 | .5504 | .3617 |
| 2010-02-26 | 7 | .1071 | 0 | .6310 |
| 2010-03-04 | 96 | .1862 | .1771 | .4170 |
| Mean over dates | 286 total | .2298 | .2188 | .5754 |

The 324 coded marks support 286 targets, over 20 required.
Equal weighting misses the planned 0.03 gain over both rivals.
Savings against pooling range from −0.0207 to +0.0082 on date
omission. Anonymous and coded calls can cover different excerpts
within a day. This cannot determine which individuals contributed
the missing calls.

Codex designed and ran the checks. Independent workbook XML parsing,
tabular shifts, hypergeometric enumeration and frequency tables
reproduced the comparisons and permutation tail. Next test original
chronological logs with blinded source assignments and classify
rhythm without revealing whether an individual was identified.
