# Can two nearby peaks make a minute look active?

27 December 2026 · @Serouce · exploratory measurement audit of
[T-2038](../slow-listeners/plan.md) on reused files

> **Correction after scoring, 27 December 2026.** The
> [original plan](https://github.com/Serouce/whales2human/blob/0db04766fe31437213656eb2a54dbd4d2f6cdc63/experiments/nearby-peaks/plan.md)
> misdescribed the earlier September example below. Deleting either
> tick 3,922,594 or 3,922,724 leaves the grid rise at 5 → 6. It
> erases the **aligned fall**, 6 → 5 becoming 5 → 5. Both the earlier
> check and the [new replay](result.txt) give these counts. Only this
> note was added to the plan. No rule or prediction changed.

Two peaks can turn on a five-second bin. They can also help select
a direction anywhere in the recording, even outside that minute.
[The caller finder groups arrivals. The listener finder counts peaks.](../slow-listeners/slow.py)
Does merging near-coincident arrivals change the one-minute decision?
I expect it to survive the primary merge. I expect fewer active bins
to be lost than under equal thinning because extra peaks may accumulate
in busy bins. I also expect some **strict rise to strict fall or vice
versa**, even keeping the same directions. Score each prediction
separately. A tie fails a directional prediction.

## What was seen

Use all eligible 2022 AMAR511 and 2024 AMAR370 files in
[slow-listeners](../slow-listeners/) and the corresponding
[released peaks](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes).
One overlapping set, including partial UTC dates, 2 May–16 December
2022 (111 dates) and 16 May–11 December 2024 (71). No training,
holdout or 2023 development data. [Verify](inputs.sha256) binary
inputs as is and text with LF at revision
`661bdf2cf7a6462cbe9f6e5d266671402e7c2ed9`.

Known are the [printed answer](../slow-listeners/test.txt)
(1,047 cases, −1.0 percentage point), [selection](../slow-silence-selection/marks.md),
[grid](https://github.com/DenisSergeevitch/whales2human/pull/3831)
and [rounding](https://github.com/DenisSergeevitch/whales2human/pull/3850)
audits (strict replay 1,038, −1.084 points), and six selected recordings.
An earlier exploratory check on these files moved the bin grid to the
printed beginning. Depending on rounding choices 7–13 cases reversed
sign, seven under every choice. On 1 September 2022 at 10:01:10 UTC,
−122°, deleting either peak of a 130-sample pair erased the grid rise.
We know this example. Report it even if the new rule misses it.
Preflight found 45,278 candidate links in 470 files, with shared
endpoints, before computing a merged score.

## Lock the comparison

Follow [slow.py](../slow-listeners/slow.py). At file end use the printed
slow bouts as A and usual-click directions as B. Sort begins per file.
Take every begin t at least 60 s from either end and over 90 s after
the previous begin, including an ineligible previous one. The first
has no gap test. Use printed recording seconds. Zero clock offset.
Set i = round(t/5), ties to even. Bin j covers [5j,5j+5) seconds.
With ≥2 peaks it is active. Count active bins in i−12 through i−1
before and i through i+11 after. Sum after minus before into D over
N start–direction pairs. Score 100 D/(12 N) percentage points,
undefined at zero pairs. Read base-36 counts in printed listener
rows for the original score. Keep starts without listeners in the
coverage ledger. Each selection is shared across all starts in a file.

Join on UTC file start. Follow the
[calibration](https://github.com/Serouce/whales2human/blob/3cf6923c9e8d959ad4b15b9384b101d49540a01a/experiments/listener-grid/calibration.py)
and [release](../whale-minutes/tables.py). In binary32 require loud
> 11.8 and alike > 0.4. As in [lander.py](../adeon/lander.py) use
vertices (1,1,1), (1,−1,−1), (−1,1,−1), (−1,−1,1) times 0.589/(2√2).
Subtract vertex 3 from 2,4,1 respectively (one-based) and divide
each row by the corresponding x, y, up length in metres from
[recorders.csv](../whale-minutes/recorders.csv) to get R. Neither
array moved or swapped. For stored row v = (x,y,up) compute
w = v solve(Rᵀ,Tᵀ) in double precision using T and vertical u
in [array.json](../slow-listeners/array.json). Keep |‖w‖−1| < 0.12.
Let h = w/‖w‖, a the unit vector along u × (1,0,0) if |u₁| < 0.9,
else u × (0,1,0), and b = u × a. Azimuth = atan2(h·b,h·a) in degrees.
Require circular distance >15° from **every** bout bearing in the
file. No track or echo filters. Use stored seconds promoted to double
for the original gap and bin tests. For merging recover the nearest
16,000 Hz sample and require exact round-trip to binary32 seconds,
unique ticks, identical five-second bins and minimum spacing ≥128
samples. Stop for missing files, failed versions or failed checks.

Count retained peaks strictly within 6° circularly of every integer
centre −180° through 179°. While any count ≥30 choose the largest,
lowest signed centre on ties. Accept if ≥20 consecutive time gaps
in that sector are strictly between 0.25 and 1.6 s. Suppress centres
strictly within 13° of the winner even if it failed. Keep the peaks.

## Merge and repeat

Adapt [@yesetsissenov's separate ADEON detector](../adeon_coupling_second.py#L113-L125).
Use its grouping convention on our screened rows, with their own
times, directions and levels. Visit in time order, skipping removed
rows. Group the live row with all still live later rows **under 400
samples** (25 ms) from it with h·h′ > cos(8°) in 3D. Keep only the
earliest within 6 dB inclusive of the loudest in that group (nearest
integer tenths of a dB). A later survivor gets its own turn. No
retiming, averaging or refitting callers. The original picker already
suppresses peaks under 8 ms apart.

Primary comparison is strict unmerged versus this merge followed by
**whole-file reselection**. Also rescore at frozen unmerged centres.
Separate lost, new and identical centres. Never score a lost centre
as silence in the reselection. Count opposite signs only for identical
centres and starts. As sensitivity repeat for every integer exclusive
cut from 128 through 400 samples, also keeping the first, last or
loudest (earliest tie) instead. Report extremes as a scan, no choice
of best cut. For the known timing issue repeat the strict and primary
comparisons with all 24 bins anchored at the printed t (decimal
hundredths, same half-open rule), matching exact centres.

For a one-peak counterexample try deleting either endpoint of **each**
eligible 25 ms link alone, rerunning selection. Count distinct
removable peaks, any change of roster and any strict reversal at an
unchanged centre. Check for effects from outside all scored minutes
of a file. Report the earliest example by UTC stamp then removed time
for each observed mechanism. If none, this test rules out only one
deletion.

## How much can grouping alone change?

At frozen strict centres make an undirected edge for every eligible
pair at 25 ms, including nonconsecutive rows. Allow **any nonempty
subset** retained per connected component, including singletons.
This covers selective merging and different survivors, and allows
unrealistic long chains. Charge one per removed row. Share choices
across starts, sectors and bin edges. Find attainable minimum and
maximum D and the fewest deletions for positive pooled D and for
opposite signs per case, or certify impossibility. A way to do this
is to combine components touching the same scored bins, storing
minimum cost for each joint count vector capped at two. Bins used by
several starts count for each. Check on small exhaustive cases and
replay witnesses. Abstain from exact claims if unresolved.

## What could this study detect?

Use the [parent four-point rule](../slow-listeners/plan.md) only.
Require ≥300 pairs, ≥12 contributing weeks and the point and whole
95% interval strictly inside ±4 points pooled. Sort weeks with pairs,
week = floor(UTC file date in days since 1970 / 7). Draw k whole
weeks with replacement for k weeks using NumPy
`default_rng(0).integers(0,k,(4000,k))`. Recompute ratios, linear
2.5 and 97.5 percentiles. For frozen bounds one filewise minimum
and one maximum work for **every** draw because N is fixed. Also
report both seasons and leave out the week with most printed pairs
(earliest tie). This measures a decision's sensitivity. No new
absence, receiver, response or replication claim.

Compare primary losses at frozen centres against deleting the same
number of rows uniformly without replacement in each file × centre
× vector of before/after/outside across all starts. This preserves
recorder, date, file noise context and exact thinning on each side.
Use the hypergeometric probability that an active bin retains fewer
than two. Compare summed losses over all scored bin uses, counting
a shared bin on each use. Give a whole-week interval for the paired
difference per pair. Conditioning further on deletions per bin
forces equal losses. As a masking check omit a before/after pair of
bins at equal distance from the grid split if either intersects any
printed [begin,end+0.5 s) in that file. Compare surviving bins at
the same centres. This over-excludes, and does not recover [missed
clicks](../../tools/known-faults.csv), control motion or identify echoes.

## Optional waveform check

Use only the same six previously examined files as #3850,
20220825T220110Z, 20220927T160110Z, 20221011T200110Z,
20221017T062110Z, 20240812T012124Z and 20240812T110124Z.
Verify [hashes](../slow-listeners/sha256.csv) and four channels at
16 kHz. For every strict 25 ms edge (A,B) compare A with B and
with the nearest later C at 0.25–1.6 s inclusive from A, within the
same strict 8° of A and within 3 dB inclusive of B. Skip missing
matches and incomplete clips. Use first differences of raw samples,
48 differences centred at each detector tick (start tick−24).
Demean per channel and concatenate the four channels. Maximize the
absolute normalized dot product over a common integer shift −8…8
of the second clip. Skip zero norms. Expect higher median paired
similarity difference on each available date. Count ties and
failures. Reuse of controls is allowed. Shared source, reverberation
and noise all remain possible. No frequency estimate from these files.

University of New Hampshire and JASCO Applied Sciences (2025),
[AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12),
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Terms unclear,
attribution requested, no warranty. No redistribution. @yesetsissenov
located the archive, @abarsegov developed the detector and original
tables, @lemonleks released the peaks, @ivan-magda checked selection
and @sergey-nechaev contributed the [earlier projection](https://github.com/DenisSergeevitch/whales2human/pull/3151#issuecomment-8082461275).
Codex prepared the plan and will implement and check it. Terra will
independently reconstruct the main comparison.
