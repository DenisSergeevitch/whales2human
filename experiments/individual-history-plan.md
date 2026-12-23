# What follows a returning individual code?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory archive study.
Read the source ledger, metadata, previous research (especially #767) and
coverage before this plan. The new scores have not been seen. Reuse
[S82R](../SOURCES.md#s82r-recording-identifiers) historical keys 1–4930
only. No later deployment or dialogue rows, no interpretable clock within
these recordings. These are properties of annotated calls. No direct-path,
caller, hearing, response or translation inference. Dates may share whales.
Remove every copy of a complete gap vector duplicated on a date, even if
the codes disagree. Gaps stored as integer tenths of microseconds. Challenge
with all rows lost to this exclusion restored. Give calendar dates equal
weight, averaging unit results first within date. Require ≥6 dates from
≥2 units per prediction and all required gains positive in each single
target date omission with forecasts held fixed. Preserve failed tests,
show examples, check dependence on units and recompute independently.

Keep complete positive intervals and plain four-digit IDN, within unit.
#82 asked if a companion predicts later fast starts. #656 used different
donors for a hidden click and #785 matched pairs. Here the target identities
are supplied, the baselines include historical coded peers, and the
outcomes are distributions or residuals. #764 compared coded and anonymous
mixtures and #767 predicted an entire unit. All predictions precede the
date except co-recording selection for H4 and conditioning on the named
type for H3. These cannot identify an unknown whale.

Define own library A and a pooled library P of *other* individual codes
in the same unit. Use only strictly earlier calendar dates. Require at
least three marks per library in the specified stratum and allow a single
target. Forecast by all historical rows in each library. Give codes equal
weight within unit day after averaging over their marks. For H4 average
pairs within recording and recordings within unit day.

1. **H1 · length choice.** Individual preferences predict lower Brier
   loss for the probability of five clicks among all trains, A vs P.
   Require ≥.01 gain and a positive gain over using all prior coded rows
   of the unit, including A.
2. **H2 · repertoire choice at fixed length.** Among named fives,
   predict the five-way type distribution (final ELKI2name token other
   than NOISE). Require ≥.02 gain in sum-of-squares multiclass Brier
   loss, A vs P, and a positive gain over the combined library. Distinct
   lengths can simply offer different rhythm inventories.
3. **H3 · clock within a type.** Given the complete 1+1+3 label,
   estimate summed gap duration by its historical median. Require
   ≥5% lower absolute error from A than both P and combined. Conditional
   reconstruction only, as labeling can use the answer.
4. **H4 · shared change.** When two codes occur in the same REC on
   the target day, do they deviate together from their own historical
   five-click rates? Require each has three historical rows and each
   has ≥2 current rows there. Use all trains. For each unordered pair,
   multiply observed minus historical rates. Compare this mean product
   with zero and with the mean from replacing each partner's residual
   in turn by its deviation on the latest earlier eligible *date*
   (all files, ≥2 rows that date with ≥3 still earlier). Require ≥.01
   above zero and ≥.01 above the latter control. Exclude pairs without
   both controls. Shared recording context could create alignment.

For H1–H3 also downweight prolific prior peers by giving each peer equal
influence in P (mean rate, distribution or mean of individual medians).
Across all tests report single-unit influence. Repeated codes, uncertain
attribution and incomplete sampling can confound each result.
