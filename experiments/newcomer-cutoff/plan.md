# T-3175 · Do the earlier two minutes carry the common course?

27 December 2026 · @rocketmandrey with OpenAI Codex · exploratory
audit. Freeze before the paired calculation. The published answers,
table schema, source code and earlier [hunter course analysis](../../discoveries/newcomer-course.md#do-the-hunters-of-the-moment-add-anything)
are known. All recordings were used before. No new recordings here.

## What could be wrong

[T-3175](../../discoveries/newcomer-course.md#what-it-does-not-show)
by @abarsegov ([#3175](https://github.com/DenisSergeevitch/whales2human/pull/3175))
reports +0.94 on 120 test newcomers. It says the hunters' velocities
use nothing later than a newcomer's first click. The [movement fit](../newcomer-course/newcomer_course.py#L43-L53)
selects times before the cutoff but takes azimuth and horizontal
range from [echo checking](../adeon/echo_check.py#L37-L55). Centred
medians use up to seven later paired clicks for angles and misfit,
two for delay, and interpolation can bridge longer gaps.
[An earlier correction](../adeon/strict.py) uses separate bearing
windows for another forecast. It cannot certify these ranges.

A is the same set of local hunter tracks in both windows. B is
one newly heard descending track. Predict B's first 150 s of
horizontal velocity using the common course in [−240,−120) or
[−120,0) seconds relative to its first click. We expect the common
course to survive in the earlier window. A smaller early estimate
could reflect an older course, measurement noise or uneven support.
**Neither window is certified free of later clicks.** No score
difference alone proves contamination. The test cannot attribute
listening, identity, target choice, or a response to clicks.
B's own course before detection is unobserved. The older group
direction remains a rival.

## Input and pairing

Use only [whales.csv](../newcomer-course/whales.csv) at `bcb66bea4`
(SHA-256 `64e8500100623e70b4159d69671172af22b68cccdb6cd3f719c33e9e25dbd25f`),
without sorting. Check the [writer](../newcomer-course/newcomer_course.py)
`63b07ea66b3dd5f345d0e5f515b2731eab9ed2bf9a6a63f77845553f6bba0101`.
This is a replay of derived velocities from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO, ADEON and NOAA NCEI,
[2020](https://doi.org/10.25921/0ysj-0c90). Credit @abarsegov for
the tracking, selections, movement table, reference score and
[encounter check](../newcomer-course/encounters.py). Archive terms
remain separate. No audio, pickles or fresh tracking.

Retain the published [cohort](../newcomer-course/plan.md) as
encoded. No new fitting from click times. Parent movement rows
require ≥25 clicks over ≥60 s, fitted range strictly between 100
and 4,000 m and absolute transverse speed ≤4 m/s. Tracks had to
survive the separation screen and overlap for ≥30 s after B's
first click. A window requires ≥12 degrees separation from B's
fitted bearing. Recheck the ≥30 and ≥12 rules on printed values.
Retain the original B descent classification, including future
selection. Count all excluded keys by cause.

Key by deployment, day, hour string and newcomer ID. Require one
leading new row, matching ID, then one or two consecutive hunter
rows for each different local whale ID in the same block. Stop on
reused blocks, malformed roles, discordant heard_on within a track
or >2 rows. The writer loops k=0 then 1, skipping failed windows
individually. A two-row hunter therefore has near first, early
second. A singleton's time is unknown. Never infer its window from
heard_on. For the primary comparison exclude all singletons and
use a hunter only if **both** printed rows pass, excluding B when
none remains. Keep one forecast per B, same hunters on both sides.
Show the original pooled estimate on all cases with all qualifying
rows, then pooled on retained newcomers before and after restricting
hunters, to separate sample changes from splitting windows.

## Fixed partitions, dates and units

Retain the published split. Day labels below are UTC YYYYMMDD.
No duplication of a joint recording into separate encounters.
A newcomer here is an occasion, potentially a repeated animal.

    Development
    ble384 20181125 20181126 20181129 20181218 20190208 20190323
           20190406 20190410 20190411 20190616 20190617 20190826
           20191003 20191004 20191023 20191028 20191030 20191031
           20191101 20191102 20191105
    Test
    ble501 20180214 20180331 20180430
    ble508 20180710 20180909 20180910 20180911 20181004 20181006
    ble705 20200113 20200126 20200315 20200317 20200415 20200503
           20200607 20200609 20200615 20200626 20200703 20200706
    sav509 20190417 20190424 20190611

The other published test deployments sav505, sav510, sav679,
wil379, wil504, wil511 and wil532 have no newcomer rows here.
Group by station (first three letters) and runs of dates with
successive gaps ≤2 calendar days, computed before paired exclusions
within each split. Freeze these units even if intervening dates drop.
Omit empty runs. Report test and development separately, counts by
date, heaviest run, delete each remaining run, and explicitly omit
the joint 9–11 September 2018 run. No claim of independent animals.

## Calculation

In local along/across coordinates form U with rows (cos b,sin b),
(−sin b,cos b) for printed bearing b in degrees. v is the two
printed speeds. Add (0.05+0.1r)^2 and 0.05^2 respectively to the
squared errors, r being printed range in km. If absolute along
speed >4 set that speed to zero and its adjusted error to 9.
W is diagonal with entries 1/(adjusted error squared + 0.40).
For each row A = U' W U and h = U' W v. For each set of hunters
m = (4I + sum A)^{-1} sum h. Use the same 4I prior for a single
window as for the full pooled fit. The T-3175 slope across B rows
is sum(m' h_B) divided by sum(m' A_B m). Report each slope and
near minus early on identical B rows.

Slopes can change merely because shrinkage changes. Also compare
[forecast loss](../newcomer-course/after.py#L80-L93) at the one
unrounded development slope from all pooled ble384 rows. Sum
(v_B − s U_B m)' W_B (v_B − s U_B m) over B. Report percentage
saved against m=0 on exactly those B, plus near minus early in
percentage points. Never re-estimate s after excluding rows. Give
one positive and one negative example of near minus early saving
where available, selecting the most extreme weighted loss changes,
ties by original order. No second vote from the 200 m subset,
other deployments, direction to a hunter or alternative clocks.

For each split draw 10,000 paired bootstrap samples of its nonempty
runs with replacement, number drawn equal to number of runs. Use
NumPy default_rng(3175), integers in sorted run order, reset for
each split. Show linear 2.5 and 97.5 percentiles. These are
sensitivity intervals with few groups. Rotate every m in a run
by one independent uniform angle in [0,2π) per draw, same draws
for near and early, 10,000 replicates with default_rng(0), row-major
draw by sorted run. Recompute both slope terms. Upper tail is
(1 + count ≥ observed)/10001. For any zero denominator report
failure and abstain. Original pooled test must reproduce 120
newcomers, 24 days and slope rounding to +0.94 or stop and audit.

Call the course detectable on the paired test if the earlier slope
is positive with rotation p<.025 as in the parent, positive without
each run, and its fixed forecast beats zero overall. Otherwise
report failure of that sensitivity, with no absence claim. Call
a near advantage resolved only if the paired savings interval lies
entirely above zero with every run deletion positive, symmetrically
for early. Treat all else as unresolved. These new guards are
exploratory, with no reclassification of the original planned test.

## Separate mechanism check

Build a synthetic same-past example through the published centred
angle filter and movement fit. Hold eligibility, range, times and
all earlier clicks fixed. Change only later angles and check whether
the printed pre-cutoff velocity changes. A changed result contradicts
a universal guarantee, without counting affected real rows.

Distinguish raw audio from the intermediate detections, calibration,
echo arrivals, track identities and choices needed to hold the cohort
fixed. Do not download. State what a prefix-only refit could resolve
given the actually available inputs. Verify key scores in a second
implementation from the table before reporting.
