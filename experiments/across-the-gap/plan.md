# Can a second recorder locate a pulse inside a real gap?

29 December 2026 · @Serouce with OpenAI Codex · exploratory measurement audit

[Paired beat #1725](../../theories/current/paired-beat.md) located deliberately
hidden marks in Norway. [#4350](../../theories/failed/ble-beat-loss.md)
found one weak peak with a strong return on both recorders in six Blake file
pairs. We share five of those pairs. If another recorder carries actual
within-gap timing, its departure from halfway should point to a coherent
pulse **more often than its mirror image**, even with no deletion, raised
gate or simulated overlap. Straight repetition or simply widening the
search around halfway would not predict which side wins.

This is a retrospective check for [listener studies](../../theories/current/listener-summary.md)
that score a break in rhythm. Wait for a later click on each side to establish
a link, then ask where to look within the bracket. No assigned caller,
recipient, reception, behavior, causal forecast or translation check.
A second path from the same sound, other trains, correlated noise or two
similar rhythms could fool us. Treat a success as a reason to inspect a
putative pause. Treat a miss as unresolved.

## Recordings and exposure

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI. Use the [5b3ddbba4 inputs](https://github.com/DenisSergeevitch/whales2human/tree/5b3ddbba4368310fdb699f89224a75d34092e096/experiments)
in [inputs.sha256](inputs.sha256), text hashed with LF. Credit @lemonleks
for the [inventory](../whale-minutes/), @abarsegov for array methods and
@wargoblin for the [overlap screen](../ble-missing-middle/plan.md).
Read previous results including #1725, #3326, #4350, [#4490](../past-noise/plan.md),
the [exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and the panel metadata. Before scoring, tested download and lossless decoding.
No fit, reserved encounters or independent replication.

Use BLE2018-384 and BLE2019-705 stamps from 28 October through 16 November
2019 inclusive. Match by published duration, subtracting 51 s from 384
starts per [T-1600](../id-twoarrays.md). Require ≥120 s nominal intersection,
both fits ≥70, both file whale counts ≥1, both original stamp days labelled
`sperm` and both headers pinned. These retrospective flags favor busy files.
Use all 128 pairs, 384 [0,180) s and 705 [325,516) s, four channels at
16 kHz. Subtract the corrected difference in starts (329, 330 or 331 s)
from 705 sample times. UTC day is the day of the overlap, including four
705 files starting just before midnight. Both slices fall on that day.

| 2019 UTC | Oct 28 | 30 | 31 | Nov 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| File pairs | 8 | 16 | 13 | 13 | 37 | 1 | 12 | 17 | 11 |
| In [#3326 cases](../ble-missing-middle/cases.csv), any shift | 0 | 3 | 3 | 3 | 7 | 0 | 0 | 4 | 0 |

Group the two views, repeats and previous annotations together. Also report
the 108 other pairs and the four dates without such a case. All dates spent,
including in panel selection. Verify FLAC first 42 bytes against the
[header list](../ble-label-coverage/headers.sha256), then decoded signed
little-endian int32 interleaved slice hashes before scoring. Compare the
ten [shared hashes](../ble-beat-loss/pcm.sha256). Stop on mismatch.

## Build brackets without fitting a middle

Use integer samples, nearest rounding with ties to even and inclusive limits
unless specified. Apply [#4490 Current](../past-noise/detector.py) to each
full slice, no central cut. Divide int32 by 2^31, float32. Use the default
[lander](../adeon/lander.py) fourth-order 2–7.6 kHz Butterworth, eight-sample
mean total energy [t−4,t+4), noise median every eighth sample in each slice
second. Peaks above 15 times noise, ≥ previous and > next, closer than 128
samples compete, stronger wins, earlier on ties. Keep the standard six-pair
delay fit (h=48, maxlag=9), usable (residual <0.5 sample, raw norm strictly
0.4–1.6, minimum correlation >0.35), float32 rows, transformed norm within
<0.12 of one, minimum correlation >0.4, SNR >11.8 dB, centroid <4.6 kHz.
As in #4490, use the recorder table, subtract the corner from the other
nonzero hydrophone indices in ascending order then index 0, divide by x,
y, up arm lengths. Compare unit vectors within a recorder only. No absolute
bearing, vertical, path length or animal ID.

1. Use either recorder as witness W. For each detection A in [8,172) s
   on the common clock, take the preceding P and next three M, B, N, all
   within 6° of A. Step to the nearest in time in that cone at least
   150 ms from the last chosen mark to skip short returns. Require all
   four successive intervals 0.35–1.2 s and within 20% of their median.
2. Try each target T detection a in [8,172) s within ±2 s of A. For each
   of P, B, N require exactly one T mark within 6° of a and ±6 ms of
   its time translated by a−A. Call them p, b, n. Reject other marks
   in that cone in [p+150 ms,a−150 ms] or [b+150 ms,n−150 ms].
   Retain a link only if both M and the pair (a,b) occur just once among
   these links in the transfer direction. Repeat from scratch adding
   +5 or −5 s to W for the ±2 s search only, to count accidental links.
3. Count T marks within 6° of a in [a+150 ms,b−150 ms]. Zero defines an
   apparent gap. One gives a visible comparison, regardless of timing.
   Abstain on more. No use of the middle to choose a link. Whole-second
   noise and file eligibility can still see the middle.

## Ask the waveform at equal search widths

* Project W to q = a + (b−a)(M−A)/(B−A). This interpolates the two
  observed time offsets. Compare halfway h = (a+b)/2, local linear tempo
  h + ((a−p)−(n−b))/6 and mirror 2h−q. The 6 comes from three steps
  between the outside intervals and half a step back from the midpoint.
  Add controls q±120 ms. Round each prediction only at the end.
* Steer the four filtered T channels by the mean of the untransformed
  three-component fits v at a and b. At time t use channel j at
  t − 16000 VERT[j]·v / 1500 by linear interpolation (float64).
  For each prediction search ±64 samples (4 ms), taking the earliest
  maximum of the eight-sample mean of (x1+x2+x3)²/3. Require ≥4 times
  the median unsteered eight-sample mean of (x1²+x2²+x3²)/3 every eighth
  sample in the **prediction's** slice second. Nonpositive noise fails.
* At the chosen sample use [t−12,t+20) of aligned sound. Require signed
  normalized dot ≥0.35 for each pair among the first three channels and
  ≥0.50 for the fourth against their sum. A zero norm fails. Fail any
  raw absolute value ≥0.999 on any channel in [t−32,t+32). One hit at
  most per prediction. Channel four is excluded from peak search only,
  since it enters the original detector. Repeat q with v negated as a
  spatial control. Neither control rules out a return with the right delays.

## What could this study detect?

Primary score per gap is a hit at q. Subtract the **highest aggregate**
hit rate among halfway, linear and mirror on the same gaps. A useful gain
is ≥5 percentage points, one extra inspection lead per 20 gaps. Require
≥40 gaps in ≥10 file pairs on ≥5 dates, ≥10 per target, ≥20 outside the
20 prior pairs, ≥10 with disjoint q and halfway searches (distance >128
samples), and ≥40 visible comparisons. Smaller support is inconclusive.
Require q to hit ≥70% of visible cases as a sensitivity check, otherwise
inconclusive. These easier cases cannot calibrate the miss rate in gaps.

For support require that pooled gain, a strictly positive gain for each
target, outside the 20 pairs, on the disjoint subset and after each date
deletion, plus ≥10 points over each ±120 ms and reversed direction control
on all gaps. Otherwise retire this prediction. Show the paired wins,
ties and losses, each date including empty dates, equal-date average on
nonempty dates, and deletion of the busiest three consecutive calendar
days (gap count, earliest tied start from Oct 28 to Nov 4). Recompute
the best baseline on each subset. Give descriptive 95% linear percentile
limits for the gain resampling all nine dates with replacement 20,000
times (NumPy default_rng 384705, omit and count empty draws). Also group
as four calendar blocks of three days starting Oct 28, last truncated on
Nov 6, and enumerate all 4^4 ordered block draws. These are stability
checks. Nine nearby dates cannot establish independent whales.

Diagnostics only, keeping natural links fixed. Report how often the one
visible T mark is within ±64 samples of each prediction. For gaps check
for a standard T detection within 6° of a and ±64 samples of q after
moving noise boundaries half a second (prepend 8000 zero samples and
subtract them afterwards) or separately reducing 128-sample spacing to
32 as in [#3326](../../theories/current/ble-missing-middle.md). Show the
gain among gaps surviving both changes. Count q hits for which **every**
original four-channel energy in the ±64 search fails the 15× gate. The
directional test uses a different statistic. It cannot by itself identify
why a detector missed or assign a biological pause.

Replay from the repository root with
`python -I experiments/across-the-gap/audio.py CACHE` then
`python -I experiments/across-the-gap/run.py CACHE`, outside-tree cache.
Keep locators, predictions and misses. Independently recount decisive cases
from source samples, check the sign of the delays, then stop.

### 29 December 2026 · additional dependence check

The independent roster, after scoring started and before viewing waveform
scores, showed eight pairs of overlapping q windows on the same target
in one file, including centers one sample apart. Different links can
probe one pulse. Keep the planned unit and decision. Also show the gain
after excluding **both** members of every such pair (same target and file,
q difference ≤128 samples) and separately with just the earliest gap by
target a then witness M per file pair and target. These are extra
diagnostics prompted by the roster.

### 29 December 2026 · follow the gates after seeing the first scores

The independent pass found 1,172 hits at q, 534 at linear and just 91 hits
with the entire q search below the power gate. Before counting downstream
rejections, add a descriptive audit of what the word *gap* means here.
Do not change the original decision. This is a post-result question.

For each ±64-sample q window record how far **any** original target
candidate gets. Stop at the first empty stage in the order below.

1. Any energy above 15 times its original noise.
2. Any such local maximum using the same ties.
3. Any detection retained after the 128-sample spacing competition.
4. Any row passing uncalibrated usable.
5. Any passing calibrated directions, SNR and correlation.
6. Any also passing the centroid cut.
7. Any also in the 6° cone at a. This last count should always be zero.

Give the breakdown for hits and misses. Also flag an in-cone candidate
before the centroid cut and measure the smallest angle from a among
ordinary picks when present. Show the main comparison again on the
stricter subset where **none** of q, halfway, linear or mirror has any
ordinary detection in its ±64-sample window, in **any** direction.
Apply that restriction symmetrically. No new decision threshold, model
tuning or claim that a rejected peak was the same physical pulse.

The first breakdown put 672 windows at the usable screen. For those
alone list each existing requirement failed by **all** raw picks in
the window, allowing several failures. Use R for six-pair residual
≥0.5 sample, N for raw norm outside (0.4, 1.6), C for minimum pair
correlation ≤0.35, mixed if none individually empties it. This further
description was chosen after the stage counts.
