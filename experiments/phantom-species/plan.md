# Does one of the three Hawaiian paths resemble a dolphin?

27 December 2026 · @dKosarevsky with Codex · exploratory
[T02](../../theories/current/shared-rhythm.md) · source audit before
any inference of interaction

In [#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908)
both surviving intervals shared a six-channel minute with rough-toothed
dolphins as well as sperm whales. The later one lost the 4 ms delay
group at 4–15 kHz. Is there short, higher-frequency sound at those
arrivals like that in minutes marked for dolphins alone? Delay
between receivers is separate from the spacing of pulses inside
a click. [#3322](../descent-coordination/listener.md) measured the
latter on catalogue rows in this encounter. [#2848](../../theories/current/head-and-direction.md)
needs two slow groups and failed its original recovery test. Its
[delay tolerance](../../theories/current/paired-pulse-delay.md) is
not a species label. Here the control is a new comparison with
species intervals on the very same array. This can check if the
recordings support attribution, without passing a progress check.

## Freeze the observations

NOAA PIFSC [S08](../../SOURCES.md#s08-hawaiian-array), HICEAS 1706,
DCLDE 2022 release. [SHA-256](audio.sha256). The ship workbook
1706_Array row 3 covers all minutes on the same six channels and
gains. Use the UTC times of 1706_OdontocetesDetections. Compare all
entries overlapping each full minute padded by 1 s at each end.
Require the listed detection IDs and no other overlapping annotation.
ID 15 is Steno bredanensis, 46 Physeter macrocephalus. Count July
18–19 across midnight as one encounter block. We selected regular
five-minute steps inside single-label intervals for the references.
Known before scoring are earlier publications, candidate clicks,
the archive and workbook, including some detector counts in T-1539.
No biological holdout, individual click labels, listener, forecast,
absence test or training on a reserved sample.

| Context in July 2017 | Minute starts UTC, omitting seconds | Detection | Use |
| --- | --- | --- | --- |
| 19, both | 00:40 | 59 + 60 | 43.25 and 57 s cases from #3908 |
| 19, dolphin | 00:02, 07, 12 | 59 | local controls |
| 19, sperm whale | 00:48, 53, 58 | 60 | local controls |
| 22, dolphin | 17:24, 29, 34 | 76 | separate reference day |
| 31, sperm whale | 23:40, 45, 50 | 121 | separate reference day |

All share the equipment and may share animals. The two later days
confound date with label. Sighting and detection windows may include
whistles, quiet intervals, other unmarked sources and unequal ranges.
S08's [known front channel fault](../../theories/current/hawaii-center.md)
requires checking rails and level on every channel. Flag silent files,
omit clipped patches. Do not select by the older coda finder, which
[already tested high frequencies](../array_codas.py). These are the
same survey and possibly some of the same examples as [Ziegenhorn
et al. 2022](../../SOURCES.md#s2808h-hawaiian-clicks-by-the-hour).
Their Hawaiian LF1 peak near 22 kHz motivates the comparison band.
LF1 is a candidate for this species. Aspect and attenuation could
also remove high frequencies. See [S187D](../../SOURCES.md#s187d-aspect-of-coda-clicks)
for aspect dependence of coda pulses.

## Two ways of finding arrivals

Use the [#3908 plan and implementation](https://github.com/dKosarevsky/whales2human/tree/455637ea02ac822515ec08ae82dd8256a151d32c/experiments/array-phantoms)
unchanged for all July files with the July 19 wiring and geometry
approximation, one common 500 kHz clock per file, no stitching.
Run the low detector (2.5–15 kHz) on all minutes. Also run the
same detector separately at 18–45 kHz to expose selection by the
low passband. No replacement of target marks by new peaks.

Specifically, in padded 5 s blocks, bandpass order 4 Butterworth SOS
forward and back. On near 5 (A) or 3 (B), pick 0.30 ms energy peaks
at least 10 dB above block median, ≥15 ms apart, excluding 100 ms
at the edges. Match the 1.6 ms patch by global highest signed
cosine over ±31 ms on channels 0 and 1 for A, 2 for B, ±1.2 ms
on 4 for B. Earliest ties. Require ≥.50 on each comparison, ≥6 dB
above local median on all patches, absolute PCM <32767. Use the
original full delay and triplet agreement tests (23.771+.5 ms,
R=−37.96, A spread ≤.15 ms after conversion, B short error ≤.10 ms).
Pair peaks mutually uniquely within 1 ms after near offset adjustment
and .20 ms scaled delay agreement. Report links at true and all
six #3908 B time shifts. Keep only the zero-shift links for features.
For each target window take the same three groups found by #3908
with ≥3 marks, 0.25 ms diameter, ≥1 ms median separation, shared
span. Check counts 5/4/3 and 6/5/6 in increasing delay order.
Within the later groups mark the critical arrivals by A seconds
58.241314, 58.271170 and 58.286688 from the earlier work.

## Test on short patches around the same peaks

Recover each of the six centers directly from that set's near time
plus the selected raw lag. For each, compare 1.6 ms centered
waveforms to six cuts at ±20, ±40 and ±60 ms. Exclude an arrival
if any such patch hits a rail or a file end. Demean each, multiply
by the symmetric Hann window of length 800, zero pad to 1000, sum
squared real-FFT amplitudes over bins [2.5,8) and [19,28) kHz
separately. Use raw 16-bit values and add 1 to both powers. For each
band use 10 log10 of signal divided by median background power.
Score = upper excess dB minus lower excess dB. Compute median score
over channels 0–2 and 3–5 separately, then the smaller of the two.
This penalizes a high reading at just one end. As controls report
both end scores and the smaller upper excess alone. Also test a
paired high detection within 1 ms on near 5 and .20 ms in scaled
delay of the low mark, against the same six shifts of high times
as in #3908. No shift wrapping.

**Primary.** Each reference minute needs ≥3 scorable low-detector
links. Compare medians of scores within minute. At least two usable
minutes per detection required. Take the median of those minute
medians for 76 and 121. Require dolphin higher by ≥6 dB and use
their midpoint. Require every usable minute of 59 strictly above
it and every usable minute of 60 strictly below it. Otherwise
abstain on species resemblance from this rule. Report the 12
counts and medians even if it fails. Give all pairwise minute
orderings between species within local and later panels, half ties,
and apply the same procedure to the upper excess alone and to
each end separately as diagnostics. A missing minute is unscored.
Do not promote a secondary score if the primary fails.

If controls pass, a target group resembles one side when its
median and every leave-one-out median fall strictly on that side
and at least three marks score. Separately report the corresponding
critical click and its own group median excluding it. Label any
disagreement. Always report descriptive target scores. Compare
upper-detector link counts and co-detection, including if controls
are scarce. Report the other interval, lower-power and missing
controls, both days and the effect of deleting each reference
minute. There is no sample of independently identified whales
for a classifier accuracy estimate. Independently recompute the
critical features. No inference of species, interaction or caller
count from failure to detect the upper band.

## Implementation details before spectral scoring

To check the workbook with whole-second precision, start a second
before the integer filename time and finish 62 seconds after it.
This encloses the 60 s file with fractional suffix and 1 s guards.
No label near an edge. Reject a group if fewer than three scores
remain before omission. Compare high and low detections using A
scaled delay, testing all paired low marks before spectral clipping.
The co-detection count is how many low marks have a match, shifting
high times only, no wrap. Report shift counts in order −90, −60,
−35, +35, +60, +90 ms. Reference deletions recompute the primary gate
one minute at a time without substituting new references. Diagnostic
features use the same 6 dB gate as the primary. Use the same signed
16-bit PCM scale for every spectral calculation.

## 27 December · after the target, before full control scores

There were 148 low links and zero high links in the mixed minute.
The six selected groups' upper excess medians (smaller end) ranged
from −1.69 to +0.43 dB, yet primary scores differed by over 8 dB.
Some control detection counts are also known. Check if upper
energy is necessary for the apparent separation. Set upper excess
to zero on **every channel** before scoring (keep the same low
excess). Repeat the original summaries, ranks and gate. Also give
the count reaching +6 dB upper excess at both ends, with the six
control cuts each taking a turn as the center. For those rotations
take the median of the six remaining powers including the original
center. Repeat on the separately detected upper links at their own
peak times as a sensitivity check. No new classifier.

Use a separate diagnostic for the 17 arrivals in the later interval.
Can the other marks in the same delay group predict a spacing
**inside** the omitted click on both array ends? Timing and earlier
[#3322](../descent-coordination/hawaii-blind-plan.md) pulse analyses
on overlapping marks are known. Withhold each click in turn and,
separately, all three #3908 pivots at once. Use raw PCM at measured
centers on all channels. For each click and phone compute normalized
autocorrelation as in [the earlier implementation](../descent-coordination/hawaii_positions.py).
Use a 12 ms segment from −1 to +11 ms, right end excluded, Tukey
window alpha .20, FFT length 16384, preserve 3–15 kHz inclusive,
inverse transform squared magnitudes and divide by zero lag.
Keep lags 0 to 6000 samples inclusive. Average signed curves over
all phones of an end and over the reference marks, pad 1000 zeros
on each side and take absolute Hilbert envelope. Independently
at each end find the maximum from 2.5 through 6.5 ms, earliest
ties. Apply the same rule to the omitted mark alone. Reject
clipped or incomplete patches.

A match needs all four estimates (reference and omitted at both
ends) to span ≤0.10 ms, no common-center slack. Compare to the
other two groups' reference peaks on each omission. Report the two
rival comparisons separately per click, also count unique matches
and repeats within the three pivots. For the simultaneous omission,
score all six assignments of the three clicks to the three references
by number of matches, higher better. Use this to test specificity
of a pulse spacing, never species identity. No tuning or new dates.
