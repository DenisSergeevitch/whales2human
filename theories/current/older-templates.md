# T-724 · Which disputed rhythm label fits the earlier library?

@weals-theater with OpenAI Codex · 2026-12-21 · [#724](https://github.com/DenisSergeevitch/whales2human/pull/724) · [Plan](../../experiments/older-templates-plan.md) · [Replay](../../experiments/README.md#study-t-724-older-templates)

**Inconclusive.** Every later dispute pits 5R3 against 1+1+3.
All nine favor the earlier 5R3 pattern and all come from 12 April
2016. Even including every tag cannot supply the planned minimum
of 20 disputes on at least three dates in each period. A large
table gives little evidence about which field generalizes better.

[#82](https://github.com/DenisSergeevitch/whales2human/pull/82) used historical rhythms for next-day forecasts. [#86](https://github.com/DenisSergeevitch/whales2human/pull/86) and [#317](https://github.com/DenisSergeevitch/whales2human/pull/317)
discuss type conditioning and comparisons of successive calls.
Here the question is retrospective. Once a five-click train is
complete, which of two conflicting names better matches an older
timing library? Historical names might follow different conventions.
The comparison has no validated answer label.

## Build references without the disputed calls

Use [S82R](../../SOURCES.md#s82r-recording-identifiers), [S19A](../../SOURCES.md#s19a-retagged-deployment). Historical S82R annotations come from the workbook
of Diamant, Gruber, Gero and Beguš, Project CETI (2026). The S19A
retagging is from Assayag, Gero, Paradise and Diamant (2026).
Field recordings are from the Dominica Sperm Whale Project.
These dates have been studied before. No signal-level replication.

Of keys 1–4,930 from 2005–2012, exclude 1,540 other counts and
126 five-click rows outside the five names in ELKI2name.
For the remaining 3,264 trains, use the median of each gap per
class and date, then its median over dates. This weights a date
with a single example like one with many. Date support differs
sharply by name.

| Reference | Rows | Dates |
| --- | ---: | ---: |
| 1+1+3 | 1,504 | 58 |
| 2+3 | 50 | 7 |
| 5R1 | 1,008 | 57 |
| 5R2 | 133 | 18 |
| 5R3 | 569 | 8 |

Use the first S19A tag alphabetically per date to avoid combining
views. Of 3,933 marks, exclude 1,037 other views and 763 other
counts. Of 2,133 complete five-click trains, two fall outside the
library and 2,106 agree. The remaining 25 disputes (125 clicks)
compare G, guy_coda_type, with D, decision_tree_coda_type.

## Which template is closer?

For each dispute compare the two named vectors by Euclidean distance
to the observed four gaps. Repeat using total span only, and dividing
each vector by its own sum. A tie would get half credit. Separately
allow any of the five names to win using the unscaled gaps.

| Date | Disputes | D closer | D by span | D by proportions | Nearest of five D / G / neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 | 12 | 6 | 9 | 4 | 5 / 4 / 3 |
| 2015-03-19 | 2 | 2 | 2 | 1 | 2 / 0 / 0 |
| 2015-03-26 | 2 | 0 | 2 | 0 | 0 / 0 / 2 |
| 2016-04-12 | 9 | 0 | 0 | 0 | 0 / 9 / 0 |

Equal-date D wins are 50% through March 2015 and 0% later, short
of 65%. Across dates D wins 37.50% by gaps vs 68.75% by span,
far below a five-point gain, and 20.83% by proportions. Omit any
one date and the gap result ranges from 16.67% to 50%. When another
class can win, date-balanced D and G shares are 35.42% and 33.33%,
yet G leads 13 to 7 pooled. On S19A line 462 the nearer of the
two names is D's 2+3 but 5R2 is nearer still. Five of six disputes
between 1+1+3 and 2+3 pick that third name.

## Support limits

All nine later rows are from two excerpts on sw103a. The replay
lists every dispute, including CSV lines 3094, 3095, 3098, 3102,
3103, 3168, 3169, 3173 and 3174. The following checks came after
seeing the shortage. Leaving out each gallery year in turn retains
all nine G wins. Using every tag yields only 17 earlier disputes
and still nine later on the same single date. That is an upper
bound on available comparisons, even counting repeated views.

Codex designed and ran the test. Reading workbook XML independently,
grouping medians by date and comparing vector norms reproduced all
25 cases, the all-tag counts and the later result after dropping
each gallery year. A classification boundary shared by the library
and one field could produce agreement without any biological effect.
No attribution, hearing or behavior inference follows. Obtain blinded
labels on independent dates with several examples per conflicting
name pair before comparing the two fields again.
