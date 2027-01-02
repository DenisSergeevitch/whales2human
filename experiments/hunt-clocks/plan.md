# One fixed clock per tag when hunts overlap

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory methods audit of
[@lari4's T-5677](../tag-pair-worlds/README.md) and [T-5605](../../tools/tag-onset-bench.md).

On the seven previously scored Norwegian encounters of T-5677, can a
single choice of clock per tag put the typical overlap of buzz starts
with another tag's hunting intervals nearer to hunts aligned by number
than to records aligned by time of day? A crossing inside the permitted
range, including any leave-one-encounter-out median, would defeat my
prediction that the reading survives. I also expect at least one
individual encounter to change sides, given the published
[clock example](../tag-pair-worlds/README.md#corrected-after-a-review).
I have seen the published results, code and corrections, including the
two endpoints and the anomalous duration below. I have not computed the
joint ranges. The tag bench's [chance guide](../../theories/current/chance-summary.md)
concerns comparison choice. We check the calibration behind it, without
testing any response, estimating false alarms or earning a progress check.

In a trio, making A early against B by five minutes and B early against
C by five implies ten minutes between A and C. Giving every pair five
minutes in that direction is impossible. Conversely, clocks that cross
a hunt boundary between the tested endpoints might matter more. Compare
jointly feasible errors with the wider set of independently chosen
pair differences. See also [T-5497](../w2h50-m26/clocks.md) for a related
boundary problem in a different score.

## Inputs and reuse

Base `27f76feef04ff7e679d5665b2ddeef51d8503d30`. Check SHA-256 first.

- [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), A. Burslem,
  P. Miller and S. Isojunno, 3S field and acoustic audit teams, OSF
  [g698z](https://doi.org/10.17605/osf.io/g698z), v1, CC BY 4.0.
  Use [#3107's extract](../dc-blackfish-audit/extract/README.md)
  `s2648r_audit_rc_buzz.csv.gz`,
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.
- [T-5677 print](../tag-pair-worlds/pairs.txt),
  `a36dcc1e21a6eab6360ef89651786c50011ca759ca2458da71227dc10d4039cc`.
  Use this only to check reconstruction. No code from either parent imported.

All 44 records are reused. No holdout or fit. Retain the groups of
[T-5677](../tag-pair-worlds/plan.md), including views across midnight.
These include the 2005 199a/b/c, 2017 182a/b and 186a/b, 2019 241a/b,
244a/245a, 254a/255b/c/d and 259a/b overlaps. Exclude 2019 253a/b
(one whale and under an hour), keep 253c in its group. No extra
observations from S148M, S160W, S299R or S429C. Use full IDs.

Follow [known faults](../../tools/known-faults.csv). Reproduce with
[the negative RC on sw10_147a](../../theories/failed/restart-bridge.md#one-negative-rc-duration)
for comparability, then exclude that one row and repeat. This tag can
affect the references. Use event GMT seconds throughout, no attachment
clocks or minute joins. No headings, depths, blackfish, strokes or
minute buzz flags. Include all sessions as in the main reading, with no
assumption of sonar-free time. The record spans below are annotation
limits. They cannot prove complete coverage, attachment or silence.
[Proximity](../../theories/failed/norway-pair-separation.md), direct
paths, travel times, echoes and assignment of the recorded sounds to
wearers remain unresolved. A and B denote tag files. This is a
retrospective co-occurrence measure using whole hunts, with no forecast
time, behavioral horizon, identified listener, or claim about hearing.

## Reconstruct the two reference values independently

Copy the [bench rules](../../tools/tag_onset_bench.py) and
[pair comparison](../tag-pair-worlds/pairs.py) as follows.

1. Per tag take all RC and BUZZ intervals from GMTtime to GMTtime +
   duration (binary64), minimum start to maximum end for its span. Round
   seconds with floor(t + 0.5). For hunts merge sorted overlapping or
   touching intervals first, including zero-length rows, taking the
   larger end. Then join successive merged intervals across gaps at
   most 480 s, advancing to the later interval's end. Keep spans at
   least 600 s long. Endpoints count, rounded for scoring and unrounded
   for linking a donor buzz to its own hunt.
2. Connect tags with positive span overlap or starts at most 43,200 s
   apart. Use connected components. Name each by the tag with the most
   buzz starts (ties alphabetical), requiring at least 50. For receiver
   B, donors are all tags with at least 50 starts outside its component,
   one vote per tag. Use only donor starts within the donor's own hunts.
3. W0 places each donor start on B at the same rounded UTC second of
   day, adding whole days to fall at least 120 s inside B's rounded
   record at each end. Choose closest to B's rounded span midpoint,
   earlier on a tie. W1 maps that start's unrounded fractional distance
   through its hunt to the same numbered hunt of B, then rounds and
   applies the same 120 s guards. Skip unavailable placements. For
   each world average the per-donor fractions inside B's rounded hunts
   over donors with placements. Validate means, donor counts and
   exclusions against the unshifted print, means to 0.000001.
4. In real ordered pairs A to B with at least 3,600 s shared, take
   **all** A buzz starts at least 120 s inside both rounded records.
   Compute their fraction inside B's rounded hunts. Abstain below 20
   kept starts or W1 − W0 below 0.05. Position is (fraction − W0) /
   (W1 − W0), without clipping. Average eligible directions equally per
   encounter. Require exact unshifted counts and means within 0.000001
   of the print on the original rows. Stop and explain any disagreement.

## Change the clocks

Keep grouping, the 14 distinct overlapping pairs and both references
fixed at their reconstructed values for each version of the input.
We test relative alignment within the real pair against fixed
benchmarks. This does not recalibrate UTC for donors.

- One constant whole-second offset per tag, minimum zero in each
  encounter and maximum at most 300 s. This reproduces the parent's
  relative range as a stress test. It is no estimate of error or drift.
  Shift each tag's entire span, hunts and starts together, recomputing
  overlap and both 120 s guards. This differs from moving only starts
  on the original common span in the parent's side readings.
- Evaluate every pair difference from −300 through +300 s inclusive.
  If eligibility changes, retain only directions eligible throughout
  the range and report which ones were dropped at zero as well. If an
  encounter loses all directions, call the check inconclusive.
- First bound each encounter by minimizing or maximizing each
  *unordered* pair's sum independently (opposite signs for its two
  directions). Divide the sum by the number of retained directions.
  Then enumerate all jointly feasible offset vectors, reporting
  extrema, example offsets attaining them, and whether each encounter
  can reach the other side of 0.5. Independently recount the extrema
  at those offsets and check the median bounds using the wider set.
- The median is monotone in each argument. Compute its attainable
  bounds from vectors of encounter minima and maxima, also dropping
  each encounter once. For even counts average the middle two.
  The clock reading survives only if **all** upper bounds, full and
  after one deletion, are strictly under 0.5. If one reaches 0.5,
  give the witnessing clocks. A lower bound above 0.5 would force the
  opposite reading for that summary. Report original and cleaned
  readings separately. These are finite sensitivity ranges, with no
  inference to unrecorded encounters.

Replay from the repository root with Python 3.11+ and NumPy using
`python3 -I experiments/hunt-clocks/audit.py`. Include a synthetic
trio where the pair bounds conflict and a pair where they agree.
