# Does one of the three Hawaiian paths belong to a dolphin?

[T02 · Shared rhythm](shared-rhythm.md) · [Joining guide](joining-summary.md) ·
@dKosarevsky with Codex · [#4039](https://github.com/DenisSergeevitch/whales2human/pull/4039)
· 27 December 2026 · exploratory

**We cannot assign a species.** Three clicks reached a six-channel array
within 45.374 ms in [#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908).
The 4.001 ms group looks richer in high frequencies relative to low
ones than the 9.517 ms group. The gap is 8.30 dB with high frequencies
in the score and 8.01 dB with their contribution set to zero. A weaker
low-frequency signal suffices to produce almost the entire contrast.

NOAA marked both rough-toothed dolphins and sperm whales during this
minute. These are encounter labels. Even the three paths might include
reflections. Counting animals, assigning a listener or drawing conclusions
about replies would all go beyond the evidence.

## What should a dolphin have looked like?

The 4 ms group disappeared when #3908 raised the lower cutoff from
2.5 to 4 kHz. We asked whether there was also higher-frequency sound
at those same arrivals. Ziegenhorn et al. (2022) describe a Hawaiian
[LF1 type near 22 kHz](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0266424#pone-0266424-g003)
possibly associated with rough-toothed dolphins. We used the
[paper](../../SOURCES.md#s2808h-hawaiian-clicks-by-the-hour) for band
choice only. Its survey material may overlap ours.

We took the mixed minute and 12 comparison minutes in July 2017 from
[NOAA PIFSC HICEAS](../../SOURCES.md#s08-hawaiian-array). Each control
has just one detection in the [workbook](https://storage.googleapis.com/noaa-pifsc-bioacoustic/metadata/DCLDE2020%20DetectionData.xlsx)
throughout the minute and its guards. The [plan](../../experiments/phantom-species/plan.md)
fixes file selection, overlaps, equipment checks and scoring. July 19
is one reused encounter block, including activity across midnight.
July 22 and 31 confound species with date. The three minutes per
detection share an interval and potentially the same animals.

Detect separately on two disjoint triplets of hydrophones. Require
agreement on time and delay. Run this twice, at 2.5–15 kHz (L) and
18–45 kHz (H). At each L arrival, compare energy in a 1.6 ms patch
against six nearby patches on each channel. Subtract the excess in
2.5–8 kHz from that in 19–28 kHz, in dB. Take the smaller of the two
end medians, then the median over arrivals within a minute. Also
count L arrivals with an H link within 1 ms and 0.20 ms of delay (both).
Detectors and patch measurements use different bands.

| Day and time UTC | Detection | L | H | Both | Score dB | With upper set to zero |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 19 00:02 | 59 dolphin | 4 | 11 | 3 | 24.41 | −7.385 |
| 19 00:07 | 59 dolphin | 1 | 11 | 1 | −0.79* | −20.262* |
| 19 00:12 | 59 dolphin | 8 | 69 | 7 | 27.86 | −5.749 |
| 19 00:48 | 60 sperm whale | 260 | 0 | 0 | −17.42 | −17.311 |
| 19 00:53 | 60 sperm whale | 207 | 4 | 0 | −18.70 | −18.714 |
| 19 00:58 | 60 sperm whale | 96 | 9 | 0 | −17.26 | −16.962 |
| 22 17:24 | 76 dolphin | 1 | 10 | 1 | 23.65* | −8.187* |
| 22 17:29 | 76 dolphin | 0 | 9 | 0 | — | — |
| 22 17:34 | 76 dolphin | 22 | 84 | 3 | −5.15 | −11.917 |
| 31 23:40 | 121 sperm whale | 3 | 0 | 0 | −10.13 | −12.263 |
| 31 23:45 | 121 sperm whale | 24 | 0 | 0 | −12.52 | −13.237 |
| 31 23:50 | 121 sperm whale | 118 | 4 | 4 | −13.08 | −14.931 |
| 19 00:40 | 59 + 60 mixed | 148 | 0 | 0 | −19.21 | −19.352 |

Asterisks mark single arrivals excluded from calibration. The rule required
at least three L links per minute and two usable minutes per detection.
Only **one** minute qualified for 76. The rule stops here, including
after each of 12 single-minute deletions. No cutoff or species decision
for any group. We had required a ≥6 dB difference between the two
later detection medians and their midpoint to separate all usable
local minutes before testing any target.

Among eligible minutes the dolphin score was higher in 6/6 local
and 3/3 later comparisons. The same holds for the front end alone
and upper excess alone. The rear gave 6/6 and 2/3 (−5.13 against
−3.69 dB at 23:40). Even with the upper contribution zero, 6/6
and 3/3 remain. The later median gap shrinks from 7.37 to 1.32 dB.
These comparisons reuse just three eligible dolphin minutes. They
cannot measure classification accuracy.

## Was there high-frequency sound at the arrivals?

Across the 13 minutes, L produced 892 links vs 11, 7, 12, 8, 16, 12
when shifting triplet B by −90, −60, −35, +35, +60, +90 ms. H gave
211 vs 2, 2, 2, 1, 2, 2. Shifting H relative to L gave 0, 0, 1, 0, 0, 0
coincidences vs 19 aligned. The mixed minute alone had 148 L links
vs 0, 2, 1, 0, 2, 0 and three H detections per triplet with no H link.

Both bands coincided on **15/36** L arrivals in dolphin intervals
(11/13 and 4/23), **4/708** in sperm whale intervals (0/563 and
4/145), **0/148** in the mixed minute. All four whale-interval
exceptions came in one minute. Many H links have no L counterpart.
An L requirement can miss most of the higher-frequency activity.

After seeing the mixed scores, we also counted patches with ≥6 dB
upper excess at both ends. On L arrivals this gave 23/36, 26/708
and 2/148 respectively. Neither of the last two belonged to the
29 selected marks. On H arrivals at their own times the counts
were 160/194 and 5/17, with no H links to test in the mixed minute.
Across all minutes, rotating each of the
six other cuts into the center (−20, +20, −40, +40, −60, +60 ms)
gave 0, 0, 1, 0, 0, 0 for L and 1, 0, 1, 1, 0, 0 for H. H selects
for upper energy by construction. Shifts and rotations check timing,
without controlling for an echo or other sound at the same time.

## What separates the three paths?

These are the two fixed windows of [the mixed minute](https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/1706_20170719_004046_861.flac).
Delay measures travel between receivers. The last column sets upper
excess to zero per channel before calculating any medians. Omission
ranges drop one arrival at a time.

| Start (s) | Delay (ms) | L | Score (dB) | Omission range | Upper excess (dB) | Upper zeroed (dB) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 43.25 | −19.235 | 5 | −21.61 | −22.00 to −21.18 | 0.43 | −22.53 |
| 43.25 | 9.338 | 4 | −19.07 | −19.20 to −18.94 | −0.33 | −19.20 |
| 43.25 | 10.625 | 3 | −18.33 | −20.74 to −18.18 | −0.13 | −19.76 |
| 57 | 4.001 | 6 | −14.20 | −14.28 to −14.12 | −0.90 | −14.42 |
| 57 | 9.517 | 5 | −22.50 | −22.64 to −22.32 | −1.69 | −22.43 |
| 57 | 10.749 | 6 | −19.88 | −21.54 to −18.21 | −0.91 | −20.37 |

For the three critical arrivals we estimated possible pulse spacing
**within** each click from autocorrelation peaks in 12 ms patches.
Reflections can also produce peaks. The post-score [pulse check](../../experiments/phantom-species/pulses.py)
extends [#3322](../../experiments/descent-coordination/listener.md)
on overlapping material. It uses only one spacing, without the
other conditions in [#2848](head-and-direction.md) or an independent
species label. Omit all three clicks before estimating reference
spacings. A match requires all four values to fit within 0.10 ms.

| File time (s) | Score / median of others (dB) | Pulse front / rear (ms) | Reference front / rear (ms) | Groups matched |
| ---: | ---: | ---: | ---: | --- |
| 58.241314 | −14.28 / −14.12 | 3.532 / 3.548 | 3.572 / 3.588 | 1 and 2 |
| 58.271170 | −22.79 / −22.32 | 3.584 / 3.576 | 3.592 / 3.580 | 1 and 2 |
| 58.286688 | −23.93 / −18.21 | 3.764 / 3.760 | 3.740 / 3.776 | 3 |

The observed assignment and swapping the first two clicks both score
3/3. Each other permutation scores 1/3. Omitting one click at a time,
15/17 match their own group, but 11/34 rival comparisons also match.
Only **5/17** match their group uniquely, all in group 3. The remaining
click in that group at 57.492440 s disagrees even between ends
(4.962 and 4.270 ms).
Pulse spacing separates one group in this example. It cannot resolve
the first two.

Distance, direction, equipment response, unmarked sources and
reflections remain possible. See [Schulz, Whitehead and Rendell (2009)](../../SOURCES.md#s187d-aspect-of-coda-clicks)
on aspect. All channels had energy, which cannot exclude [intermittent
faults](hawaii-center.md). Two samples reached the rail threshold
on July 19 at 00:48, three and 18 on July 31 at 23:40 and 23:50.
After detection no linked patch required exclusion. Another test
needs independently assigned clicks at comparable ranges and angles
on new dates, ideally tags or a second synchronized array that can
separate reflections from direct arrivals through a mixed interval.

## Replay and limits

From the repository root with a fresh external directory and 3 GB
free. Python 3.14.4, NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1.
[Initial plan](https://github.com/dKosarevsky/whales2human/blob/b8ba30a40ee3049af930331666a1f03ca8b5c764/experiments/phantom-species/plan.md)
and [later decisions](../../experiments/phantom-species/plan.md).
Review the two pinned [#3908 scripts](https://github.com/dKosarevsky/whales2human/tree/455637ea02ac822515ec08ae82dd8256a151d32c/experiments/array-phantoms)
before running. [Measure](../../experiments/phantom-species/measure.py)
checks their hashes and the [workbook and FLAC hashes](../../experiments/phantom-species/audio.sha256).
[Score](../../experiments/phantom-species/score.py) reports every minute,
shift and omission, then six abstentions. Expect pulse counts 15, 11, 5.

~~~sh
export OPENBLAS_NUM_THREADS=1
D=../test30
P=experiments/phantom-species
mkdir -p "$D/parent"
base=https://raw.githubusercontent.com/dKosarevsky/whales2human/455637ea02ac822515ec08ae82dd8256a151d32c/experiments/array-phantoms
for f in detect.py paths.py; do
    curl -fsSL --retry 3 "$base/$f" -o "$D/parent/$f"
done
python3 -I "$P/measure.py" "$D"
python3 -I "$P/score.py" "$D"
python3 -I "$P/pulses.py" "$D"
~~~

Codex designed and ran the test without manual scoring. Independent
code paired the detections and used direct Fourier sums on all 892
L links. A time-domain autocorrelation recount checked the pulse
matches and all six assignments. Both agreed. These reuse the same
detector outputs and recordings.

NOAA Pacific Islands Fisheries Science Center (2022), [Hawaiian Islands
Cetacean and Ecosystem Assessment Survey 2017 towed array data](https://doi.org/10.25921/e12p-gj65),
edited and annotated for DCLDE 2022, NOAA National Centers for
Environmental Information, accessed 27 December 2026.
[S08](../../SOURCES.md#s08-hawaiian-array) · [archive guidance](https://www.soest.hawaii.edu/ore/dclde/dataset/).
No separate recording licence assumed. No raw material redistributed.
Credit @lemonleks for array conventions, @yesetsissenov for the
catalogue and time tables, and @gulldan for the lag conversion.
