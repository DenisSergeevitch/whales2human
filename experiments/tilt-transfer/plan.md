# Does a rise inside one coda survive a change of recorder?

27 December 2026 · @ormeilu with Codex · exploratory T-293 follow-up

Closest is [#3732](https://github.com/DenisSergeevitch/whales2human/pull/3732)
on the same Dominica 119, 090 and 091 encounters: even if different fixed
filters upset its **between-call** a/i ordering (2/5, zero a-side switches),
a **within-call** change in log spectral balance must have the same sign on
both instruments under a fixed multiplicative filter per frequency and
arbitrary scalar gain per click. A reversal under similar posture would
require another explanation such as changing angle, different selected
pulses, clipping, additive noise, overlapping sources or a wrong link.

Seen before scoring: [#293](../../theories/current/paired-turns.md) on
centroid offsets, [#215](../../theories/failed/spectral-change.md) on
identification, [#487](../individual-followup.md) on trajectories,
[#2416](../../theories/current/two-tag-shape.md) on changes between calls,
[#2648](../click-imprint/illustration.md) on credits and #3732's screen.
[#3736](https://github.com/DenisSergeevitch/whales2human/pull/3736)
lost its pulse-order margin without 12 May 2016. Omit each date here too,
including any with zero support. No May 2016 spectral pairs in our sample.
Open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
did not supply independent bearings for these calls.

## One event, two views

Use c5d50143d8, [shared recordings](../../SOURCES.md#which-recordings-overlap)
and [known faults](../../tools/known-faults.md). All groups are spent.
Keep both tags, S01 aliases, excerpts, reannotations and entire dates
together. No fitting or reserved data. TBB recurs on 119 and 091.
Use only these local seconds inclusive from
[#3732's plan](https://github.com/ormeilu/whales2human/blob/0730b50233/experiments/vowel-views/plan.md)
using [S1821W](../../SOURCES.md#s1821w-wear-estimates), ending 090b early
for suspect posture. Attachment remains uncertain.

| Date | a | b | Pair screen |
| --- | --- | --- | --- |
| 2014-04-29 | 119a 697–33363 | 119b 0–31572 | a minus b 1870 s |
| 2015-03-31 | 090a 0–36851 | 090b 0–26886 | a minus b 1450 s |
| 2015-04-01 | 091a 0–31504 | 091b 5373–29500 | six published pairs only |

Verify SHA-256 before reading. Use the six above prh10.mat files of
[S06](../../SOURCES.md#s06-depth-and-posture) v2 and
[S19A](../../SOURCES.md#s19a-retagged-deployment) dswp-2014-2016-retagged-maor-2025.csv
as in [inputs](../inputs.sha256), plus:

- [S182C = S293P](../../SOURCES.md#s293p-paired-click-spectra) clickspec.csv
  f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60
- [S58B](../../SOURCES.md#s58b-spectral-labels) codasp.csv
  770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b
- [S3092L](../../SOURCES.md#s3092l-cross-tag-links) tools/coda-pairs.csv
  61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b

1. Group S19A by REC characters 3–6. Following #3732, join codaNUM2018
   to codanum in both spectral tables, including incomplete calls. On 119
   and 090 require TsTo difference strictly within 0.5 s of the offset
   above with just one candidate each way. On 091 take 7564–7569 with
   b = a+91 by ID. Require equal nClicks ≥5 and corresponding ICI1…n−1
   within 2 ms. Count decoys through this step only on 119/090 repeating
   at every nonzero integer offset shift −10…10 s. Require S3092L link
   either way (S19A line with header 1).
2. On each view use native TsTo plus cumulative gaps. Require every gap
   ≥15 ms, all click indices exactly 1…n with positive finite power in
   the band below, all marks within wear, no mark within 2 ms inclusive
   of any other row's mark on this tag, and no 091a span touching
   6414–6450 s (11.23 s skip shared with S06). For missing or >40
   gaps in another row mask its whole TsTo through TsTo+Duration ±2 ms.
   Also flag any intersection of closed coda spans on either tag.
   No use of roles, IPI, exported histories or missing calls as silence.
3. Require stable pose within each recording of the coda. Read S06
   via [s06.py](../../tools/s06.md) with all four repairs, acc for 119b.
   Take every 10 Hz tick from floor(10 first) to ceil(10 last) inclusive,
   index 0 at time zero. Reject missing or nonfinite data and posture
   jumps in that closed interval. As in #3732 use up = unit Aw, east =
   unit(up cross Mw), north = east cross up as north/east/up frame rows.
   Require every frame within 15° of first (acos of half the trace of
   relative rotation minus 0.5), depth range ≤5 m, adapting #3732's
   limits to one coda. Repeat separately with mag instead of acc,
   requiring stability at **every** local shift −2…2 s by .1 s on both
   tags instead of nominal alone, removing all span overlaps instead,
   and omitting candidate S10 (8516–8532 with b = a+94) instead.
   Shifts are stresses, no clock bound or absolute bearing follows.

## Prediction and alternatives

After the last marked click predict the sign on b from a. Use published
power bins [1,10) kHz as in #215, split at 5 kHz. For each click take
mean 10 log10 power above or at 5 minus mean below, in dB. Contour D =
mean of last two balances minus mean of first two. Ignore the middle
to keep disjoint endpoints and average two clicks to reduce single
pulse leverage. Scalar gain drops out of balance, a fixed filter drops
out of D. The grid (234.375 Hz steps) verifies available bins only.
No calibrated level, phase, waveform rails or direct-path check.

Count same nonzero signs versus reversing b (zeros abstain). Also count
|D| ≥1 dB on both as a separate rounding/noise stress. Report
|Da−Db|/2, the minimum maximum absolute perturbation per recorder
needed to reconcile both changes to a common value. Compare with 1 dB
(a 1.26-fold ratio shift, a benchmark, no measured error bound).
No limit on changing beam or path is known. A test **controlling**
bearing would require measured source directions at both ends, absent
here. Never replace those with headings.

For every pair of scored calls within 120 s on both tags, same REC per
tag, same nonempty non-NOISE S58B codatype across all four views, equal
count and corresponding gaps differing ≤20 ms per tag (#293), compare
two sign forecasts with swapping the two b contours. Primary control
also requires on each tag the two calls' mean click levels within 3 dB
(factor two in table power, click level = 10 log10 of summed in-band
power). Show rhythm alone too. Score matched calls once per edge,
report ties and distinct events. Common rhythms or a common trend
could score equally well swapped. Average within date then equally
over supported dates, recompute after each whole date deletion.

## What could this study detect?

One reversal refutes exact invariance on the linked measurements.
A practical lead needs ≥2/3 agreement (two right per error) and ≥10
percentage points over swaps on at least two dates with ≥2 disjoint
control edges each, positive equal-date margin under every date deletion
and all four stresses. Missing support is inconclusive. List all misses
and exclusions. Even three independent fair date signs all positive
have probability 1/8, two 1/4. Overlapping comparisons cannot add dates.
Independently recompute from the inputs. Replay with Python 3.12,
NumPy 2.5.5 and SciPy 1.18.1, one directory per source ID (use S182C).

```sh
python3 -IB experiments/tilt-transfer/score.py "$D"
```

This audit tests a prerequisite for [B's next call](../../theories/current/coda-choice-summary.md).
The published links credit both wearers and lack bearings. Even perfect
transfer leaves zero verified A→B opportunities. Withhold the prediction
that rising balance shortens B's time to its next coda within 10 s of
last direct arrival. That needs localized A and B, onset bounds excluding
a response already under way, continuous observation, and comparison
with B's own tempo and movement, shared activity, A's gaps, level and
angle. No inference about an absent response or progress check.

### 27 December, after the primary score

At nominal alignment agreement was 26/39. Matched swaps gave 90 vs
100 right on 119 and 14 vs 20 on 091. All matched comparisons tied
under the clock stress. The 3 dB screen removed no edge. To check for
one influential event, delete each scored call with both views and
all incident edges, report the range of the within-date right minus
swap rate on the remaining edges. Separately require first frames of
the **two different calls** to be within 15° and depths within 5 m
on each tag at their respective floor ticks with no intervening
posture repair jump (#3732 limits). Reuse the primary matched control
otherwise. Neither diagnostic replaces the primary comparison.
