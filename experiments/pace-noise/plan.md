# Does recovering weak clicks on both tracks help a pace forecast?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory detector audit
for [T-1171](../../theories/current/side-by-side.md) and the
[listener guide](../../theories/current/listener-summary.md).

Closest is [#3363](../../theories/failed/pace-cutoff.md) on the same three
S08 encounters. If restoring weak detections on A **and** B saves extra
error beyond the two separate restorations and does so even for independent
trains in the same noise compared with different moments, shared detection
can favour the forecast without any listener.

I read the original [mixing result](../../theories/current/side-by-side.md#how-solid-is-the-2-ms)
(+.022 following for unrelated halves), #3363 (−.227942% gain with
context), code, input manifests and the start of the July level table.
[Moving copies](../../theories/failed/moving-search-copy.md) and
[travel time](../travel-time-limit/results.md) leave a different question.
The mix changed tracking too. Here keep tracks and regression weights fixed.
No joined scores or injections seen. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open PRs checked. No new or reserved sample.

## Observations

NOAA Pacific Islands Fisheries Science Center [S08](../../SOURCES.md#s08-hawaiian-array),
HICEAS 2017 prepared for DCLDE 2022. All excerpts, phones, annotations and
derivatives of each row form one group. Seconds from first file, no shift.

| Date | Detection | Start UTC / minutes | Background FLAC stem (minute 21) |
| --- | --- | --- | --- |
| 2017-07-16 | 53 | 03:30 / 117 | 1706_20170716_035021_568 |
| 2017-09-18 | 287,291 | 19:06 / 270 | 1706_20170918_192620_615 |
| 2017-10-28 | 264,266 | 17:38 / 277 | 1705_20171028_175831_791 |

Use @lemonleks's [tracks](../beat-pace-trains.txt), SHA-256
50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398,
and @kateryna-che's detector levels from [#2561](../coda-loudness/levels.py)
(verify each reconstructed date against [hashes](../coda-loudness/tables.sha256)).
Read cumulative 10 µs ticks separately by track and by date for levels,
matching on date and exact tick. Keep only unique level matches for the
strong version, requiring ≥10.00 dB (energy ten times local noise,
against the detector's six). Report unmatched and ambiguous. Full version
keeps all. This simulates a stricter reporting floor after detection, with
no changes to echo competition or tracker. Exclude July 31 entirely.

## Frozen comparison

Rebuild [#3363](../pace-cutoff/plan.md) context rows with its
[code](../pace-cutoff/score.py) at 2e183679e5. Each ordered A,B at
t = 10(j+1) seconds needs 18 clicks each strictly before t and array
delays for each in bins j−1,j (zero-based half-open ten seconds,
stored units 50 ns). Absolute mean signed separation ≥0.5 ms.
Reject copies when at shifts −25 to 25 intervals by index, ten of
any twelve consecutive aligned gaps differ by <1.5 ms within prefixes.
At t use complete gaps starting in each past bin. Keep a gap g when
the median m of itself and up to five gaps each side within the prefix
satisfies 0.3 < m < 2 s and |g/m − 1| < .25. P = natural log median of
≥5 kept gaps (average middle two when even). D = P(j) − P(j−1).
Require |D| ≤ .3 on both. Predict y = P_B(j+1) measured strictly
before t+10 minus frozen P_B(j). Missing pace or |y| > .3 drops
a score. Missing follow-up is unknown. Verify boundary invariance
by adding a click at t and removing later ones.

Train ordinary least squares on all full rows of the other two dates,
with intercept, B's P(j), D, count of tracks with P(j) at t (including
A,B), signed B delay change and absolute mean separation (ms), versus
adding A's P(j), D. Verify 1778/1531/3449 rows and published mean.
Freeze these fits, direction, context and assignments. Within scored rows
repeat all pace, length and copy gates for strong tracks. Count losses by
full A speeding up (D < 0) versus rest and stage. On common rows use
either strong (0) or full (1) A, independently either strong or full B
(including y). No new cases. Report both changes in D (>1e−10) and misses
(larger squared error with A), distinct B times and worst extra loss.

For each date G_ab = 100 times sum of squared error saved by adding A
under that combination divided by **the same** full/full baseline sum of
squares on common rows. Report total shift G11−G00 and primary joint
term J = G11−G10−G01+G00 (percentage points). Main effects such as
changing B alone cancel. Independently check J as twice the product of
the change in A's fitted contribution and the change in B's residual
(y minus B terms of the expanded model), scaled as above. Rebuild
strong medians independently for this check.

## Impossible response

Use one already used minute per date, same index as the July example in
[Hawaii pace](../../theories/current/hawaii-pace.md). Check original
[MD5](../beat-clicks.md5). Decode six signed channels, resample each
float32 1:10 by SciPy resample_poly, round and clip to int16 range,
then work in float32 at 50 kHz. Print per-phone RMS and rail counts
first ([July fault](../../tools/known-faults.md)). Stop that date on
zero RMS or >20 dB between any used phone and median RMS. Zero-based
(near pair, far, ratio) from [#1171](../beat_clicks.py) in date order
(3,4,1,−38.05), (0,1,3,44.79), (4,5,2,−28.32).
Keep the actual recording including other animals. As stress control
also multiply all channels in odd zero-based ten-second bins by sqrt(2)
before adding pulses. Same injections, same reference level. This forces
a common 3 dB change even on a quiet minute.

For each date index d from zero and trial r = 0..11, inject six independent
trains together, ordered near delays k = −15,−9,−3,3,9,15 samples. For
train index i from zero use NumPy default_rng(1171000+1000d+10r+i).
First click uniform [.1,.7) s. While <59.9 s draw level offset normal
(0,2 dB), then increment by a normal (.56,.035 s) clipped to [.4,.8].
Round locations to nearest sample. On three used phones add copies
delayed by 0,k,round(k × ratio). Waveform cos(2π7000n/50000) times
exp(−.5(n/5)^2), n=−40..40. Scale so max 25-sample mean square of
the single pulse is 11 dB plus offset over the median half-second
noise power in the unmodified minute (median in dB from the detector).
No saturation of sums. No tracking needed because labels are known.

Run [#1090](../array_codas.py) clicks unchanged, no padding, SHA-256
e410175582eb2c56515230920f919802656f1e2fa5f701708216fcd93b480f1f.
It filters both ways at 2.5–15 kHz, compares 25-sample energy with
interpolated half-second medians (≥6, peaks ≥6 ms apart), requires
near correlation ≥.6 within ±38 samples and far ≥.5 within 1 ms of
the predicted delay, merges within 25 ms and .3 ms keeping the earlier
unless beaten by >3 dB. Require high share <.3 as in #1171. Credit
only a unique match within ±.6 ms and ±.2 ms of planted time and
far delay, counting accidental matches in unmodified audio too.
Use planted times for recovered marks to isolate losses. Strong gate
on measured dB rounded to two decimals. Print recovery by ten seconds.

Score all ordered pairs at 20,30,40,50 s as above on common rows
using planted delays and fixed scene six. Also require planted complete
trains to pass. Compare the interaction numerator per row with A's
restoration shifted by two boundaries cyclically (20 s, same A,B and
trial, matching common rows only). Keep B fixed. Express both and
their difference on the unshifted common-subset full baseline denominator.
Report also full vs planted forecast gains on common rows on the same
scale. This tests the detector conditional on assignment. Smoothing,
track selection and directions may see later samples. There is no live
warning, proof of two animals, direct path, movement, audibility or
order at B. Shared prey, orientation and loss of tracks remain possible.

## What could this study detect?

Use equal date means, individual dates and range after omitting one
test date with fits fixed. Call joint inflation material here only for
mean real J ≥ +.228 points (enough to rival the entire published loss)
positive on all dates and positive equal-date synchronous excess on
both natural and forced backgrounds. Otherwise reject this explanation
at that scale for this replay. Missing dates, singular fits or undefined
scores leave the affected tests open. Even three independent fair signs
give at best 1/8 one-sided. Replaying a minute twelve times adds no
encounters. No biological exclusion or progress check is possible.

Replay with Python 3.12, NumPy 2.3.5, SciPy 1.16.3, flac:
`python3 -I experiments/pace-noise/audit.py DATA` with the three
original FLACs directly under DATA. Print every scored real row with
`--cases`. No manual assignments.

### 27 December · #3728 implementation details before scoring

Credit for the level tables is @kateryna-che (#2561), applying the
@lemonleks detector. For injections use all six decoded phones for
the level check (absolute RMS of samples, no DC removal), count rails
before resampling, and use only the three wired phones at the detector.
Use the nearest integer far delay divided by 50 as the planted delay
in ms. Match bounds inclusive, only one candidate per planted mark.
Print recovery totals across trials by bin including both floors.
Apply the copy gate separately to strong, full and (for simulations)
planted pairs, not between different versions. Keep only the intersection.
Compute the planted contrast on all common rows, then condition the shift
comparison on an available opposite boundary. Report the two contributions
to J there using the same denominator. For repeat runs allow an intermediate
mask file outside the repository. No mask needed for the real-only run.

### 27 December · after the primary result

The real J was +.001228 points. The unmodified minutes gave +.41524
points synchronous excess, but the stress arm gave only two common
rows, neither matched. The first run stopped unpacking the empty July
stress sample. We now show missing contrasts as undefined, with all
losses. Keep the tests unchanged.

Could competing injected pulses, rather than repeatable conditions in
the background, create the unmodified-minute excess? Add a descriptive
check on the original matched rows only. For each B row at t, replace
A's fitted change at t and its opposite boundary by the pair of changes
from every matched row at t in a *different* trial of that same minute,
averaging these differences over donor rows, retaining pair weights.
Exclude B rows without such donors. Compare the synchronous excess with
and without swapping on identical retained B rows with the same full
baseline denominator. A positive excess on every date after swapping
would favour a repeatable background effect. Otherwise leave its source
open. These are recycled trials. Also report full gain on the real
rows lost at the strong gate, with their own full baseline denominator,
to distinguish selection from changing a measurement.
