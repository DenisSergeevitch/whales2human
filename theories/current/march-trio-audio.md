# The March 2 trio depends on one click

[T02 · Shared rhythm](shared-rhythm.md) · [Joining guide](joining-summary.md) ·
@dKosarevsky with Codex · [#3884](https://github.com/DenisSergeevitch/whales2human/pull/3884)
· 27 December 2026 · exploratory, one reused encounter

**We could not verify three callers.** We found an exact timestamp in
a second public table but no multichannel audio for these 1.506 seconds.
Of the 15 marks, the **first click of series 365** is the only one
whose removal lets two non-interleaving voices fit. It has the pulse
spacing of its assigned series. Given the recorder depth, it cannot
be a single surface echo of any of the preceding listed clicks.

This narrows the check on the original sound. An incorrect grouping
of one click still suffices if series lengths may change. These timing
constraints cannot identify the animals or show that one replied.

## Where to listen

On 2 March 2015, [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
lines 363–365, counting the header, are three five-click series on
sw15_061b in sw061b002_14375, bout 24. [#3874](https://github.com/DenisSergeevitch/whales2human/pull/3874)
found three recurring medians here after inspecting 35 raw overlaps.
Both the episode and the profile centers were already known.

| Recorder | Seconds on its own clock | What to check |
| --- | --- | --- |
| sw15_061b | 14458.0823–14459.5885971 | All 15 marks. Verify 365.1 at **14458.5681** first. |
| sw15_061b | 14426–14482 | Include flanks 344/375, 342/366 and 349/367. |
| sw15_061c | 10562–10680 | Candidate simultaneous window, including 30 s extra at both ends. |
| sw15_061a | 19382–19498 | Beyond the estimated end at 15109 s. |

The windows use the [tag clock work](tag-names.md), the
[alternative alignment](../../experiments/vertical-persistence/plan.md)
and [provisional wear intervals](../../SOURCES.md#s1821w-wear-estimates).
They identify where to search. They do not synchronize b and c or
establish that either animal heard the other.

**What is public.** The [CETI metadata, lines 812–813](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/focal-coarticulation-metadata.csv#L812-L813)
give coda 5269 (line 364) at 14458.0980000–14459.1174829 s relative
to the recorded tag-on time, exactly matching its start and duration.
The first and last click indices are 833 and 837. The [data dictionary](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md#L71-L83)
says the corresponding audio arrays are excluded. Of nine series,
only lines 342, 364 and 366 have both [metadata](../../SOURCES.md#s58b-spectral-labels)
and five [spectra](../../SOURCES.md#s182c-click-spectra). These all
belong to the middle profile. They provide no relative channel delays.
This is the same material under another identifier.

The [Jacobs et al. release](https://data.mendeley.com/datasets/msvscjgtfp/2)
has pressure and motion on the March tags. Its 30 multichannel WAVs
are from [a separate array deployment in April 2018](../../SOURCES.md#s06-depth-and-posture).
The [other detection table](../failed/wearer-clock-anchors.md)
does not reliably recover even the known coda openings. We made no
external requests. The [existing request log](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and [earlier windows](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7904809740)
should be checked before seeking more audio.

## Search of the actual waveforms

We checked the complete pinned [WhAM release, S07](../../SOURCES.md#s07-wham-clips).
Of 1,501 files (2,634 channels), 1,096 files (1,960 channels)
could contain the full pattern. The 219 stereo 120 kHz files have
a known connection to this day. The [published join](stereo-caller-label.md)
assigns 218 to lines 2–219. We reproduced all 218 durations within
two samples. The last crop ends at 7328.392 s, **7,129.691 s before**
the event. The [duplicate](stereo-bands.md) 1390 is entirely inside
1366 at frame 124500, counting from zero. Its first 92,777 frames
also equal the end of 1389. Both place it at 7200.004 s.

[Crop errors](../../experiments/s07-join-audit/README.md) motivated
a search independent of those labels. Following the question raised
by [#506](rhythm-return.md), we looked anywhere in each channel for
all three trains together. After a 2–18 kHz bandpass, take peaks
at least 2 ms apart above a threshold of 12 times median absolute
amplitude. Slide the whole pattern by one common time offset. Require
at least four of five peaks from **each** series. Reverse all fifteen
times together for a negative control.

| Tolerance | Forward files passing | Best total | Reversed files passing | Best reversed total |
| --- | ---: | ---: | ---: | ---: |
| 1 ms | 0 | 11/15 | 0 | 12/15 |
| 3 ms | 9 | 13/15 | 10 | 14/15 |

The best total ignores the per-series minimum. At 1 ms clip 1251
has 4/4/3 hits. At 3 ms the best is 840 with 4/5/4, but the
reversed pattern matches 5/5/4 in 593. In a follow-up we required
the same passing marks on both channels at one translation. Only
1307 survived forward, with 4/4/4. It maps to line 123, with the
match at 3963.024 s on the tag clock. Four survived in reverse
(593, 612, 840 and 1223). No candidate supplied a verified direction
for the target. Timing matches can arise from unrelated peaks.

**Can this search work?** At the known crop position, 214/218 mapped
calls have at least 80% of marks within 1 ms on a channel, versus
52/218 after moving the pattern 30 ms later. The first run stopped
on internal zeros in the gap columns. Taking the positive intervals
in order restores the stated count on all three affected rows.
Omitting 110, 156 and 182 gives 212/215 versus 51/215. None is a
target or a donor below.

We also placed 15 real click excerpts from clips 1206–1208 at the
target times in 40 stereo backgrounds in memory. The search recovered
40/40 at each of two amplitude settings and 0/40 without additions
at that position. This checks the search code under controlled
conditions. Faint or masked clicks, crops split across files and
time scaling remain possible reasons for a miss.

## What one surface reflection could explain

The three annotated spans intersect for 321.7187 ms. Assume each
series is intact, a source does not interleave series, and each
mark is direct or a single flat-surface return. Following the
[earlier pressure calculation on other windows](../../experiments/third-coda/paths-plan.md),
mirror the receiver across the surface. The extra path is at most
twice its depth. At a minimum sound speed of 1450 m/s and receiver
speed at most 15 m/s, the delay is at most twice depth divided by
1435. Include pressure and sampling uncertainty, 15 ms per time
difference and 100 ppm clock uncertainty.

| Extra time around pressure window | Depth upper bound | Echo lag at most | Recorded copy gap at most | Common direct span at least |
| --- | ---: | ---: | ---: | ---: |
| 1 s | 13.95 m | 19.44 ms | 34.44 ms | 287.25 ms |
| 10, 30 or 60 s | 17.26 m | 24.06 ms | 39.06 ms | 282.63 ms |

Only 363.1 with 364.1 and 363.5 with 365.2 are close enough for a
possible copy under either bound. The suffix is the click number.
Even allowing both disjoint pairs, no full series can be copied
from the other listed marks. The last mark before **365.1** is
108.8588 ms earlier. Even with the error allowance a surface copy
from that mark would require at least **67.34 m** receiver depth.
We cannot exclude a missing direct arrival, another path, echoes from
unlisted emissions, or erroneous segmentation.

## Can the clicks be regrouped?

We kept all 15 timestamps and enumerated 756,756 assignments into
three labeled rows of five, then 9,315,306 allowing three to seven
marks per row. The second count includes the first. Two voices pass
this timing test if some pair of rows can run in sequence. We also
tried deleting marks, retaining at least three per row. This extends
the [single-tag edit question](single-tag-edits.md) by preserving
three coda groups and checking their pulse support.

Require at least three readings per reassigned row within 0.05 ms
of its original median (2.6333, 3.1333 and 2.9083 ms respectively).
The costs below are unchanged without that requirement and across
exact timing and both reflection bounds. Columns are separate tests.

| Which labels are protected? | Fewest marks dropped | Fewest marks moved, sizes 3–7 | Fewest moved, five each |
| --- | ---: | ---: | ---: |
| None | 1 | 1 | 2 |
| Keep 365.1 on 365 | 3 | 3 | 4 |

- Removing 365.1 leaves 28.072 ms between 363 and the next mark
  of 365. Moving it to either other row also removes the raw overlap.
  If row sizes stay fixed, exchange it with 363.5, 364.4 or 364.5.
  These alternatives do not require changing any timestamp.
- **The costly assumption is moving a good acoustic match.**
  The pulse spacing at 365.1 is exactly 2.9083333 ms. Protect it
  and the only minimum deletion removes 363.5, 364.1 and 364.2.
  Fourteen marks lie within 0.05 ms of their assigned median.
  Protect all fourteen and no permitted reassignment passes.
  These last checks were chosen after the one-mark result.

The alternative only serializes the marked groups. It permits one
animal to give series with different measured pulse profiles.
[Known pulse errors](audio-ipi.md) and the absence of independent
source tracks prevent an animal count. Conversely, if the original
series boundaries are correct, the one-reflection model still requires
three overlapping streams. There is no independent trial here.

## Replay and limits

Run from the root with an external input directory. Tested with
Python 3.14.4, NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1 and curl.
[First plan](https://github.com/dKosarevsky/whales2human/blob/ca0e57538b6e9042833de7a11decc6bb82fc0a62/experiments/march-trio-audio/plan.md)
and [implementation details and follow-ups](../../experiments/march-trio-audio/plan.md).
The full download needs about 1.2 GB.

```sh
D=../test28
python3 -I tools/originals.py get "$D" '^experiments/inputs[.]sha256: (S19A/.*[.]csv|S06/sw15_061[abc]prh10[.]mat)$'
python3 -I experiments/march-trio-audio/fetch.py "$D"
base=https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0
curl -fsSL "$base/codamd.csv" -o "$D/codamd.csv"
curl -fsSL "$base/focal-coarticulation-metadata.csv" -o "$D/focal-coarticulation-metadata.csv"
curl -fsSL https://osf.io/download/eqvt5/ -o "$D/clickspec.csv"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/march-trio-audio/scan.py "$D"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/march-trio-audio/paths.py "$D"
```

Look for `four each forward 1 []`, `joint forward 1307`, the three
`window` lines, the guard bounds and `partitions fixed / flexible`.
No manual audio scoring. Codex designed and ran the study.
Separate programs using an integer interval sweep and dynamic
programming reproduced the search, controls, pressure limits and
minimum edits. The input files are checked against SHA-256 pins.

Credit to the Dominica Sperm Whale Project for fieldwork, Paradise
and colleagues for [S07](../../SOURCES.md#s07-wham-clips), Assayag,
Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment),
Jacobs and colleagues for [S06](../../SOURCES.md#s06-depth-and-posture),
@yesetsissenov for [S1821W](../../SOURCES.md#s1821w-wear-estimates),
and Beguš, Sprouse and colleagues for [S58B](../../SOURCES.md#s58b-spectral-labels)
and [S182C](../../SOURCES.md#s182c-click-spectra). S06 and S07 are
CC BY 4.0. Separate terms on other inputs remain unclear. No source
material or planted audio is redistributed.

The next test needs continuous raw channels on b and, if available,
c. Match the first click of 365 independently on both, inspect its
direct arrival against neighboring peaks, and follow direction and
pulse structure through the six flanks. One direction estimate or
the absence of a match cannot settle this case.
