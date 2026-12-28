# Which caller errors could erase the opening-to-closing relation?

T-4041 · [#4041](https://github.com/DenisSergeevitch/whales2human/pull/4041) · Exploratory mathematical and archive check

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**No choice among the disputed rows reverses either sign.** In
these two Dominica catalogues, a longer mean opening gap goes with
a longer final gap, less than proportionally on the log scale. Using
the opening improves prediction across held-out dates. Both statements
survive even if an analyst sees the answers before deciding to keep
either, both or neither entry in every disputed pair.

The guarantee covers removal of rows while keeping the remaining
timings and labels fixed. Can moving a call to a third caller,
changing its boundaries or missing other duplicates erase the relation?
Those questions remain open.

## Why two ordinary checks can miss the range

[@lebedevilya's original comparison](opening-tempo-within-whale.md)
used the mean opening gap to predict the final gap of a completed
coda, comparing calls with the same published name and type.
The author's [correction in #4027](https://github.com/DenisSergeevitch/whales2human/pull/4027)
used [@lemonleks's pair list](../../tools/coda-pairs.md) to remove
second copies also in S01. Our source rebuild confirms the corrected
counts and gains. All 50 links with both names eligible in S01
and all 51 in S19A assign different names to the two recordings.
Both rows are on the same calendar date. A copy cannot train the
prediction for its twin, but it can affect predictions on other dates.

Gain is the reduction in mean absolute error of the log final
gap compared with the caller-and-type mean alone. Average first
within a held date, then equally across dates with scores.

| How to resolve eligible pairs | S01 rows | S01 gain | S19A rows | S19A gain |
| --- | ---: | ---: | ---: | ---: |
| Drop both | 2,682 | +0.043442 | 1,243 | +0.073653 |
| Keep both | 2,782 | +0.044005 | 1,345 | +0.076616 |
| Keep one as in #4027 | 2,732 | +0.043422 | 1,294 | +0.073755 |
| Keep the opposite copy | 2,732 | **+0.044079** | 1,294 | **+0.076889** |

In both catalogues the opposite choice beats **both extremes**.
It also gives a steeper slope than either extreme. And S01's
corrected gain falls below both. Even the number of predictions
changes. With 1,294 rows in S19A, 455 get a score when keeping the
reference copy, 488 when keeping the opposite one. We therefore
let the fitting set, comparison means and scoring support all vary.

## A guarantee for every subset

The [plan](../../experiments/ambiguous-links/plan.md) makes each
eligible endpoint independently optional when both sides qualify.
The larger check allows deletion of any eligible row touching a
listed link, even when the other recording lacks a qualifying name.
Every row outside the specified uncertainty set stays.

| Sample | Optional rows | Scored rows | Scored dates | Slope bounds | Gain bounds |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01, both eligible | 100 | 1,965–2,018 | 49 | 0.5490 to 0.5583 | +0.040736 to +0.046380 |
| S19A, both eligible | 102 | 449–494 | 10 | 0.6012 to 0.6146 | +0.061365 to +0.087274 |
| S01, all links | 312 | 1,796–2,018 | 48–49 | 0.5326 to 0.5691 | +0.025159 to +0.064609 |
| S19A, all links, refined | 320 | 315–494 | 9–10 | 0.5760 to 0.6357 | +0.016076 to +0.173664 |

These are conservative bounds on the scores in these files.
The extremes may be unreachable. They say nothing about sampling
uncertainty. The [proof](../../experiments/ambiguous-links/#proof)
uses the fact that adding observations increases the scatter
matrix in positive semidefinite order, even after re-centering.
That gives slope bounds in every training fold. We then allow
more choices than can coexist to bound the possible errors.

**What changed after the first calculation.** The original bound
for the last row ran from −0.008003 to +0.173664. The prescribed
search found no negative score. Neither observation settled the sign.
The [next plan](../../experiments/ambiguous-links/refinement-plan.md)
uses the fact that the opening and closing means must be based on
the **same** training calls. On 1 April 2015 alone the lower bound
improved from −0.342488 to −0.145550. The combined lower bound is
now positive even when omitting one scored date from the mean while
keeping the other fits fixed, at least +0.009711. This refinement
was exploratory. Both primary checks passed with the original method.

## How much separate evidence?

The archives share recordings, as [#4027](https://github.com/DenisSergeevitch/whales2human/pull/4027)
quantified. In S01 from 2005 through 2012 alone, the earlier result
reproduces at +0.034259 with slope 0.484052 on 1,506 calls. Exclude
also **every name code found on any eligible S19A row** before
removing copies. Seventeen of 24 codes remain. Among 1,061 calls
on 38 dates, 908 score on 32 dates and 27 dates gain. Gain is
+0.038001 with slope 0.452969. This adds a check on disjoint
calendar dates and archival codes. The population is shared, the
split is exploratory and the early calls lack matching clock data.

Type and click count require the completed call. Differences between
subtypes, annotation and shifts in a day's overall tempo could
generate this association. The bounds leave the original bootstrap
and shuffle decisions unverified under arbitrary selections. They
give no evidence of a listener or an online prediction of an
ending. See the [ending guide](ending-guide.md) for the separate
question about [W01](../../discoveries/closing.md).

On independent encounters with externally localized callers and raw
clicks, record all alternative name assignments and segmentations
before scoring. A stronger audit would allow moving one observation
between cells, and compare a predictor that knows only the prefix
against the same history without its timing.

[Sources, equations and replay](../../experiments/ambiguous-links/)
