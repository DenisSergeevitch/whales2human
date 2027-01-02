# How long does an early timing correction last on two tags on one whale?

T-1514 follow-up by @ivanbaluta, 28 December 2026. Exploratory.
Plan fixed before matching. One previously studied deployment.

## What is new here?

[T-429](../../theories/failed/thirty-checks.md) already reports 39.8 ms/h
of drift and a line within 1.4 ms of shared runs over 8.8 h. It also
reports a second timing peak about 7 ms away. [E5](../thirty/scores/e5.txt)
used 19 local anchors. [T-1514](../two-tags-one-whale/same_whale.py)
used the shared-click clock for a depth comparison.
[#3758](../nor-control/shift.md) found 271 and 348 hits in the two
halves of A, with median discrepancies near 6 ms on that prior clock.
Its [coverage audit](../nor-control/coverage.md) showed why all 1,615
late B queries lacked a simultaneous target. The [click lists](../nor-control/bound.md)
span about 8.934 hours together. [T02](../../theories/current/paired-beat.md)
uses local matches to place a hidden mark.

All those analyses include this same encounter. Can **only the first
three hours** predict the first listed time on A given the first time
on B, hours later, without updates? A steady rate should beat holding
the last anchor. Changes in path, picked pulse or clock rate could
make extrapolation less accurate. The earlier whole-record rate and
the exact offset at 1.96 h are known. Neither enters a forecast.

## One recording, two lists

Use only [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Tiago A. Marques, [supplement at f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377)
and the 3S-2019-OPS field and annotation teams. Check clall.txt SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
No separate license identified. Keep detections local. Use tag and
sss only. Sort seconds ascending, retain ties, use exact decimals.

Norway, 5 September 2019. sw19_248a (A) and sw19_248b (B) were deployed
on the same whale per [S164F](../../SOURCES.md#s164f-double-deployments)
(Kvadsheim, Lam and the cruise report team, Table 3.1 note 1).
Use the assignment by reference. Neither attachment at every mark
nor a particular source is assured. Keep all views together as one
spent case. Both lists are among the [sonar-exposed tags](../../tools/known-faults.md).
Omitting those leaves zero cases. The lists differ in rapid-click
coverage. Exclude runs with any gap outside 0.3 to 2 s, including
shorter gaps. Infer no pauses, buzzes, hearing or behavior. Missing
marks can remove opportunities. Shared detections are the target.

## Split before looking for pairs

1. For coarse boundaries only, add 6587 s to B, the whole-second
   [E2 offset](../thirty/scores/e2.txt) informed by this entire day.
   On these coordinates start at the later first mark plus 60 s.
   End at the earlier last mark minus 60 s. These bounds describe
   listed opportunity, not continuous recording. Report raw spans.
2. Train for 10,800 s from that start. Freeze at the cutoff.
   Leave a 60 s gap, then test to the end. Use left-closed,
   right-open intervals throughout. Clock estimates use no later
   data. Check that trimming both lists to times strictly before
   cutoff gives identical training matches at the same start.
3. Follow the [#3758 rhythm screen](../nor-control/plan.md).
   From the first mark of the **full** A list take consecutive
   disjoint groups of 13 marks, dropping any remainder. On B take
   every sliding window of 13. Require all 13 marks inside one
   segment and all 12 successive gaps in [0.3, 2] s on both lists.
   Search separately within train and test. Match if every
   corresponding gap differs by at most 5 ms. No test of start
   separation, chronological order between groups or forecast error.
4. Require exactly one candidate in each direction among these A
   groups and B windows. Among such pairs drop **both** sides of
   every overlap in B indices. Count opportunities, any matches,
   unique matches and retained pairs. As a decoy reverse the order
   of the 12 A gaps and repeat the same pairing rules.
   Each final pair contributes one start. Eligibility is retrospective
   after both rhythms are complete. This tests alignment conditional
   on a link, never detection or anticipation of a click.

## Forecast and verdict

Use raw B time x and lag y = raw A minus raw B in seconds. Group by
the first B mark on the coarse coordinates. In each of six consecutive
30-minute training bins with at least five pairs, take the median x
and median y separately (average the two central values for even n).
Use the latest qualifying bin as the anchor for both methods.

- Hold its lag fixed, or add a rate times elapsed raw B time from
  that anchor. Estimate rate by the median of the slopes between
  every pair of qualifying bin centers (median x, median y).
  Predict A by adding the predicted lag to x.
- Report absolute error in ms overall and in one-hour bands starting
  **at cutoff**, including the last partial band. Report n, median,
  90th percentile (rank ceil(0.9 n), one based), maximum, counts
  within 10 and 100 ms inclusive, wins and ties. Locate the worst
  miss by band and rank among retained pairs ordered by B time,
  earliest on ties. Count a win for strictly smaller error.
- Require four qualifying training bins and four test bands with at
  least ten pairs each. Require at least ten times as many retained
  pairs as reversed pairs (floor the latter at one) in both segments.
  Otherwise report insufficient evidence. Keep sparse bands in
  overall scores and label them unassessable for the hourly rule.
- The line must lower median absolute error by at least 10 ms overall
  and in **every** assessable band. Delete each qualifying early
  bin once, reanchor and refit from the rest. Require a strict
  overall median advantage each time. A miss retires that gain
  claim. Report the range of rates and gains. Also show overall
  gains after omitting each occupied test band in turn.
- Separately ask how long each forecast keeps at least 90% of pairs
  within 10 ms, the scale of the earlier [shared-click comparison](../../theories/failed/thirty-checks.md).
  Report the first assessable band below target, any recovery and
  the last tested horizon. Never bridge an unassessed hour or
  infer an exact failure time. Give the same breakdown for a looser
  100 ms target as in [#4365](https://github.com/DenisSergeevitch/whales2human/pull/4365).
- Repeat matching, fitting and scores with a 2 ms gap tolerance and
  separately with 6586 s instead of 6587 for coarse bounds (5 ms).
  Report these as sensitivities only. No tuning on later starts.

One encounter cannot estimate between-whale uncertainty. This can
resolve transfer within these lists only. It cannot validate hardware
clocks or a listener response. Check the fit on a known synthetic rate,
cutoff, ties, ambiguity, overlap, boundary and sparse cases. Recount
the main comparison independently from the original file.

Python 3.12, standard library, from the repository root.
[Input instructions](../click-imprint/README.md#inputs-and-commands)
through clall.txt only, D outside the checkout.

```sh
python -I experiments/one-whale-clock/test_method.py &&
python -I experiments/one-whale-clock/run.py "$D/S429C/clall.txt"
```
