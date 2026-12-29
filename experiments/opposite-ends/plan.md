# Does shared depth on opposite courses survive a check at both track ends?

28 December 2026 UTC · @rocketmandrey with Codex · local audit.
[Opposite ways, T-2158](../../discoveries/opposite-ways.md) by
@abarsegov reports +0.55 on the two test seasons and
[+0.54 on three corrected seasons](../lander-moved/scores/after/opposite-ways-three-seasons.txt).
A single animal might turn and be heard again. [#3784](https://github.com/DenisSergeevitch/whales2human/pull/3784)
and [T-3834](../two-ends/README.md) address this in T-2097.
Their scores pool directions. The closest
[older table check](../two-ends/hour_tables.py) adds room for a
whole recording. Here we ask about opposite courses specifically.
LOG and open PR searches on T-2158, T-3834, two-ends and opposite
ways gave no matching analysis. All seasons were studied before.
No new population, forecast or test of response to sound.

## Input and target

Use the [pinned tables](inputs.sha256) at 18d1cf73b2, from
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences, tracks and
summaries by @abarsegov. No raw sound. Retain [T-2158's rule](../moves-together/company.py)
and day weights. Check the uncorrected test set before using the
range-corrected test (2017–18 and 2019–20) followed by the
tilt-corrected development set (2018–19). Use every row in those
two files, as in [the rescore](../lander-moved/rescore.sh). No
re-estimation of the published standardized course or depth fields.

Take each pair once, higher row index i, lower j, same station,
absolute difference of stored file hours ≤1.5, circular bearing
separation ≥15°, excluding j in i's not_with for the same recording.
Both stored depths and both courses finite, absolute course >0.5 for
both. Require absolute cosine of bearing difference >0.5 and product
of courses times cosine <0. Likeness per pair is the product of
the two standardized depths. The old [review screen](../moves-together/review.py)
requires distance from file-summary polar positions ≥7200 times
max(absolute file-hour difference, 1/3) metres. This differs from
the **other** withdrawn check comparing middle positions over the
silent gap. Neither compares the end to the next start.

First reproduce 512 opposite test pairs, 51 old far pairs, +1.37
on the latter and 10 old far without the two heavy dates, and
977 opposite pairs, +0.54 on all corrected seasons, 99 old far.
Use the original station-day of i with these checks. Stop on mismatch.

## Identifying tracks across tables before comparing depths

The end table filters for a hunting depth and has no within-recording
track ID. The [company table](../moves-together/hour.py) filters
regular click trains. Do not assume the same row number or equate
all tracks of one file. Check the 4,399 records in
[ends](../two-ends/ends.csv.gz) and [more](../two-ends/more.csv.gz)
agree in deployment, timestamp, first and last by row.
Join on station plus the three-digit AMAR number and UTC file
timestamp. Require circular bearing difference ≤5° (all clicks
versus those with a measured echo). Check also the same sideways
speed measured in m/s and in station units. Estimate a conversion
factor per T-2158 table and station without depth, from unique
one-to-one bearing matches with absolute course >0.5, as median
of speed/course over finite positive ratios. Require ≥10 anchors.
Accept a link only if speed agrees to 0.002 m/s with factor times
course and the combined match is unique in both directions.
Calibrate on all rows with finite courses, before forming pairs.
Show missing links. A missing or ambiguous track is unknown.
As a linkage check repeat the primary count with the additional
requirement of unique bearing match both ways. No tuning to depth.

## Which pairs pass

Use [again.py, sure](../two-ends/again.py) directly as a rule,
without requiring the old screen. Two rows of one deployment, B's
first click 60 to under 2700 s after A's last, absolute UTC file
time plus first or last. This includes successive tracks in one
file but excludes simultaneous ones. Distance from A's (x1,y1)
to B's (x0,y0) must strictly exceed

    2.5 / (1 − 2.5/1500) × (fileB + till0B − fileA − from1A + 1) + margin

in metres. At the larger **ends-table** range, bands with lower
limits 0,2000,2500,3000,3500 m give margins 300,300,400,400,650 m
for ble384 and ble705, and 300,450,1100,1650,2000 for the other
T-3834 instruments. Keep ble705 in its T-3834 margin group even
though its company rows belong to the later test season. Validate
2,302 and 1,437 pairs before the direction screen. Report intersection
with the old far set. Do not add other same-recording pairs to rescue
this test. Show their separate published screen. No passage proves
two identities. Report the [harder bearing check](../two-ends/broken.py)
separately on linked eligible gaps, replacing Euclidean distance
with 0.7 times the smaller endpoint radius times the sine of the
smaller endpoint angle capped at 90°, and margin with 100 m.

Guard against the linkage itself creating a result. On the native
T-3834 rows, use their sure pairs, bearings, and [sideways
normalization](../two-ends/more.py) (divide by deployment RMS where
at least 20 speeds are finite). Apply the same 15°, cosine, course
and sign limits. Use [plain depth](../depth-ahead/whales.py)
per deployment, residual of depth on constant, range in km, its
square, cosine and sine of bearing, divided by population SD.
This comparison needs no cross-table match and covers a different
roster. Use the same day estimator. Report separately.

## Decision

For every selected subset, mean pair product on each station-day
weighted by square root of its own pair count. Use i's station-day
for the T-2158 reproduction and the later track's file date for
native rows. Resample whole contributing UTC dates jointly across
stations, preserving all weights. 10,000 draws of D dates from D
with replacement, sorted dates, fresh NumPy default_rng(21583834)
per row, 2.5 and 97.5 percentiles. Report pairs, dates, omission of
each date and a date table. Repeat without **any** pair touching
10 or 11 September 2018 in either file. Report dates crossed and
repeat the primary row dropping midnight crossings if any. The
published depth standardization stays fixed as the tables supply it.

Both intervals (all and without September 10–11) on T-2158 opposite
pairs passing the new rule must lie above zero to keep the leading
wording with an identification footnote. Otherwise suggest softer
wording about tracks and uncertainty over repeat whales, including
if a subset is empty or has fewer than two dates. Other checks
do not vote. These are exploratory intervals on reused data. No
power claim, individual identity, causation or new field result.

### Implementation note before the endpoint depth comparison, 28 December

The first baseline check stopped at 511 rather than 512 old pairs.
Indices 2222 and 2211 (zero-based) have bearings −151.24 and
88.76. Converting their difference to 120° before taking its cosine
gave −0.4999999999999998. The parent takes NumPy cosine of the raw
−240° difference (−0.5000000000000004), passing its strict limit.
Use the parent's evaluation order exactly including that pair, also
for the independent roster. No changed threshold. Report how many
corrected pairs differ under the first reading.
