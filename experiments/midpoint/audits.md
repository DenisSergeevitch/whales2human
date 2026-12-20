# Measurement checks and ways the forecast can mislead

[Forecast and replay](README.md) · [Order reconstruction](opposite-order.md) · [Complete sequence of decisions](../sonar-midpoint-plan.md)

## Hawaii

[signals.py](signals.py) uses [S08](../../SOURCES.md#s08-hawaiian-array)
16-bit six-channel pressure at 500 kHz. Center a 129-tap FIR
(3.5–19 kHz) on each eighth sample, producing 16 µs ticks. On
phone 4 take 13-sample mean power maximal within ±8 ms and over
25 times the preceding 100 ms block median (floor 1). Omit the
first block and keep 38 ms of aperture at each end. Normalize
correlations of a 61-sample waveform by both energies, interpolate
an interior maximum quadratically and check the next highest value
outside ±48 µs of the peak.

- Require correlation ≥0.65 and margin ≥0.08 at phones 5 and 6.
  Convert relative delays to µs/m using that file's geometry. Require
  agreement within 12 and absolute values ≤710. Use phone 6's result.
- For support, search phones 1 and 3 near the predicted delays.
  Require correlation ≥0.45 and margin ≥0.06, agreement within 3
  µs/m and within 35 of the local estimate, also ≤710 in magnitude.
  Average these two estimates. Phone 2 plays no role in assignment.
  Its maximum must be ≥0.40 and within 48 µs of interpolation for
  the reserved-sensor check.
- Of 1,645 corroborated marks among 8,475 local detections, 1,247
  pass phone 2. Among 17 scored returns, 10 pass the phone 2 check
  on B4, A4 and B5. Their gain is −1.376 ms. Reversing the two
  clusters gives 17,681 peaks, 1,054 local, 469 supported and 34
  stable histories, zero pairs (19 stable and zero pairs in training).

[reach.py](reach.py) checks the timing on the original sample grid.
Ten test packets pass the order audit and ten have checked anchors.
With the [direct-path derivation](arrival-bound.md), nine get finite
conditional upper bounds on a waiting source's range at ±0.25 ms
per pick. The smallest is 4,361 m, or 3,651 m retaining the extra
delay information. At ±1 ms only three stay finite, minimum refined
6,715 m. At ±3 ms only one, minimum refined 938,064 m. There is no
independent range to put above these ceilings. No timing-only bound
moves an early cue past half (0/6) or any cue past three quarters
(0/10) at any budget. A sighting range cannot locate this emitter.

The only scoreable encounter, 121, was already involved in
[F01](../../theories/failed/rapid-invitation.md). Excluding the
11 test day groups shared with F01, [#55](https://github.com/DenisSergeevitch/whales2human/pull/55)
or [#74](https://github.com/DenisSergeevitch/whales2human/pull/74)
leaves zero scores. Dropping the 00:05:10 file alone leaves seven
scores with **+0.161 ms** gain. Dropping the other files one at a
time leaves −1.496 or −2.932 ms. An independent extraction checked
all held-out picks and statuses. Complete enumeration of the 4 × 10
× 3 cyclic rotations gave 58/120 at least as good.

The later [#205 study](https://github.com/DenisSergeevitch/whales2human/pull/205)
tests projected near-overlap. Ten of its eleven listed test
detections occur in our schedule. Grouping `test-array-flow.csv`
on [those detection IDs](../sonar-midpoint-plan.md#related-samples-at-the-final-audit)
gives 18 files with 29 stable endpoints and zero qualifying
cues under our rule. A later [hash comparison](../sonar-midpoint-plan.md#file-level-reconciliation-once-the-other-manifests-were-available)
found four identical test minutes including all 29 stable endpoints,
plus one common development minute. Our 17 scores are all outside
those IDs.

## Within-click spacing

In [S120](../../SOURCES.md#s120-dominica-pulse-intervals) distinguish
interpulse intervals **inside** a click from the interval **between**
clicks being predicted. An internal spacing is a tentative acoustic
marker. Similar sizes, aspect and reflected pulses can give ambiguous
assignments. Timing and availability depend on the original detector,
which may have used later samples. There is no raw recording-coverage
guarantee here.

Read the 2022 and 2023 records separately in data-only mode,
exclude recordings with names crossing sheets, modes or days,
sort by numeric time within each recording, accept phase IPI
1.5–4.5 ms and take the nearest available cepstrum or autocorrelation
estimate within 0.12 ms as support. Four numeric text cells in
sheet F&U (E25688, E26199, E26766 and E27215) initially interrupted
loading. Parse them as numbers. A second reader using the worksheet
XML checked the four times, all 227 transfer keys and six decisions.
The raw rows remain at their source.

| Year and collection | Keys / days | Rows | Disputed | Local | Supported | Stable | Pairs | Scores |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2022 systematic | 30 / 10 | 13,667 | 0 | 13,667 | 4,341 | 198 | 0 | 0 |
| 2022 first clicks | 21 / 6 | 1,786 | 0 | 1,401 | 301 | 58 | 0 | 0 |
| 2023 systematic | 98 / 24 | 52,822 | 953 | 51,844 | 18,586 | 1,518 | 2 | 0 |
| 2023 first clicks | 129 / 26 | 14,403 | 190 | 13,507 | 6,183 | 2,218 | 4 | 2 |

Systematic opportunities on March 4 (CETI23-111, B4 row 17837)
and March 15 (CETI23-236, B4 row 17089) have no detected return.
They cannot establish silence. In first-click data all four are on
July 26 in CETI23-337. One missing, one rival. The two scores
swap roles, with the first target becoming the next cue. P gives
22.625 ms error, P + d 13.037, projected A 14.951 and L 10.490.
Applying the shift to the already completed B gap also saves
9.588 ms. No score has support on all nine marks.

A boundary matters. In the first version a decimal difference of
0.12 could exceed its literal binary threshold. The final comparison
allows 10⁻⁹ ms on IPI and 10⁻¹⁰ s on time. With `--literal`
(zero tolerance), stable counts in table order are 173, 54, 1,345
and 2,050. Both systematic opportunities remain missing, but only
two control opportunities remain, one local-only and one rival,
**no scores**. The apparent gain is especially fragile.

## Norway

[tetra.py](tetra.py) reads Top, A, B and C at one station of
[S09](../../SOURCES.md#s09-whalesonic), 100 kHz. After a 97-tap
3.5–19 kHz FIR take 21-sample Top power maxima within ±8 ms over
25 times the previous 100 ms block median, again keeping 38 ms at
each end. A 141-sample normalized correlation is searched within
±40 samples. Require an interior quadratic maximum and margin over
rivals outside ±6 samples. The first spanning tree uses edges
01, 12, 23 with thresholds 0.65 and 0.08, the second 02, 03, 13
with 0.50 and 0.06. They share receivers and waveforms.

For each tree center the reconstructed four arrival times and take
their Euclidean norm times √2 divided by assumed edge length. Require
610–750 µs/m for a regular tetrahedron. Use the normalized centered
vector as direction, accepting the second as corroboration only
within chord length 0.06. A change in the assumed common edge rescales
this gate. It cannot fix a nonregular shape.

### Calibration

The archive attribute used initially gave 0.50 m. The public
[consolidation code](../../SOURCES.md#s09p-whalesonic-processing)
also specifies that nominal length. These two statements may share
the same origin. Neither measures the deployed array. In development on
Rec-B that left only 14 local marks and no stable history. We
compared the **recorded drive** with hydrophones on a separate grid
day, January 12, 2024. See [the locked decision](../sonar-midpoint-plan.md#calibration-decision),
[selection](calibration.csv) and [implementation](calibration.py).

Use eight 100 ms blocks from 6.1 s in each emission. Search ±15 ms
from range divided by 1470 m/s. Require a normalized absolute peak
≥0.08 and margin ≥0.02 outside ±60 µs on all four phones in at
least four blocks. Take median delays relative to Top. The effective
edge for a regular tetrahedron is √2 times the norm of centered
delays in seconds times sound speed. Compare with drive one second
later. Table entries give usable emissions and median effective
edge at 1470 m/s.

| Start | Rec-B | Rec-C | Required at each | Decision |
| --- | --- | --- | --- | --- |
| 09:40, initial five | 2/5, 0.39575 m | 4/5, 0.39541 m | 3/5 | Failed |
| 07:45, follow-up | 11/16, 0.39368 m | 12/16, 0.38638 m | 10/16 | Met on this grid |
| 11:16, follow-up | 8/16, 0.39424 m | 11/16, 0.39266 m | 10/16 | Failed |

All six medians are closer to 0.40 m than 0.50 m even at 1440
and 1510 m/s. No displaced block passed among 592 (37 emissions,
two stations and eight blocks). The receiver-only estimate on the
initial grid's last emission gave 0.21033 and 0.21341 m. Near-horizontal
paths leave vertical separation poorly identified. Neither the failed
coverage nor this counterexample can be set aside. Keep 0.50 m as
primary and all 0.40 m scores exploratory.

### Species and other soundscapes

Use the independent annotations of [S87M](../../SOURCES.md#s87m-norway-annotations)
on a non-scored portion of the December 19 file beginning 21:55:13.
This is a shared field recording. The fully annotated WAV header
and the CSV configuration specify 100 kHz. Unfiltered 0.1 s segments
gave inconsistent timing. Using 3.5–19 kHz and one-second segments
at 1, 10, 53, 81, 150, 210 and 263 s in the WAV, all seven locate
the clip start at 1325.14030 s in the underlying file (absolute r
0.884–0.998). This recovers the offset used in
[#87](https://github.com/DenisSergeevitch/whales2human/pull/87).

[annotations.py](annotations.py) counts a mark once per species
against the union of boxes, and each box touched once. Keep the
longest annotated area of the first task and all marked areas in
the separate second task. For each pad expand both box ends. Shift
the marks cyclically by 1…99 hundredths of each area's length and
average. The first task gives these counts at 0.40 m.

| Pad | Corroborated in sperm whale boxes / 2,581 | Boxes / 527 | Boxes with multiple marks | Shifted marks, mean | Stable in boxes / 11 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 ms | 351 | 347 | 4 | 25.485 | 4 |
| 2 ms | 446 | 440 | 6 | 45.556 | 5 |
| 5 ms | 469 | 448 | 21 | 76.000 | 5 |

At 0.50 m there was one corroborated mark and no hit at 2 ms.
In the second task at 0.40 m and 2 ms, 42/60 corroborated marks
touched killer-whale boxes, 12/60 sperm-whale boxes and two both.
The respective shifted means were 9.889 and 0.717. No stable
endpoint there. Label coverage, uncertain alignment of box edges,
multiple components and a different sample preclude turning this
into a species error rate on the forecast set.

The [additional contexts](check-windows.csv) use 180 s apiece
from 120 s. December 4 lacked Rec-B Top. At 0.40 m two noise
windows (December 10 and 20) gave zero stable endpoints. Three
killer-whale contexts (December 25, 26 and 31) gave 4, 2 and 12.
No qualifying pair in these five windows at either scale. Field
notes describe contexts. They do not establish species absence.

## Alternative forecasts

Each cell below gives **the gain of P + d over P in ms** on a
different sample or stress. See [the forecast table](README.md#comparisons)
for the errors against other comparators. H, B, C and X remain
separate. Rows overlap. There is no multiple-testing claim.

| Stress | H | B | C | X |
| --- | ---: | ---: | ---: | ---: |
| Early cues | −0.129 | −3.288 | −2.376 | −0.277 |
| Late cues | −3.565 | −1.540 | +1.543 | −1.771 |
| Accept local-only returns too | −0.482 | −2.477 | +0.366 | −0.187 |
| Require support on all nine marks | −7.904 | −1.232 | +0.489 | −0.133 |
| Count even usable late predictions | −1.746 | −2.418 | +0.372 | −0.217 |
| No mark reuse, greedy | +0.175 | −2.125 | +0.791 | −2.674 |
| Only days with ≥10 returns | −1.746 | −1.094 | −1.144 | −0.275 |
| Drop the most populated day | — | −2.641 | +0.546 | −0.110 |
| Use d on the preceding B gap | −1.761 | −1.316 | −0.192 | −1.024 |
| Missing returns allowed to favor either rule | [−4.669, +3.221] | [−2.860, −0.580] | [−1.666, +2.790] | [−1.776, +1.764] |

The all-nine row keeps 4, 409, 544 and 418. The late row counts
unique inner, corroborated returns even in the processing buffer
(17, 428, 568 and 448). These are diagnostic. They were too late
to claim as successful forecasts. For the last row give each
unresolved return through issue a hypothetical saving of ±|d|.
For the comparison with L use [the different bound](limits.md).
The preceding-gap placebo predicts the last completed B gap from
the mean of the two before it, with and without d. A successful
placebo is a warning about shared arithmetic or clock dependence.

[sensitivity.py](sensitivity.py) counts distinct marks across all nine
positions using file and sample. The counts are 113, 1,765, 2,313
and 1,811. Sort by file and issue time, then take the first packet
that uses none of the already retained marks. This leaves 11, 146,
191 and 152. It can change which times and days are represented.
The Dec 18–19 group on C has one return with a gain of 8.922 ms.
Omitting it changes +0.366 to **−0.703 ms**.

### Was the cue surprising?

Replace the shift by the difference between it and the projected-A
shift. This removes the B anchor from the correction. Mean absolute
error savings over **each indicated baseline** in ms are

| Add unexpected part to | H | B | C | X |
| --- | ---: | ---: | ---: | ---: |
| Median | −0.665 | +0.559 | +0.102 | −1.129 |
| Last | −0.631 | +0.843 | +0.347 | −1.209 |
| Blend | −0.665 | +0.817 | +0.113 | −1.158 |
| Context | +0.054 | +0.680 | — | −1.266 |
| Preceding gap placebo | −0.518 | −0.963 | −0.573 | −0.567 |

The context comparison on B looks promising, even under arbitrary
unresolved returns (+0.368 to +1.066). Remove the one November 30
return and it becomes **−0.055 ms**. Keeping only well-populated
days gives +0.017. Its within-file rotation upper tail is .3284
(.2437 on H and .9549 on X). The later exposure reverses the gain
even allowing favorable unresolved returns (−1.783 to −0.246).
This comparison cannot support a new claim. It was inspected before
the detailed sensitivity and exposure tests.

### Before selection and after selection

[The forecast code](__main__.py) moves the entire A history by
±k√2/4 seconds, k = 4…27, before phase selection without wrapping.
Compare on overlapping scored days for each shift, then average those
paired means. The eligible sample changes, unlike rotation of offsets
on fixed opportunities. The comparison can bring in the same animal
at another time. It is a diagnostic rather than a calibrated null.

| Set | Day-shift pairs | Actual on common groups | Shifted | Shifts at least as good / 48 |
| --- | ---: | ---: | ---: | ---: |
| H | 48 | −1.746 | −0.585 | 39 |
| B | 214 | −1.484 | −1.233 | 26 |
| C | 339 | −0.152 | −1.252 | 14 |
| X | 353 | −0.702 | −0.776 | 25 |

A synthetic challenge changes only the **targets** by k times d on
fixed extracted cases. At k = 0, 0.5, 1 and 2 the gains are

| Set | 0 | 0.5 | 1 | 2 |
| --- | ---: | ---: | ---: | ---: |
| H | −1.746 | −1.233 | −0.135 | +2.608 |
| B | −2.465 | −1.597 | +0.285 | +3.581 |
| C | +0.366 | +0.703 | +2.121 | +4.026 |
| X | −0.296 | +0.414 | +0.966 | +2.100 |

This does not change selection, trigger a new detector decision or
model missed pulses. It illustrates limited sensitivity to small
effects. [checks.py](checks.py) also inserts known ±12 ms responses
into synthetic six-channel pressure and recovers both. Conversely,
two independent clocks with alternating offsets can beat the median.
The example with B at 600n + 10(−1)ⁿ ms and A at 600n + 300 − 5(−1)ⁿ
ms fails the repeated-delay guard. Changing B's 10 to 15 ms passes
the guard and improves 60 to 56.5 ms. Projected A gives 57.5 ms
and repeating B's penultimate gap is exact. A rule can exploit
shared arithmetic without any response.

### Earlier analyses of the same recordings

Removing the [potentially overlapping Norwegian windows](../sonar-midpoint-plan.md#prior-window-sensitivity-in-norway)
from [#29](https://github.com/DenisSergeevitch/whales2human/pull/29)
and [#87](https://github.com/DenisSergeevitch/whales2human/pull/87)
leaves 359 scores on four groups on B (−0.958 ms) and 494 on five
groups on C (+1.948 ms). Dropping the whole shared days, the
December 18–19 group and January 2 leaves only December 22 and
January 4. There are then **no** B scores and two C scores on one
day (+4.182 ms). [#68](https://github.com/DenisSergeevitch/whales2human/pull/68)
begins later on the development recording. [#70](https://github.com/DenisSergeevitch/whales2human/pull/70)
also uses the December 19 deployment. Additional overlap is possible.
These comparisons cannot establish replication.
