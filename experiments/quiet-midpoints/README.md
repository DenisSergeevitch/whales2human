# Which quiet gaps would have revealed another click?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit of
[T-3589](../missed-alternates/README.md) · [Plan](plan.md) at
`55ac93f091` · [Paired cut hashes](cuts.txt) at `6980d474d5`

We committed the plan and input hashes before scoring locally. The first
calculation and independent recount both preceded the draft PR.

**Both hydrophones missed a known insertion in three of ten gaps at
half amplitude.** At quarter amplitude this happened in every gap.
A quiet midpoint cannot by itself establish that the rhythm slowed.

The old test looked for a pulse halfway across a gap about twice the
usual length. On channel 4 we reproduce 20/30 hits against 8/30 at
shifted times. Restricting to gaps with no hit on channel 1 gives 0/10
against 1/10. The [original calibration](../missed-alternates/result.txt)
found the hidden mark within 25 ms on channel 4 in 44/68 weaker cases.
Yet all 68 and all 223 covered deletions had a broad channel 1 hit. That
left zero examples of the condition under which we need a second phone.

## Put a known pulse inside the very same gap

We used the 39 eligible triples from the 10:21:38 UTC file. Ten middle
marks were weaker on channel 1 than both flanks. Channel 1 hit all ten
and channel 4 located nine within 25 ms. We copied the 100 ms around
each mark on both phones together, tapered the edges and added each pair
at the exact midpoint of each quiet gap. Both signs of the waveform were
tested to vary interference. We left the detector and endpoint rule fixed.
All mixtures were usable. None clipped under the [planned rule](plan.md).

| Amplitude multiplier | Channel 1 missed / inserted | Channel 4 recovered within 25 ms / missed by 1 | Both missed / inserted | Gaps with a joint miss |
| --- | ---: | ---: | ---: | ---: |
| 0.5, primary | 29/200 | 5/29 (17.2%) | 24/200 (12%) | 3/10 |
| 1 | 8/200 | 4/8 (50%) | 4/200 (2%) | 1/10 |
| 0.25 | 91/200 | 32/91 (35.2%) | 59/200 (29.5%) | 10/10 |

The conditional rates use different sets of first-channel misses at each amplitude.
Every channel 4 rescue also met the tighter timing check. These are
counts of constructed mixtures. They cannot estimate how often a whale
actually clicked. The shifted control stays unmodified. Its 1/10 broad
hits have no known mark to locate.

| File start UTC | Left endpoint in seconds | Both missed out of 20 at half amplitude |
| --- | ---: | ---: |
| 05:21:38 | 239.6879 | 0 |
| 08:21:38 | 476.7349 | 20 |
| 08:21:38 | 474.5193 | 2 |
| 10:21:38 | 96.7271 | 0 |
| 10:21:38 | 149.5086 | 2 |
| 11:01:38 | 449.3809 | 0 |
| 16:41:38 | 65.5455 | 0 |
| 16:41:38 | 208.3244 | 0 |
| 17:01:38 | 119.1706 | 0 |
| 17:01:38 | 148.7442 | 0 |

In the seven zero rows channel 1 caught every half-amplitude insertion.
Their original silence rules out only those exact mixtures under this
test. They give no estimate of conditional rescue by channel 4.

**Counterexample.** In the 08:21:38 file, between 476.7349 and 486.4305 s,
put the first donor (150.4892 s) at 481.5827 s with gain +0.5. Peak energies
relative to local noise reach 7.57 and 18.21. Both exceed the absolute
floor of four, but one eighth of the weaker endpoint sets thresholds of
30.94 and 40.10. This example was selected after scoring to illustrate
the unchanged rule. Only the time labels in the first output needed a
display correction (six UTC digits). No decisions changed.

## What survives removing a file?

The two 08:21:38 intervals overlap in time. Dropping that entire file
leaves two joint misses in 160 primary mixtures and four rescues among
six channel 1 misses. Dropping the donor file as a **target** leaves
22/160 joint misses and one rescue among 23. Across all six target-file
deletions the number of gaps with joint misses ranges from one to three.
With two prior single gaps required, 22/160 mixtures in two of eight gaps
escape both phones. At full amplitude all joint misses come from one gap.
See [all counts](result.txt), where a minus sign drops that file.

These are overlapping views of one reused day. Removing the donor bank
or the date leaves no test. Ten selected marks retain background, possible
echoes and the donor pair's propagation differences. Scaling pressure
does not simulate a different bearing or distance. We planted individual
beats and did not establish a sequence of alternating misses, two callers
or a listener's action. The next test needs independently marked pulses
in successive long gaps, with a known level range and direction, including
events missed on the selection phone. See the [slow click guide](../../theories/current/slow-click-summary.md).

## Replay

From the [original manifest](../missed-alternates/plan.md) download the
11 files named in [cuts.txt](cuts.txt) to a directory AUDIO outside the
repository. Run from the repository root with Python 3.12, NumPy 2.3.5,
SciPy 1.16.3 and SoundFile 0.13.1.

```sh
python -I experiments/quiet-midpoints/check.py AUDIO
python -I experiments/quiet-midpoints/verify.py AUDIO
```

[Check](check.py) uses the [parent design](../missed-alternates/check.py)
and its energy filter. [Verification](verify.py) checks 255 timing designs
in ticks and independently reconstructs selection, taper, insertion and
peak decisions using explicit energy sums and medians. It shares decoded
audio and the bandpass. All 600 trial classifications agreed
([verification output](verify.txt)). No manual selection.

[Inputs](inputs.py) checks the original LF annotation hash, full FLAC
hashes for supplied originals and the paired cut digests. We checked the
entire donor file. For the other ten we decoded selected FLAC seek blocks
by HTTP range, pinned to the NOAA object generations in column two.
Whole-file checks on those ten remain for a full-download replay. Column
three counts unique cut centers. The last column hashes each file's cuts
in ascending grid order, each center as unsigned little-endian 64-bit
followed by channel 1 then 4 as little-endian int32 from SoundFile.
The 5 s cuts keep the original noise grid. Agreement on aggregate
natural counts does not certify every sample of whole-file filtering.

**Credit.** University of New Hampshire and JASCO Applied Sciences
(2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12),
NOAA NCEI, [S-AEON2](../../SOURCES.md#s-aeon2-aeon-14-july-2023), accessed
28 December 2026. AMAR700, 14 July 2023, overlaps S-AEON and S-AEONL.
NOAA requests citation and gives no warranty. We share no sound.
[Development marks](../slow-groups-aeon.csv) by @yesetsissenov,
[T-1681](../../theories/current/slow-groups.md). Detector and prior
deletion results by @eugeneasib, [#3589](https://github.com/DenisSergeevitch/whales2human/pull/3589).
No reserved recordings were used.
