# Can the sound outside a coda set the movement clock?

[T-429](../../theories/current/stillness.md) · [#3734](https://github.com/DenisSergeevitch/whales2human/pull/3734)
· [plan before scoring](https://github.com/ormeilu/whales2human/blob/ee9f0698353d960f185ed13b9d6fb8bfc8baea60/experiments/flank-clock/plan.md)
· @ormeilu with Codex · 27 December 2026 · exploratory

**No stable offset on 061b.** Four short low-frequency sounds outside
the marked calls survived the screen. Acceleration peaked three samples
late for the first two, three samples early for the last two. Neither
edge of the search is an estimate of channel delay.

On this one tag the adjusted rotation rank rose from **47.67% to 50.18%**
when the movement windows started three samples earlier. Repeating the
matching at that shift gave **48.45%**. Thus a small reversal on fixed
comparisons disappears when prior movement must still match. No measured
correction to the [14-date result](../../theories/current/stillness.md)
follows. The [movement question](../../theories/current/listener-summary.md)
remains open.

## Four possible knocks

All views belong to 2 March 2015 off Dominica, including 061a/c and the
S01 dialogues. Only 061b enters. [#2946](../../theories/failed/wearer-rotation-match.md)
links 218 of 219 stereo crops to rows by order and length. No independent
hardware timestamp comes with that join. Each crop gives half a second
at either end. We discarded clips 1257 and 1335 for [missing marks](../../theories/current/ending-sound.md).
Of 12,960 possible centre bins on 216 clips, the padded spans of **all**
1,270 listed rows on this tag ruled out 6,784. None of the rest failed
clipping. Another 6,121 lacked a joint peak, 42 missed the power ratio
and nine failed the low versus high band test. Four survived spacing
and sensor coverage. Overlapping audio makes the bins dependent.

The numbers below average the size of the second difference of tag
acceleration relative to its local median, first within REC, then over
RECs. Zero means the nearest movement sample to the sound. Positive
moves the sensor read later. The controls displace the sound times within
the same recording before reading any acceleration.

| Sound times | −300 ms | −200 | −100 | 0 | +100 | +200 | +300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| As joined | 1.212 | .721 | .879 | .611 | 1.115 | 1.298 | 1.556 |
| 17 s earlier | .775 | 1.026 | .789 | 1.043 | .982 | 1.015 | 1.140 |
| 17 s later | .628 | .953 | 1.066 | 1.217 | 1.055 | 1.466 | .931 |

Clips 1276, 1320, 1326 and 1360 span three REC labels (513, 3872
twice, 7071). We required ten events in four blocks, a unique interior
peak above both displaced maxima and the same peak in either half
and after each block omission. Dropping 513 or 7071 leaves the maximum
at +300 ms. Dropping 3872 moves it to −300 ms. A second local calculation
using Python's wave reader, SciPy FFT and successive differences recovered
the same clips and all 21 cells to four decimals.

Even a joint peak could be water noise, an echo, a missed call or a
disturbance of the tag itself. Neither a mechanical origin nor a direct
path is established. The channels' filters, drift and travel time to the
whale remain unresolved. These peaks never count as responses.

## Does the 2–4 second dip depend on the clock?

The [plan](plan.md) replays the first stillness comparison at the first
marked click of a putative outside caller. B is the putative wearer.
We first freeze all sets from the published clock. Move both call and
control measurement times together by whole 10 Hz ticks, including
the earlier five seconds. Compare the rotation rate between seconds
2 and 4 after the mark to the nearby controls, after subtracting the
earlier mean on the log scale. Each call contributes the share of its
controls it outranks, with half credit for ties. Below 50% favours less
rotation. The two plain columns omit the subtraction. Rebuilding also
moves the measurements used to match earlier rotation, depth and vertical
direction. This is a retrospective comparison conditioned on subsequent
wearer marks. It cannot issue a forecast at the first click.

| Sensor shift | Fixed adjusted | Plain after | Plain before (−4 to −2 s) | Fixed tag axes | Ties / changed¹ | Rebuilt calls / controls | Rebuilt adjusted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| −300 ms | 50.18% | 49.07% | 51.53% | 50.07% | 12 / 19 | 124 / 684 | 48.45% |
| −200 | 49.08% | 48.67% | 53.45% | 49.04% | 13 / 17 | 126 / 679 | 47.84% |
| −100 | 48.91% | 48.66% | 53.71% | 48.54% | 13 / 10 | 132 / 696 | 47.31% |
| 0 | 47.67% | 48.62% | 52.51% | 47.67% | 13 / 0 | 123 / 673 | 47.67% |
| +100 | 47.03% | 47.72% | 52.54% | 47.16% | 10 / 12 | 128 / 678 | 47.72% |
| +200 | 46.29% | 46.51% | 52.88% | 46.29% | 8 / 15 | 128 / 684 | 47.18% |
| +300 | 46.38% | 45.14% | 55.98% | 46.38% | 12 / 24 | 129 / 693 | 48.66% |

¹ Of 123 fixed calls, ties are call ranks exactly at 50%. Changes include
moving to or from a tie relative to zero. At −300 ms six switched strictly
across half. S19A line 706 moved from 5/7 to 2/7, line 819 from 1/3 to
2/3. Plain after stayed below plain before throughout. The adjusted
all-shifts prediction failed at one endpoint, also using raw tag axes
to guard against [posture drift](../../discoveries/drifting-posture.md).
The parent quaternion calculation and separate ZYX rotation matrices
gave identical adjusted ranks on every fixed set and shift.

Of 863 outside starts with at least three clicks, nine entered the earlier
study's comparison on this tag. Their 13 s exclusion left 836 starts at
every shift. At zero we lost 324 to wearer starts, 82 to spacing and 307
to insufficient matches. All 123 retained sets had complete measurements.
The 673 controls count uses, not unique observations. At −300 ms dropping
one REC gives 47.66–51.74%, against 41.89–49.69% at zero. The coarse label
sw061b00 alone pools 97 calls. Labels do not establish independent bouts.
Dropping the date leaves nothing.

**After scoring** we isolated the 97 calls shared by the zero and −300 ms
sets. At −300 ms they scored 49.26% with the old controls and 49.00%
with new ones. Restricting the calls alone removes the reversal. A
different restriction, the 18 of 123 calls linked to stereo crops,
gave 52.18% at zero and 45.46–53.98% over the grid. The four candidate
sounds cannot calibrate all 123 calls across the deployment.

A shift of .3 s is a sensitivity check from [#1820](../../theories/failed/click-edge.md),
not a documented latency. Shared activity, earlier turning, selective
annotation, masking and uncertain local roles remain possible explanations.
The next test needs continuous audio, known filter delays and independent
synchronization impulses early and late on each tag. Freeze the clock
before scoring localized calls on new pairs.

## Replay

Follow [#2946's download instructions](../wearer-rotation-match/README.md)
through the download loop only. Use its external directory D. Run from
the repository root with NumPy and SciPy (tested on Python 3.14.6,
NumPy 2.5.5 and SciPy 1.18.1).

```sh
python3 -I experiments/flank-clock/check.py "$D"
```

[Code](check.py) checks all 221 SHA-256 values before analysis and
prints the four clips, scores, exclusion counts, omissions and each
fixed call's rank numerators in shift order. No manual scoring.

- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024),
  Mendeley v2, CC BY 4.0, sw15_061bprh10.mat. [Motion hash](../heard-call.sha256).
- [S07](../../SOURCES.md#s07-wham-clips), DSWP recordings released by
  Paradise et al. (2025), a2e5d6d, CC BY 4.0. [S19A](../../SOURCES.md#s19a-retagged-deployment),
  Assayag, Gero, Paradise and Diamant (2026), DSWP retagging aab40e2,
  separate file terms unclear. [Hashes](../stereo-caller-label.sha256).
  No source audio, sensor samples or annotation tables redistributed.
