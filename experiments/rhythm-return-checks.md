# Follow-up after scoring S01

The [original plan](rhythm-return-plan.md) gave eight development B
returns (six forecast wins), four later returns (negative gain on both
dates), and just three matched comparisons on one day. All four later
cases followed one interval. The first sign changes under the
overlap check. S01 line 896 is a win despite an opening far from A0.
The extra mark between the alternate-tag anchors 2113 and 2115
consists of a single click. No plan thresholds will change.

Before running on [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment):

1. Replay the strict definition unchanged on the same 13 tags in this
   retagged table and on sw103a (12 April 2016), a separate date from
   the S01 catalogue, previously studied in this repository. Its role
   inventory and 134 rows are known. This is one exploratory application
   with no tuning or independent validation of an absence. Use REC,
   Whale, TsTo, nClicks and observed intervals. Retain invalid calls
   as barriers. Use Duration for the end of a truncated row when testing
   prior activity. The same criteria for temporal comparisons apply.
2. For each original strict B return count unchanged full histories by
   exact REC, decimal start, click count and gaps in every position.
   Require the same local two-role sequence up to renumbering and no
   new intervening row. List unmatched targets. Check differences of
   class, coverage or alignment without adjudicating a correct source.
3. On S01 distinguish true contraction towards A0 in this recording
   from a win against a poor forecast. For each re-entry, report the
   signed step in log time and the individual d changes. Check the
   observed contraction difference within each original match and
   compare to the step before re-entry. Show all possible eligible
   matched controls per B, and how many share its REC. No new fitting.
   Partition the overlap diagnostic by whether initial B extends into
   A0 and whether returning B starts before the prior A ends. This
   is a diagnosis of sample changes only.

An independent implementation will check the score and example lines.

## Locating a discrepancy after the exact comparison

Only two of the eight development histories agreed exactly. S19A
had six eligible cases, with equal-date gain −0.016549. A REC
abbreviation is documented in the [local-turn audit](../theories/failed/local-turn.md).
The standout difference is S01 893 and S19A 883, the opening
reference for targets 896 and 886. The second gap in the latter table
is about 1.4 microseconds. The individual forecast gain changes sign.
The case with target 561 also changes click count in S19A. These
are observations from the scored rows, not hypotheses on new data.

For diagnosis, link every S01 history by tag and unique exact decimal
start, ignoring REC only for this comparison. Print unmatched, count,
gap, local order and REC differences. Compare the same shared histories
using (a) S01 as published, (b) S19A as published and (c) S19A with
only the reference span on row 883 replaced by its S01 counterpart.
This last substitution isolates leverage, never a data correction.
Check the sum of declared intervals against Duration and the displayed
gap position on the disputed example. Do not modify either source.

## How often could an extra interval change the opening?

Among six shared development returns, changing only that reference
span reproduced the entire score difference (+0.010360 vs −0.016549).
The S01 row's Duration exceeds its gap sum by 1.4 microseconds. This
motivates one final descriptive input audit before counting occurrences.
Use the same 13 selected tag streams, unique exact tag/onset on both
sides, at least three declared clicks and positive declared intervals
in both rows. Count unequal two-gap spans and isolate cases where
deleting just one S19A gap reproduces the complete S01 gap vector
exactly, uniquely. Report how often the deleted gap is one of the
first two and within 0.1 microsecond of S01 Duration minus its gap sum.
List row locators with --details. No causal attribution, filtering,
additional fitted rule or change to the primary sample.
