# A pulse can pass on all four microphones from two directions 6° apart

T-4896 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The mast favored the earlier direction over its mirror on 53 of 65
searches in apparent gaps.** For 48 searches all four microphones
favored the earlier direction in turn and the peaks lined up. **45 of
those 48 also passed at a direction 6° away**, twice the radius of
the sector under study. That includes all 13 accepted searches without
a nearby catalogue mark. This check can distinguish two sides while
leaving the source of a particular pulse uncertain.

[Plan](plan.md) · [Main counts](results.txt) · [Later plan](sector-plan.md)
· [Alternatives](sector.txt) · [Independent calculation](verify.txt)
· [Open question](../../theories/current/arrival-check.md)

## Why compare mirror images?

At Blake Escarpment [@raphaelorlev's #4683](https://github.com/DenisSergeevitch/whales2human/pull/4683)
used one recorder to predict when a second one might hear a pulse
during a four-second gap in a direction of interest. The second had
four hydrophones. Of 65 predictions, 56 had waveform support, four
also passed a separate direction check and two of the four lacked
a nearby listing. [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4683#issuecomment-8179353904)
showed that a shift of one sample in the direction fit cost both
unlisted candidates their classification.

Take three hydrophones at a time. A plane wave from the earlier
direction u and its mirror w in their plane give **exactly the
same delays on those three**. If the fourth is off the plane, it
can distinguish the two without having chosen the peak. With v a
unit normal, c the centroid of the three, r a sensor position
and d the arrival direction, the offsets in samples are

```text
w = u − 2(u·v)v
t(r,d) = −(16000/1500)(r−c)·d
t(r,w) − t(r,u) = 2(16000/1500)((r−c)·v)(u·v).
```

The first dot product in the difference vanishes for each retained
sensor. Even a nearby source and its exact mirror have equal ranges
to those three sensors. The calculation here uses plane waves.
For the main comparison, sensors 2, 3 and 4 form the base. Holding
out the mast (sensor 1) asks which side of that base the wave favors.
The base is tilted 1.7°. Its mirror is a geometric alternative. An
actual bottom reflection would depend on the seabed slope and source
position. A surface return can arrive from above just like a direct
pulse, and our comparison cannot separate the two.

## What was measured

Start from the [published probes](https://github.com/raphaelorlev/whales2human/tree/7fa1a12b5fb94c987165f10a1fd3f359cfe83e9b/experiments/gap-sound).
For each probe the earlier direction was measured on AMAR705.
AMAR384 supplied the time, transferred using the earlier offset.
The roster is retrospective. We kept every probe. We picked a new
peak on three channels within 15 ms of that time. The held-out
sensor contributes to the **original catalogue selection and
clipping veto**. Its waveform never chooses the new peak in its own
comparison. The [plan](plan.md) specifies every delay, window,
threshold and exclusion.

At the chosen peak, predict the held-out waveform with the sum
of the three aligned traces over 32 samples. Let A and B be the
squared normalized dot products under the earlier direction and
the mirror. Each is the fraction of the respective held-out segment's
energy fitted with one gain of either sign. Award +1 for A ≥ 0.25
and A−B ≥ 0.10, −1 for the reverse, and zero otherwise, including
all failed screens. The two directions use the same three traces.
Changing to a new face selects a new peak.

## Primary test

Of 40 apparent gaps over ten reused UTC dates, 22 on 20 recordings
over eight dates had eligible times. The other 18 abstained.
Each supported gap receives the mean of its votes, then we average
the gaps equally. This prevents long trains dominating the score.

| Mast held out | Earlier direction | Mirror | Tie or failed screen | Mean vote across gaps |
|---|---:|---:|---:|---:|
| Earlier visible checks | 276 | 0 | 31 | — |
| Predicted time | 53 | 1 | 11 | +0.6975 |
| 120 ms early | 5 | 3 | 57 | +0.0341 |
| 120 ms late | 5 | 9 | 51 | −0.0816 |

The margin above the highest of zero and both shifted means was
**+0.6634** against +0.15 required. Leaving out a date gave +0.5730
to +0.7462 and leaving out a file gave +0.6339 to +0.7426. On
6 November alone there was no advantage. The visible check gave
276/307 wins (89.9%, minimum 70%). The planned rule passed.
These are sensitivity ranges on reused observations.

* The earlier direction had positive instrument z on 62/65 gap
  probes. Four probes had less than half a sample between the two
  mast predictions. In a descriptive calculation after scoring,
  61 pairs of directions straddled the calibrated horizontal with
  the earlier one above it. The mast favored that upper alternative
  in 51, the lower in zero, and gave ten ties.
* Moving the correlation window one sample either way kept 275/276
  visible wins at both offsets. The gap margin was +0.6634 one
  sample earlier and +0.6725 later. Requiring positive correlation
  gave +0.6733. The primary rule permits inverted polarity.
* For the 18 predictions without any catalogue mark within 15 ms,
  the mast favored the earlier direction 14 times and tied four.
  No coda prediction was in this subset. The sole eligible coda
  probe, number 11, won on sensors 1 and 2 and tied on 3 and 4.

## How far does agreement go?

Repeat the procedure holding out each of the other sensors. For
a four-way win require all four votes to be +1 and the four chosen
centres to span at most 16 samples (1 ms). The four calculations
share channels, time predictions and background.

| Probe group | All four votes positive | Also within 16 samples |
|---|---:|---:|
| Earlier visible | 262/307 | 249/307 |
| Gap | 49/65 | 48/65 |
| Gap without nearby listing | 13/18 | 13/18 |
| Gap, 120 ms early | 0/65 | 0/65 |
| Gap, 120 ms late | 0/65 | 0/65 |

For probes **168 and 220**, the two candidates discussed in #4683,
all four votes stayed positive moving the correlation window one
sample either way. The signed correlations on the mast were 0.8365
versus 0.2783 and 0.8778 versus −0.2648. The two mast delays differed
by 1.1602 and 2.0981 samples respectively. This checks a coarser
distinction than the earlier 3° direction fit. The sensitivity of
that fit still matters.

### A counterexample to the narrow reading

After seeing those votes we [fixed a specificity test](https://github.com/weals-theater/whales2human/commit/bf154339cc5e5dd6d501eadfd4daa350a0512649).
For each accepted probe test eight directions on a circle of radius
6° about its original direction. Use the **same alternative on all
four faces**. First retain the original four indices and recompute
all delays, interpolated waveforms and votes. Then require a repeat
win with a fresh search under that same alternative, again within
a 16-sample span and at most 16 samples from each original centre.

| Four-way wins | At least one alternative at fixed indices | Also passes after new search |
|---|---:|---:|
| Visible | 249/249 | 249/249 |
| Gap | 45/48 | 45/48 |
| Gap without nearby listing | 13/13 | 13/13 |

Deleting one of seven represented dates gave 91.67–96.77% among
gap wins. There are eight chances per probe. Even one common rotation
around each local axis (a = 45° in the [plan](sector-plan.md),
selected for discussion after scoring) passed both checks in 44/48
gap wins and 13/13 unlisted wins. **Each alternative is 6° from the original direction.** The 45°
value locates one point on that circle.

* For 168, four alternatives passed both checks. At a = 45° all
  four picked indices stayed fixed. The smallest A−B was 0.1822.
* For 220, three passed. At a = 45° only the mast test's peak moved,
  by two samples. The smallest A−B at fixed indices was 0.4007.
* Passing the rule need not improve the fit. Only one of 48 gap
  probes and two of 249 visible probes admitted a passing alternative
  with A at least as large on every face at the fixed indices.
  The gap example was **39**, a listed probe on 28 October.
  At a = 270° the changes in A for held-out channels 1 to 4 were
  +0.1883, +0.0739, +0.0068 and +0.0189.

Neither alternative proves an arrival from outside the cone. These
are counterexamples to assigning a pulse to a 3° sector solely on
the basis of four positive comparisons. They leave the original
timing result and the two hypothetical insertions in #4683 intact.
No source table changed.

### Does the alternative need a different peak?

[@abarsegov's independent reading](https://github.com/DenisSergeevitch/whales2human/pull/4896#issuecomment-8181922836)
of the published tables identified **four** alternatives for 168
and **two** for 220 for which no sensor's peak moves, even on
rescanning. We repeated this stricter test on the recordings for
every probe after recording a [local plan](fixed-plan.md). The
numbers for these two probes and the original 16-sample results
were already known. This extension is exploratory.

Require every rescan index to equal its own original index exactly.
All other sector rules stay fixed. At least one alternative remains
for **33/48** gap wins, **11/13** without a nearby listing, and
**224/249** visible controls. Both gap fractions exceed the planned
one half. Omitting any one represented date gives 28/42 to 30/42
for gap wins and 7/9 to 10/11 for unlisted wins. The zero-shift
alternatives for 168 are at 0°, 45°, 90° and 315° around the ring.
For 220 they are at 180° and 225°. The nominal minimum differences
of squared correlations are 0.284552 on channel 3 and 0.553253
on channel 2 respectively. Selection of a different sample is
unnecessary for these ambiguities. Both edits remain hypothetical.

Run `python -IB fixed.py "$TABLES" "$AUDIO"` as below. Compare
[fixed.txt](fixed.txt) for all dates and counts. As a separate
check, in a temporary copy of [verify.py](verify.py) replace
`if new and max(abs(u-v) for u,v in zip(base,new[0]))<=16:`
with `if new and base == new[0]:`. The resulting counts also agree.

## Inputs and replay

All ten dates and both views were used in [#4679](https://github.com/DenisSergeevitch/whales2human/pull/4679)
and [#4683](https://github.com/DenisSergeevitch/whales2human/pull/4683).
The latter reports 31 files overlapping [#4624](https://github.com/DenisSergeevitch/whales2human/pull/4624).
Six AMAR705 timestamps also occur in the full [#4559](https://github.com/DenisSergeevitch/whales2human/pull/4559)
panel. No new independent dates. We reproduce the measurement
from the published roster and original audio. The clock alignment,
calibration and earlier gap selection come from the parent studies.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
ADEON team, [ADEON Raw Passive Acoustic Data, NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
NCEI access and citation terms apply. Accessed 29 December 2026.
Credit @lemonleks and @sergey-nechaev for the detection tables and
coda inventory, @abarsegov for the array methods, @eugeneasib for
timing, @Serouce for the waveform comparison, and @raphaelorlev for
the roster and checksums. Only original programs and summaries here.

From this directory use Python 3.12, NumPy 2.3.5, SciPy 1.16.2,
SoundFile 0.13.1 and libsndfile 1.2.2, assertions enabled.
Set TABLES and AUDIO to directories outside the checkout. Download
the [four input files](plan.md#fixed-inputs-and-exclusions)
and the 35 four-channel FLACs (914,433,452 bytes) as follows,
or reuse verified copies. No source program needs to be executed.

```sh
set -eu
mkdir -p "$TABLES" "$AUDIO"
base=https://raw.githubusercontent.com/raphaelorlev/whales2human/7fa1a12b5fb94c987165f10a1fd3f359cfe83e9b/experiments/gap-sound
for name in cases.csv probes.csv audio.sha256 objects.csv
do
  test -f "$TABLES/$name" || curl -fsSL "$base/$name" -o "$TABLES/$name"
done
root=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio
while read -r digest name
do
  test -f "$AUDIO/$name" || curl -fsSL "$root/$name" -o "$AUDIO/$name"
done < "$TABLES/audio.sha256"
python -IB audit.py "$TABLES" "$AUDIO"
python -IB sector.py "$TABLES" "$AUDIO"
python -IB verify.py "$TABLES" "$AUDIO"
```

Expected outputs in order are [results.txt](results.txt),
[sector.txt](sector.txt) and [verify.txt](verify.txt).
[roster.py](roster.py) checks all SHA-256 digests and joins the
two input tables. One file has no probes. [audit.py](audit.py)
filters in blocks and uses normals from cross products.
[summary.py](summary.py) gives each supported gap one vote.
[sector.py](sector.py) evaluates the later alternatives.

[verify.py](verify.py) shares only input checks and roster parsing.
It decodes 24-bit samples as float32, filters each channel separately
in double precision, solves the face offsets from the triangle
intercepts, interpolates on a local grid, and uses sliding sums.
For the alternatives it steps in azimuth and elevation directly.
It agrees on the main margin, all 2,008 peak indices and votes
including adjacent windows and polarity checks (matching SHA-256),
the full alternative counts and both candidates' successful angles.
Both implementations use the same software libraries and recordings.
No new human annotation or independent field replication.
