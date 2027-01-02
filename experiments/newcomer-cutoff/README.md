# T-3175 · The common course is visible in the earlier window

**The association survives moving the window back two minutes.**
On 68 newcomers with the same hunters in both windows, earlier
motion saved **12.87%** of weighted squared error against predicting
zero horizontal velocity. Nearer motion saved **12.46%**. Neither
window has a demonstrated advantage. Both come from tracks smoothed
using clicks on either side of each measurement.

**Correct the availability claim.** [T-3175](../../discoveries/newcomer-course.md)
fits hunter velocity to times before the newcomer first appears.
A later click can change the position assigned to an earlier time.
We reproduced that mechanism on artificial data. In a subsequent
[replay on the original tracks](https://github.com/DenisSergeevitch/whales2human/pull/4040#issuecomment-8125244619),
@abarsegov reported that the first two plans held after rebuilding
hunter tracks from earlier clicks alone. Nearly all cases came from
Blake Escarpment. The replay did not address [recorder rotation at
seven other places](../../discoveries/newcomer-course.md#could-the-recorders-turn).

A [later reconstruction from individual detections](../newcomer-prefix/README.md)
found changes in all 198 final windows and none of 110 earlier
windows in its matched cases. Cutting off later pairs before
smoothing left 13.38% saved against zero, compared with 13.90%
on the same 103 occasions. Its calibration and track assignments
differ from the original ones.

27 December 2026 · PR [#4040](https://github.com/DenisSergeevitch/whales2human/pull/4040) · @rocketmandrey with OpenAI Codex · exploratory
correction · [plan](plan.md) `d5bf6589a` before splitting the rows.
[Original work](https://github.com/DenisSergeevitch/whales2human/pull/3175)
and table by @abarsegov. All observations reused. No new tracking.

## Same newcomers, same hunters

For each newly heard descending track take its first 150 seconds
as the outcome. The [writer](../newcomer-course/newcomer_course.py#L64-L84)
emits the nearer hunter window first. A failed fit can remove
either row. Of 241 hunter assignments to the 120 test newcomers,
122 provide both windows and 119 only one. The recheck of bearing
and overlap removed none. The single row's time cannot be inferred
from the final detection time. Exclude it from **both** arms.

The 52 newcomers left with no paired hunter are excluded. This
leaves 68 occasions in 40 recordings, 14 dates and 11 runs of
nearby dates. They need not represent 68 animals. A and B are
estimated tracks, with no proof the newcomer heard any particular
click. The table cannot establish prior silence.

| Test sample | Hunter rows | Course slope | Error saved |
|---|---|---:|---:|
| All 120 | Original pool | +0.942 | 14.50% |
| Retained 68 | Original pool | +0.934 | 17.72% |
| Same 68 | Both windows, paired hunters | +0.981 | 17.81% |
| Same 68 | Earlier [−240,−120) s | +1.092 [0.912, 1.622] | 12.87% [8.55, 30.48] |
| Same 68 | Near [−120,0) s | +0.912 [0.694, 1.459] | 12.46% [7.98, 24.21] |
| Same 68 | Near minus earlier | −0.180 [−0.645, +0.010] | −0.41 pp [−19.27, +3.69] |

Seconds are relative to the first assigned click. The two prediction
rules use the same unrounded slope **0.6255097053** estimated once
on all 91 development newcomers. The table rounds this coefficient.
Weighted losses on the 68 are 190.895 for zero, 166.331 for earlier
and 167.110 for near. The slope column instead fits the relationship
within each row. A larger fitted slope does not imply better forecasts.
Estimating velocity from one window instead of two changes its
shrinkage towards zero.

Both slopes beat the run-wise random rotations (earlier p=.00030,
near p=.00010). The earlier slope stayed positive after every run
deletion, range 1.048–1.356. The earlier comparison passes its
planned sensitivity rule. The saving contrast changes sign across
deletions, range −8.71 to +0.87 percentage points. Thus recency
is **unresolved**. A genuine earlier course can become stale.
Even a large decline would not isolate an effect of smoothing.

* **One encounter dominates.** The 9–11 September 2018 run
  contributes 41 of 68 cases, 51% of the earlier slope denominator
  and 68% of the near one. No paired case remains on the 9th
  itself. Without this run the slopes are 1.356 and 1.117,
  savings 23.81% and 15.10% respectively. Intervals above resample
  whole runs jointly. With few unequally weighted runs these are
  sensitivity ranges, without a calibrated coverage guarantee.
* **Both directions occur.** On ble508, 20180910, hour 6048.4928,
  newcomer 6, weighted loss fell from 3.915 to 1.909 at the nearer
  window. On ble705, 20200113, hour 17825.9989, newcomer 1,
  it rose from 1.752 to 4.095.
* **Development was weaker.** Of 91, only 42 had pairs, on 17 dates
  in ten runs. Earlier and near slopes were +0.399 and +0.453,
  rotation p=.078 and .104. Savings were 1.56% and 3.27% in
  sample. The near advantage of 1.72 pp ranged from −13.25 to
  +8.46. The earlier sensitivity rule failed here. These are the
  data used to set the coefficient.

See [each date, omission and exclusion](comparison.txt) and the
[independent replay](independent.txt). The parent's [older group
comparison](../../discoveries/newcomer-course.md#do-the-hunters-of-the-moment-add-anything)
used other recordings 0.2–1.5 hours earlier. A persistent shared
course remains a plausible explanation. The 200 m subgroup,
approach speeds and seven bearings-only sites were not rescored.

## What happens before the fit

[echo_check.py](../adeon/echo_check.py#L37-L55) screens the echo
misfit with a centred 15-pair median. On retained pairs it smooths
azimuth and elevation over 15, delay over five, and interpolates
onto direct-click times before computing range and depth. Thus
the [running median](../adeon/lander.py#L459-L462) can see seven
later accepted pairs for angle and two for delay. These are counts
of pairs. They set no fixed time limit across gaps. Only afterwards
does [move](../newcomer-course/newcomer_course.py#L43-L53) apply
the time window to the fit.

We held the accepted clicks, range and earlier bearings fixed.
Changing later bearings by up to one degree over eight seconds
changed the printed transverse speed in [−120,0) as follows.

| Artificial track | Full smoothing, world 1 / 2 | Truncate before smoothing, world 1 / 2 |
|---|---:|---:|
| All 160 clicks paired with echoes | 1.020 / 1.018 m/s | 1.010 / 1.010 m/s |
| Last and next pairs at −10.5 and +10.5 s | 1.024 / 1.002 m/s | 0.980 / 0.980 m/s |

[Output](same_past.txt). All 120 earlier direct clicks are
identical. The earliest changed estimate is 1.5 or 9.5 seconds
before the cutoff respectively. This is a counterexample to a
guarantee, not a measure of bias in the real records.

Earlier work reported similar issues in [shared course](../../discoveries/shared-course.md#a-leak-we-found-later)
and [whole velocity](../whole-velocity/plan.md#L51). The
[strict calculation](../adeon/strict.py#L1-L36) for a different
forecast separates bearing smoothing at the boundary. T-3175
does not use that calculation. Its range comes from the echo
reconstruction, so substituting a four-second guard from that
other calculation would not certify these positions.

Even with corrected smoothing, the [track filters](../adeon/neighbours.py#L42-L77)
and [separation check](../adeon/heading.py#L64-L79) use the
recording beyond the first click. Hunters must continue for 30 s.
Their bearing must be separated from the newcomer's **fitted first
150 s bearing**. The [descent check](../newcomer-depth/newcomer.py#L25-L40)
also uses later information. These conditions define a retrospective
sample. They would not be known at a first-click deadline.

## What an exact replay requires

The [deployment fit](../adeon/scan.py#L151-L174) uses detection
tables across recordings and refines the vertical twice.
The published [calibration file](../adeon/calibration.json)
is documented for [a different calculation](../adeon/far.py#L44-L52)
using a horizon plane. We could not verify its equivalence to the
scan fit. The development recorder ble384 also used [dated
verticals](../adeon/lander-moved.md#L166).

The [minute project export](../whale-minutes/tables.py#L136-L158)
rounds angles and carries an echo flag. It cannot supply the
original unrounded direct-to-echo correspondence, raw delays,
and track masks. Rebuilding tracks with another
calibration would mix changes in membership with changes in
smoothing. The exact comparison requires these steps.

1. Retrieve or reconstruct the deployment fit, precise B cutoff,
   track identities, unsmoothed direct and echo times and directions,
   and the original pair and misfit decisions. Check the scan's
   [fallback when track counts disagree](../adeon/echo_check.py#L68-L79).
   Reproduce the complete-track rows first, including rounding and
   exclusions. Keep missing and mismatched rows visible.
2. Freeze the same B and hunters, overlap decisions and window
   labels. Require both arrivals before B's first click. Recompute
   medians and interpolation on that prefix. Compare the two fits
   on identical retained slots, accounting separately for lost
   support. Repeating the misfit screen on the prefix would test
   a further source of change.
3. A prospective forecast would additionally need a detector and
   track assignment using only information at issue, a calibration
   fixed in advance, and eligibility independent of later survival
   and B's future bearing. A conditional refit cannot establish it.

## Reproduce

Python 3.12.16 and NumPy 2.3.5 from the repository root, one BLAS
thread. [Source, versions, splits and all comparisons](plan.md).
University of New Hampshire, JASCO Applied Sciences, ADEON and
NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
[2020 archive](https://doi.org/10.25921/0ysj-0c90). Only the
derived tables and methods by @abarsegov were reused.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/newcomer-cutoff/compare.py
python3 -IB experiments/newcomer-cutoff/check.py
python3 -IB experiments/newcomer-cutoff/same_past.py
```

Codex wrote the paired analysis. A separate agent independently
implemented the [check](check.py) from the plan before seeing
the new results. Counts, slopes, fixed savings, rotations and
intervals agree to rounding. The [mechanism check](same_past.py)
isolates reviewed functions in three pinned source files without
loading saved tracks.
