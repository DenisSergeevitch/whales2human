# Can the sea surface explain three arrivals in 45 ms?

[T02 · Shared rhythm](shared-rhythm.md) · [Joining guide](joining-summary.md) ·
@dKosarevsky with Codex · [#4058](https://github.com/DenisSergeevitch/whales2human/pull/4058)
· 27 December 2026 · exploratory on a reused minute

**A simple surface reflection fits none of the three pairs under
the local depth assumptions.** The closest pair can escape the
timing test with less precise depths. Its waveforms are ordinary
among mismatched pairs. The evidence still allows a weak or distorted
reflection, other paths, missed direct clicks and more than one species.

On 19 July 2017, [#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908)
found three sets of delays between hydrophones. Three clicks in
45.374 ms were particularly hard to fit with two smooth paths.
[#4039](https://github.com/DenisSergeevitch/whales2human/pull/4039)
could not assign species. Can one transmission account for two
of these clicks, first directly and then via the sea surface?

[#1758](../../experiments/prefix-geometry.md) considered other marks
in this minute. [#2686](../../experiments/who-clicks/codas_echo.py)
tested surface copies inside clicks. [#3800](https://github.com/DenisSergeevitch/whales2human/pull/3800)
searched for timing copies in picked sequences. We use logged depths
at the three critical arrivals and then search the samples **before**
the detector's 15 ms spacing rule. That rule alone can hide a direct
click next to its echo.

## How late could the echo arrive?

Let h be the receiver depth when the direct sound arrives. For a
flat stationary surface and straight rays, mirror the receiver
across the surface. The extra path is at most 2h by the triangle
inequality, plus at most U times the delay for receiver motion.
At sound speed c the recorded gap therefore lies between −2e and
2h/(c−U) + 2e, with e the timing error per mark. This is a necessary
condition on each receiver separately. It requires no source range.

Following the [plan](../../experiments/phantom-echo/plan.md), use
c ≥ 1,450 m/s, U ≤ 10 m/s and e = 0.25 ms. These are assumptions.
The [Sette depth log](https://storage.googleapis.com/noaa-pifsc-bioacoustic/metadata/DCLDE_SetteArrayDepth.csv)
has one reading per second per cluster. Use the maximum of the
three seconds around the nearest UTC second, plus 1 m for possible
differences from actual receiver depth. At 00:41:44–46 the maxima
were 10.28 m front and 9.19 m rear. The resulting ceilings were
**16.167 and 14.653 ms**. All three pairs exceed them on every phone.

| Group pair | Gaps on phones 0, 1, 2 (ms) | Gaps on phones 3, 4, 5 (ms) | Required depth allowance (m) | Required error per mark (ms) |
| --- | --- | --- | ---: | ---: |
| 1 → 2 | 35.998, 35.850, 35.606 | 30.052, 29.904, 29.856 | 15.279 | 10.166 |
| 1 → 3 | 52.862, 52.682, 52.498 | 45.728, 45.552, 45.374 | 27.421 | 18.598 |
| 2 → 3 | 16.864, 16.832, 16.892 | 15.676, 15.648, 15.518 | 1.737 | 0.762 |

Phone 5 times are 58.241314, 58.271170 and 58.286688 s from file
start, in group order. The last two columns vary one assumption
at a time, keeping e at 0.25 ms or depth allowance at 1 m. They
give the threshold to clear every phone's bound, without requiring
a common physical fit.

**The last pair is sensitive.** It exceeds the ceilings by only
0.665–1.023 ms. Allow 2 m instead of 1 m, or 1 ms instead of
0.25 ms, and timing alone leaves it open. Even at the original
allowances, replacing local depths by the full minute maxima
(11.54 and 10.03 m) does the same. The other two pairs still fail
at the largest tested allowances together (+3 m, 2 ms per mark,
whole-minute maxima). This is one encounter without calibrated
individual depth or pick error bounds.

For context, 47/47 cross-group pairs in the earlier two seconds
starting at 43.25 s and 96/96 in the window starting at 57 s fail
the local rule. In one pair (44.605772 → 44.634180 on phone 5)
order reverses across the array. All others exceed the upper bound
on every phone. These counts reuse marks selected for separation.

## Could the direct click have escaped detection?

Treat each of the 29 marks as an echo. Try each of the other two
groups as the direction of a missing earlier click. Its nearest
mark supplies relative delays between phones. Search every possible
sample gap from 1.6 ms to the local ceiling on each phone while
keeping that delay pattern, allowing a further ±0.15 ms between ends.
Compare filtered 1.6 ms waveforms with their polarity reversed as
for an ideal surface return. Score a phone −1 if the earlier root
mean square amplitude is less than half the target's. Require median
signed cosine ≥0.50 on each end, so two of three phones suffice. See the [complete rule](../../experiments/phantom-echo/plan.md).

| Possible echo → direct direction | Legal / tried | Found | Planted copy recovered, full / half / full with jitter |
| --- | ---: | ---: | ---: |
| 43.25 s, 1 ↔ 2 or 3 | 0/17 | — | — |
| 43.25 s, 2 → 3 | 4/4 | 0 | 4 / 3 / 4 |
| 43.25 s, 3 → 2 | 3/3 | 0 | 3 / 3 / 3 |
| 57 s, 1 → 2 | 6/6 | 0 | 6 / 6 / 6 |
| 57 s, 1 → 3 | 6/6 | 0 | 6 / 6 / 6 |
| 57 s, 2 → 1 | 5/5 | 0 | 5 / 3 / 5 |
| 57 s, 2 → 3 | 5/5 | 0 | 5 / 2 / 5 |
| 57 s, 3 → 1 | 6/6 | 0 | 6 / 6 / 6 |
| 57 s, 3 → 2 | 6/6 | 0 | 6 / 5 / 6 |

There were **41 eligible searches on 24 marks**. All 41 failed
the amplitude test. Neither polarity gave a hit. All eight shifts of the front
triplet gave zero inverted hits. No direction repeated. Adding an inverted filtered
copy to the preceding audio recovered 41/41 at equal amplitude,
34/41 at half amplitude and 41/41 at equal amplitude with alternating
±24 microseconds timing error. All six critical trials recovered
in each condition. This check copies the noise too and only tests
the middle of each legal interval.

After seeing these vetoes we measured the largest earlier-to-target
amplitude ratio attainable on the weaker end. It reached 0.453
(44.799966 s) and at most 0.422 among the six critical searches.
Dropping the amplitude rule gave 0/41 inverted hits with maximum
0.485 and 0/41 upright hits. The eight shifted inverted counts were
0, 0, 1, 0, 0, 0, 0, 0. These null results cannot exclude a quieter
or smeared predecessor, a different direction or overlapping pulses.

## Does the closest observed pair actually look like a copy?

The local search necessarily excluded that observed predecessor.
After scoring, we compared the actual 2 → 3 marks even outside the
depth limit. We used the other 29 combinations of these five and six
marks as waveform decoys. They need not fit the real timing.

| Allowed adjustment | Inverted score | Decoys at least as high | Decoys ≥0.50 | Upright score |
| --- | ---: | ---: | ---: | ---: |
| None | −0.021 | 8/29 | 0/29 | −0.092 |
| ±0.50 ms each end, within 0.15 ms of each other | 0.351 | 9/29 | 3/29 | 0.304 |
| ±0.50 ms independently per phone | 0.351 | 12/29 | 5/29 | 0.376 |

Removing the amplitude rule leaves the joint scores and 9/29
inverted comparison unchanged. A passing resemblance alone could
also have been misleading. Some unrelated pairings score higher.

We can narrow the simple mirror explanation for these arrivals.
We cannot count animals or establish who heard whom. Both sperm
whales and rough-toothed dolphins were reported during this minute.
The next test needs known direct arrivals and reflections recorded
with synchronized receiver depths or a second array, including weak
returns and independent encounters.

## Replay and limits

NOAA Pacific Islands Fisheries Science Center (2022), [HICEAS 2017
towed array data](https://doi.org/10.25921/e12p-gj65), edited and annotated
for DCLDE 2022, NOAA National Centers for Environmental Information.
[S08](../../SOURCES.md#s08-hawaiian-array) · [metadata and reuse guidance](https://www.soest.hawaii.edu/ore/dclde/dataset/).
Accessed 27 December 2026. No separate recording licence assumed.
No raw inputs redistributed. Credit @lemonleks for array conventions,
@yesetsissenov for the catalogue and time tables, @gulldan for lag
conversion and @ZabelinK for the earlier geometry checks.

Use a fresh directory outside the repository, about 200 MiB free.
Python 3.14.4, NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1.
Review the [two pinned scripts](https://github.com/dKosarevsky/whales2human/tree/455637ea02ac822515ec08ae82dd8256a151d32c/experiments/array-phantoms)
before running. [Mirror](../../experiments/phantom-echo/mirror.py)
verifies both scripts and downloads and checks the FLAC and CSV.
[Copies](../../experiments/phantom-echo/copies.py) uses the resulting
detections. No manual scoring.

~~~sh
export OPENBLAS_NUM_THREADS=1
D=../test31
P=experiments/phantom-echo
mkdir -p "$D/parent"
base=https://raw.githubusercontent.com/dKosarevsky/whales2human/455637ea02ac822515ec08ae82dd8256a151d32c/experiments/array-phantoms
for f in detect.py paths.py; do
    curl -fsSL --retry 3 "$base/$f" -o "$D/parent/$f"
done
python3 -I "$P/mirror.py" "$D"
python3 -I "$P/copies.py" "$D"
~~~

Expect 148 linked detections, six contradictions for each critical
pair under local assumptions, the recovery counts above and 0.351
for the observed pair. Every channel had signal and none reached
the rail limit. This cannot rule out [intermittent front-phone
faults](hawaii-center.md). The first depth read omitted an adjacent
second needed at the file edge. The corrected read includes one
neighbor on each side and retains the 60 in-minute rows separately.

Codex designed and ran the analysis. Independent implementations
used rational arithmetic for timing, direct sliding dot products for
the raw searches and full offset enumeration for the closest pair.
They reproduced the results from the same audio and detector marks.
