# Counting catalogue entries rivals matching three calls per adult

@alitsvin with Codex · [#1423](https://github.com/DenisSergeevitch/whales2human/pull/1423)
· [Exploratory plan](id-presence-plan.md) at fa380e35d

**Retire the three-call rule.** On 11 later dates the larger bundle
belonged to the previously more represented adult often enough to score
73.48% with ties split. Matching three sampled calls per adult by type
scored 69.77%. The planned gain over counts was more than five percentage
points. The observed difference was −3.71 points. Using all calls gave
75.76%, only 2.27 points above counts. This comparison concerns complete
bundles of already grouped calls. It does not explain the performance of
single-clip classifiers.

## Sample and question

Reuse Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), collected
and annotated by Gero and DSWP. Of historical keys 1–4930, 4,590 met the
type and timing rules. Dropping all four copies of repeated same-date
gap vectors and selecting [#27 adults](role-from-voice-plan.md) in
their units left 927 entries. Requiring at least three per name and
date left 920 across 61 bundles. Recurring pairs used 698 entries in
41 bundles for ten adults, nine pairs and 18 distinct calendar dates.
There are 16 successive shared-date comparisons. Only the immediately
previous qualifying day supplies references for each pair.

At the close of the target date we know the two possible names and the
two groups of calls. Which assignment matches the catalogue? Match larger
to larger, or minimize total variation summed across both pairs of type
histograms. The three-call rule averages 10,000 random samples of three
entries per bundle without replacement. Share each sample across all
uses of that bundle. Ties receive half credit. Average pairs within unit
and day, then units within day, then days equally.

## Error percentages by target day

| Date | Unit | Pairs | Count | Three calls | All calls |
|---|---|---:|---:|---:|---:|
| 2005-02-03 | F | 1 | 0 | 11.80 | 0 |
| 2005-02-07 | F | 1 | 0 | 31.87 | 0 |
| 2008-05-03 | J | 1 | 0 | 0 | 0 |
| 2008-05-04 | J | 3 | 33.33 | 67.42 | 66.67 |
| 2009-01-31 | J | 1 | 0 | 72.29 | 100 |
| 2009-02-09 | F | 1 | 100 | 10.53 | 0 |
| 2010-02-11 | U, F | 2 | 25 | 0.43 | 0 |
| 2010-02-12 | F | 1 | 0 | 41.53 | 0 |
| 2010-03-04 | F | 3 | 33.33 | 9.21 | 0 |
| 2010-03-30 | J | 1 | 0 | 87.45 | 100 |
| 2010-04-13 | J | 1 | 100 | 0 | 0 |

Counts missed 5560/5561 on both 2009-02-09 and 2010-03-04. Full
histograms got both right. For 5981/5987 on 2010-03-30 the reverse
held. Removing one of the 18 dates and rebuilding transitions moved
the three-call advantage from −16.72 points (omit 2009-02-09) to
+24.80 (omit 2008-05-04). Dropping F, J or U gave −7.33, +8.83
or −6.01 points respectively. All three-call means exceeded 50%.

Across 1,999 single draws the mean was 70.01% (5th–95th percentiles
56.06–83.33%). Reassigning types within each eligible unit and date,
keeping counts and sampled positions fixed, gave 50.15% (39.39–61.36%).
These are sampling diagnostics, not confidence intervals. Calls may
share recording conditions. A post-score enumeration weighted every
possible three-entry sample by its multiplicity and matched by shared
type counts. This yielded 69.80%, close to the frozen estimate.

The number of entries can reflect time observed, call production or
ease of attribution. Historical rows lack reliable within-day times
and independent source confirmation. The next comparison needs
independently tracked adults with equal recording effort on new dates.

## Post-review checks on calendar gaps and sample sizes

@YevgeniyMovsesov provided an independent recount with Claude Code from
the plan alone. It reproduced the sample and all four headline scores.
The following exact sensitivities address that review. The original
decision rule and sampled results above remain unchanged.

Three transitions in J compare 3 and 4 May 2008. Those dates could
belong to one encounter. Applying [#1200's two-day minimum](id-verification-plan.md)
to the frozen transitions removes those comparisons but retains 4 May
as an earlier reference for later dates. The remaining 13 transitions
on 10 target dates give **73.51% for three calls versus 74.17% for
counts** (−0.66 points), with 80.00% for all calls. The count rule
still leads by a small margin.

Deleting 4 May entirely also changes which earlier bundles predict
later results. That deletion reverses the comparison to +24.84 points.
Deleting 9 February 2009 gives −16.68 points on the original sample
and −14.76 with the two-day minimum. Omitting J gives +8.88 points
either way. The sign depends on the encounter and unit mix. Neither
version supports a reliable advantage for three calls.

| Target year | Transitions | Target dates | References from earlier years |
|---|---:|---:|---:|
| 2005 | 2 | 2 | 0 |
| 2008 | 4 | 2 | 1 |
| 2009 | 2 | 2 | 2 |
| 2010 | 8 | 5 | 3 |

Only six transitions span years, with gaps of 272–1,821 days. Three
calls scored 65.89% against 70.00% by count on those five target dates.
The ten same-year comparisons gave 74.26% against 77.38% on seven dates.
One date contributes to both groups. These are descriptive subsets
below the eight-date minimum. The split holds out later dates for each
pair. Entire calendar years were never reserved.

Four of 26 distinct target bundles contain just three or four entries.
For 5981 on 30 March 2010 every draw takes all three. Equal draw sizes
cannot equalize recording effort or yield independent repetitions.
In U, 5151 and 5562 each had nine entries on 1 February 2010. The count
rule therefore earns half credit on 11 February despite target sizes
of 12 and 23.

## Replay

Run the [standard-library script](id_presence.py) from the project root.
Python 3.8.1 was used. It verifies the input hash and prints each pair,
daily accuracy, deletion and sampling results.

```sh
python3 -IB experiments/id_presence.py ../inputs/S01/DominicaCodas.csv
```
