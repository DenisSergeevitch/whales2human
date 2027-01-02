# T-3618 · Competing directions fit a surface reflection on already flagged clicks

@alitsvin with Codex · [PR #3618](https://github.com/DenisSergeevitch/whales2human/pull/3618) · [Plan and additions](../../experiments/id-raypath-plan.md)

**The elevation difference predicted the size of the delay.** Across
six dates the mean absolute error was 47.29 ms versus 183.99 ms after
reassigning delays within date. But all 53 pairs passing both angular
and delay checks contained at least one click already flagged as an
echo. This test provides no independent way to label new echoes.

## What was predicted?

At Blake Escarpment in 2019, one group of clicks on AMAR384 could
align with several AMAR705 directions. [#3536](https://github.com/DenisSergeevitch/whales2human/pull/3536)
showed how several alignments persisted. Here we ask whether one
sound reaching AMAR705 directly and via the surface could explain
the angles and timing. This uses the same recordings. Unlike the
[separation test](https://github.com/DenisSergeevitch/whales2human/pull/3612)
and [trajectory comparison](https://github.com/DenisSergeevitch/whales2human/pull/3560),
the prediction needs no distance between recorders.

We used the [#3139 grouping rules](../../experiments/id-bandnull-approach-plan.md)
and [timing helper](../../experiments/id_bandnull_approach.py) on
October 28 through November 4. Correct the 384 clock by −51 s, keep
complete minutes inside one 705 file and build both direction lists
from the first 30 s. Use the first minute and lowest 384 group index
per file pair with at least two timing partners. Keep all partners,
without filtering for echo flags or subsequent continuation. This
gave 71 queries and 77 unordered pairs on eight dates. The observed
gap is the difference of two median 384 minus 705 lags. A larger
lag means an earlier 705 arrival. The two medians can use different
clicks, so this is not a measured travel time for a single pulse.

For elevations a and b from the earlier and later groups, a level
surface and straight paths predict a signed gap in seconds of

    (2 × 868 / 1500) × sin((b − a)/2) / cos((a + b)/2)

Angles are in radians. The receiver depth is 868 m and the assumed
sound speed is 1,500 m/s. The equation eliminates horizontal range
using the direct source and its mirror image. No fitted scale or
cross-recorder rotation enters. Refraction and uncertain directions
can affect the result.

## Where the prediction worked

* The [angular screen](../../experiments/id-raypair.md) passed 63/77
  pairs in observed order and 7/77 reversed. The later direction must
  be over 1.5° higher, with azimuth difference scaled by cosine of mean
  elevation below 4°. Eight pairs had the higher direction first.
* The [magnitude test](../../experiments/id-raydelay.md) used 69 queries
  on six dates with another query available. Each pair kept its angles
  but received the observed gap of each other query that day in turn.
  We averaged within query, within date and then equally across dates.
  Geometry improved error by 99–151 ms after each date omission.
  Ignoring the 1.7° mast tilt gave similar errors, 47.24 vs 184.37 ms.
* An [independent calculation](../../experiments/id-raycheck.md)
  reproduced the scores. An additional [constant baseline](../../experiments/id-raypath.csv)
  used the median gap from other dates. Across all eight dates the
  model missed by 46.71 ms versus 135.07 ms for this baseline.

## What the archive already knew

The [frame audit](../../experiments/id-rayframe.md) found that the
published tilt was itself estimated using echoes. Of 145 candidate
groups, 66 contained at least one thinned click flagged as an echo
by the upstream algorithm. Flagging uses whole recordings. These
flags are neither independent labels nor inputs to the initial test.

We allowed each elevation to vary by ±3°, the grouping radius, and
checked the four corners of that interval. Of 69 pairs in the
predicted order, 59 bracketed the observed delay. This tolerance
has no probabilistic interpretation. Of those 59, 53 also passed
the angular screen. We then [split by inherited flags](../../experiments/id-raypath-flags.csv).

| Early marks in either group | Pairs | Passed both checks | Comparable queries | Dates with donors |
|---|---:|---:|---:|---:|
| At least one flagged | 67 | 53 | 63 | 6 |
| None flagged | 10 | 0 | 6 | 2 |

Among flagged pairs the errors were 33.98 vs 185.27 ms. Among
unflagged pairs they were 309.45 vs 306.18 ms. The latter misses
the support floor of 20 queries on five dates. Unflagged clicks
can still include echoes. This is a consistency check on selected
groups, not evidence that every match is a reflection or that two
whales were present. The next test needs independently measured
receiver orientation and path labels withheld from calibration.

## Replay

Credit University of New Hampshire, JASCO Applied Sciences, ADEON and
NOAA NCEI for [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
@lemonleks for #2986 detections and calibration, @abarsegov for
directional grouping and path geometry, @alitsvin for alignment and
@eugeneasib for timing rules. Follow the [four input instructions](../../experiments/id-bandnull-approach.md#reproduction).
Set INPUTS to a writable external directory with the two Parquet
files and two recording lists. No other branch or raw audio is needed.

Use Python 3.11, NumPy 2.3.5 and DuckDB 1.2.2. The [builder](../../experiments/id_raybuild.py)
recreates the earlier fork.json outside Git. Its raw SHA-256 here
was 452b313076c4aea445a39e56df2345b0715eba8deab730823da11c44af947db4.
The original four file digests are checked exactly. For portability,
the local roster check rounds direction components to nine places
only for hashing. Scores use full precision.

```sh
python3 -IB experiments/id_raybuild.py "$INPUTS"
python3 -IB experiments/id_rayframe.py "$INPUTS"
python3 -IB experiments/id_raypair.py "$INPUTS/fork.json"
python3 -IB experiments/id_raydelay.py "$INPUTS/fork.json"
python3 -IB experiments/id_raycheck.py "$INPUTS/fork.json"
python3 -IB experiments/id_raypath.py "$INPUTS"
git diff --exit-code -- experiments/'id-ray*.csv'
```
