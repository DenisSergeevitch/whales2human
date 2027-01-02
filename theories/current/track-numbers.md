# T-3778 · Does track 0 still mean track 0 after a recorder is recalibrated?

[Plan before scoring](../../experiments/track-numbers/plan.md) · [Results](../../experiments/track-numbers/result.txt) · [#3778](https://github.com/DenisSergeevitch/whales2human/pull/3778) · 27 December 2026

Performed by: @weals-theater (with OpenAI Codex)

**Do not join the new depths to the old click intervals by track number
alone.** At Blake Escarpment, **198 of 769** such joins disagree in
bearing by more than 10° and **96 by more than 45°** even after
allowing for the recorder's changed orientation. In **25 of those 96**
a different number uniquely fits the direction and shares at least
two minutes. The two runs also give a separate measure of click timing.
Where it is available it is closer for the alternative in **23 of 23**
comparisons. These are checks on the same recordings.

This concerns a [sensitivity analysis of T-2991](../failed/adeon-updown-pace.md#two-corrections-that-were-open-at-the-time)
by @apodgaiko. Does a whale going up click at a different pace from one
going down at the same depth? The original calculation reproduces.
[@crimeacs checked whether dive labels persist within a track](https://github.com/DenisSergeevitch/whales2human/pull/2991#issuecomment-8071926359).
Here we check the join between two versions of the tracks.
Matching by direction on a fixed subset moves the pooled contrast little.
The question still open is what the full corrected tracks would say.

## What happened to the number

[The reviewer](https://github.com/DenisSergeevitch/whales2human/pull/2991#pullrequestreview-6510843617)
asked for another look when the corrections were in.
[The original check](../../experiments/adeon-updown-pace/after.py)
substituted a depth table but kept the old paces, matching by filename
and `whale`. Its checksums correctly stop a silent switch of versions.
We tested that procedure with the [newer tables](../../experiments/track-numbers/inputs.sha256).
Our numbers therefore do not describe the older snapshots used in review.

[AMAR384 moved](../../experiments/adeon/lander-moved.md).
[The new analysis](../../experiments/lander-moved/follow.py) by @abarsegov
follows the trains of clicks **again**. [The tracker](../../experiments/adeon/lander.py)
builds groups from echo matches and sorts them by the number of supporting
links. [The depth code](../../experiments/adeon/heading.py) and the
[pace code](../../experiments/adeon/pace_after.py) each number the
retained trains in order within a recording. A change to the groups or
their order can change what the same number refers to.

For example, in `AMAR384.20181125T042618Z` the first two tracks are
consistent with a swap. Each of these four tracks has depth in minutes
0 through 4. The angle in the table is the mean bearing in its own frame.

| New number | New bearing | Old bearing at this number | Old candidate | Old bearing of candidate | Gap to same number after frame allowance |
|---|---:|---:|---:|---:|---:|
| 0 | 79.00° | −36.89° | 1 | 85.44° | 121.75° |
| 1 | −43.15° | 85.44° | 0 | −36.89° | 114.59° |

## Check the alternatives

For each old mean bearing we allow all elevations from −60° to +60° and
map the corresponding rays into [the new frame](../../experiments/lander-moved/verticals.json).
Keep a possible match if the new bearing is at most 10° from that arc.
Require a unique match **in both directions**, then two overlapping depth
minutes. Every track competes, even one without a pace. The
[plan](../../experiments/track-numbers/plan.md) specifies the order and
the two lists of [track summaries](../../experiments/moves-together/hour.py).
The number and pace do not choose a match.

- Of 769 updated tracks with a pace by number, 587 have no match under
  this rule, 141 keep their number, 41 suggest a different number.
  In 25 of these 41 the original number misses the arc by over 45°.
  They span 19 recordings on 10 dates. Four rows form two reciprocal
  swaps. Omitting any date leaves 21 to 25. We expected at least two
  dates. Of the 587 without a unique eligible partner, 157 have a
  same-number gap over 10° and 71 over 45°. See the review check below.
- For 23 of those 25, all three standardized pace values are readable.
  Median absolute gap to the new value is 0.4887 at the old number and
  0.0441 for the alternative. This quantity uses steady intervals and
  separate standardization across releases. It is correlated with the
  raw pace used below and cannot establish an identity independently.
- Narrowing the angular allowance to 5° gives 27 conflicts. Widening it
  to 15° gives 22. A wider allowance admits more competing tracks, so
  uniqueness can fall. At ±75° elevation the count is 24. Turning every
  new bearing by 90° gives three conflicts, no reciprocal pair. The 303
  and 104 tracks at two unaffected sites, Savannah Deep and Wilmington,
  keep exactly their numbers and bearings, with no unmatched keys.

**Could the mean alone jump?** A check added after scoring. Rotating
a mean ray is not the same operation as averaging rotated rays.
Suppose the same equally weighted directions are expressed in two frames
whose rotation angle is δ, with original elevations within ±60°. When
δ < 30°, the change of each azimuth is at most
ρ = arcsin(sin δ / cos 60°). This follows by taking the shortest angle
to a meridian at the proposed new azimuth. The unit arrows on the
horizontal circle then move by at most 2 sin(ρ/2), as does their mean.
For means separated by d in bearing, the distance is at least
2 R sin(d/2), with R the smaller mean length. In the 25 comparisons
this requires **R ≤ 0.344**, even allowing 0.01° difference from rounding.
A diffuse mean can do this. We cannot measure R from these summaries.
Smoothing changes, new click membership, splitting a track and elevations
outside the assumed range can also defeat this argument.

## Review check across all 769 joins

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3778#issuecomment-8123091128)
pointed out that the planned count of 25 requires a plausible substitute.
We repeated the wider check after review. Both bearing calculations agree.
The 198 and 96 in the opening include cases without a substitute.

| Minimum gap under the same number | Standardized pace differs by less than 0.1 |
| --- | ---: |
| Through 10° | 400/527 (75.9%) |
| Over 10° through 45° | 7/93 (7.5%) |
| Over 45° | 6/87 (6.9%) |
| All other old numbers in the same file | 346/2,462 (14.1%) |

Both pace values are available for 707 of 769. Including exactly 0.1
adds one to the first numerator. The last row counts comparisons,
with several possible per track. Poor agreement extends beyond the
25. A fraction of wrong assignments would require knowing how often
unmatched true and false pairs resemble one another. Selected matches
and other numbers may give different rates, and both measurements
use the same sound.

Removing same-number gaps over 10° after the other-day exclusion
leaves 1,412 tracks and a contrast of +0.01197, compared with +0.02019.
The original 4,000 date draws give a 95% interval from −0.02486 to
+0.05714. The review gives −0.0288 to +0.0566. The point estimates
agree to four places and both intervals include zero.
Run `python3 -I experiments/track-numbers/all_joins.py` from the root.

## How much does it matter for the pace comparison?

Use [the same regression](../../experiments/adeon-updown-pace/plan.md#method-in-full)
on log inter-click interval, up minus down, adjusting for station-day,
50 m band, depth and level motion. The direction boundary is 0.30 m/s.
Intervals resample whole station-days 4,000 times. No draws failed.
The [day exclusion](../../experiments/which-animal/README.md) removes
only days marked for likely other animals by @lemonleks.

| Depth and pace pairing | Tracks | Days | Contrast (95% interval) |
|---|---:|---:|---:|
| T-2991 original, before either change | 1,622 | 128 | +0.0022 (−0.0315 to +0.0438) |
| Current recalibration, unchanged numbers | 1,709 | 129 | +0.0167 (−0.0142 to +0.0536) |
| Also exclude doubtful days | 1,603 | 117 | +0.0202 (−0.0113 to +0.0597) |
| Also exclude AMAR384 entirely | 890 | 70 | +0.0538 (+0.0033 to +0.1220) |
| Fixed subset, unchanged numbers | 1,061 | 105 | +0.0375 (−0.0084 to +0.0950) |
| Same subset, bearing match | 1,061 | 105 | +0.0315 (−0.0158 to +0.0903) |

The last two rows keep every depth, day, motion class and control fixed.
They include the same 890 other tracks plus 171 from AMAR384 with both
paces available. Of those, 39 change assignment. In that recorder alone
the point estimate moves from −0.0501 to −0.0979, with just 18 upward
tracks. The pooled intervals stay inside the parent study's ±0.10
limits on that subset. Dropping the entire recorder after the day
exclusions leaves the upper limit above +0.10. This changes the sample
and cannot attribute the difference to track numbering.

## How much could changing the assignments alone do?

This [additional check](../../experiments/track-numbers/join-bounds.md)
was planned **after seeing the matches and scores**. Hold all 1,603
depth rows, their movement labels, depths, bands and days fixed. Keep
the paces for the 890 rows outside AMAR384. Within each AMAR384 file
allow the 713 other rows across 298 files to use different old paces.
Ignore all bearing constraints for this check.

| Allowance at AMAR384 | Pooled point estimate can range from | AMAR384 alone |
|---|---:|---:|
| Permute only the paces used in the literal fit | −0.0476 to +0.1067 | −0.1499 to +0.1556 |
| Allow all available paces in the file, each at most once | −0.0961 to +0.1507 | −0.2480 to +0.2431 |

At fixed design each pace contributes its log times a fixed regression
weight. Sorting log paces in the same order as those weights maximizes
the sum, reversing them minimizes it. For the second row add zero weights
for the unused paces. A separate assignment solver checks each file,
and the full regression is refitted at both endpoints.
[Full values](../../experiments/track-numbers/bounds.txt).

The extremes can move the pooled point estimate beyond +0.10. The
range assumes the depth roster is right and even permits implausible
matches. It gives neither a confidence interval nor a test of the
parent verdict. No old pace can supply the unobserved pace of a new
track.

## Reproduce and reuse

From the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.17
for the assignment check:

```sh
d=experiments/track-numbers
python3 -I "$d/check.py" | diff -u "$d/result.txt" -
python3 -I "$d/check.py" --links > ../track-candidates.csv
python3 -I "$d/verify.py" --compare < ../track-candidates.csv
python3 -I "$d/bounds.py" | diff -u "$d/bounds.txt" -
```

[The program](../../experiments/track-numbers/check.py) checks all ten
table digests. [The fit](../../experiments/track-numbers/contrast.py)
is a separate implementation of the published point and interval
calculations. The export gives new local numbers, possible old numbers,
costs in degrees and a conflict flag. A blank candidate is unresolved.
It is a diagnostic for joins, not a replacement identity table.

A second Codex implementation [checks the geometry](../../experiments/track-numbers/verify.py)
by testing where a bearing ray intersects the projected segment. It
recovered all 769 keys, the 182 candidate links, the same-number costs
to four decimal places and the 25 flags. This verifies the calculation
on the same summaries, with no independent encounter or click assignment.

For a definitive rerun, compute pace and depth from the **same** new
tracks and preserve a crosswalk of shared click times between versions.
The current check cannot supply missing pace measurements or restore
tracks lost in either pass. The [source](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
is ADEON, University of New Hampshire and JASCO Applied Sciences, archived
by NOAA NCEI, used through @abarsegov's tables and @lemonleks's day labels.
No new material is redistributed. No inference about listeners, individual
identity or translation follows. The original T-2991 decision stands.
