# Checking an apparent missing click on a second recorder

[Question and decision](../../theories/current/across-the-gap.md) ·
[Plan](plan.md) · [Plan commit](https://github.com/Serouce/whales2human/commit/5d471011033784c070617fb0d037c657272f4d97) ·
[Code before scoring](https://github.com/Serouce/whales2human/commit/bde97d62c61eb79fda39a460e1adcdea115f5bf1)

## Recount

Run from the repository root. Python 3 and NumPy suffice for this part.

```sh
python3 -I experiments/across-the-gap/score.py
```

Expect `supported here`. The projected time gives 1,172 hits out of 1,439
gaps, linear tempo 534, halfway 466 and the reflection 291. The comparison
is paired. Against linear there are 675 wins, 37 losses and 727 ties
(including double misses). The hypothesis required a gain of at least
five percentage points. The observed gain is **44.34 points**.

### From all anchors to the score

In both directions together there were 400,844 witness anchors, 77,238
eligible trains and 47,298 candidate links. The one-to-one rule kept
18,168. The wrong-clock counts were 675 and 719. These are opportunities
for accidental links, not a measured false positive rate. Of the actual
links, 3,841 had multiple target middles and were set aside, 12,888 had
one and 1,439 had none. Three of the 128 file pairs supplied no gaps.
The gap fraction is conditional on all the eligibility screens.

| In the 12,888 visible cases | Other recorder | Linear | Halfway | Mirror |
| --- | ---: | ---: | ---: | ---: |
| Waveform hit | 12,618 | 6,086 | 5,052 | 2,999 |
| Ordinary middle pick within 4 ms | 12,153 | 4,063 | 3,083 | 1,635 |

The 97.9% visible waveform sensitivity clears the 70% check. More windows
can pass the waveform test than contain an ordinary middle pick. The picked
time may differ and another pulse can pass. A hit in a gap has no verified
label.

### Dates and dependence

| 2019 UTC | Pairs with gaps | Gaps | Other recorder | Linear | Halfway | Mirror |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Oct 28 | 7 | 48 | 39 | 19 | 14 | 12 |
| Oct 30 | 16 | 200 | 160 | 58 | 46 | 25 |
| Oct 31 | 13 | 245 | 200 | 84 | 74 | 50 |
| Nov 1 | 13 | 168 | 144 | 69 | 67 | 45 |
| Nov 2 | 36 | 418 | 338 | 155 | 142 | 81 |
| Nov 3 | 1 | 1 | 1 | 0 | 0 | 0 |
| Nov 4 | 12 | 61 | 52 | 27 | 26 | 15 |
| Nov 5 | 16 | 204 | 162 | 79 | 70 | 44 |
| Nov 6 | 11 | 94 | 76 | 43 | 27 | 19 |

The gain was 44.03 points targeting 384 (624 vs 285 of 770), 44.69
targeting 705 (548 vs 249 of 669). The mean date gain was 49.47 points,
giving Nov 3's single case equal weight. Deleting any day left 43.26–44.98.
Dropping Oct 31 through Nov 2 together left 490 vs 226 of 608 (+43.42).
The [planned resampling](plan.md#what-could-this-study-detect) gave
41.26–47.11 points by date and 39.44–47.03 by three-day block. Neither had
empty draws. The same sources can persist across blocks.

* The 20 pairs also in #3326 gave 328 vs 142 of 426. The other 108 gave
  844 vs 392 of 1,013 in the 105 pairs with gaps. Restricting to four
  dates without such a case gave 168 vs 89 of 204. All dates remain
  previously examined material.
* When the projection and halfway windows did not overlap, the counts
  were 672 vs 215 linear, 81 halfway and 42 mirror of 840. At ±120 ms
  around the projection there were 25 earlier and 49 later hits out of
  all 1,439. Reversing the expected delays gave eight.
* The [extra dependence check](https://github.com/Serouce/whales2human/commit/deef58057e2606d86c9718cde2f6b0c93c84547f)
  was prompted by eight overlapping pairs of projected windows. Removing
  all 16 left 1,158 vs 531 of 1,423. Keeping only the first gap per file
  pair and target gave 203 vs 77 halfway of 235. Neither changed the rule.

### Where marks disappear

[This follow-up](https://github.com/Serouce/whales2human/commit/61b9ef715a751946e055f1b8ae7f5db36e16b05b)
was added after the primary scores. [gates.py](gates.py) replays the
ordinary detector. [gates.csv](gates.csv) joins on pair, target and wM.
A row names the first stage with no survivor in the projection window.
Different stages can involve different peaks. No causal assignment.

| Empty after requiring | Gaps | Hits | Misses |
| --- | ---: | ---: | ---: |
| Power above gate | 116 | 91 | 25 |
| Local maximum | 1 | 0 | 1 |
| Minimum spacing | 280 | 251 | 29 |
| Uncalibrated fit (usable) | 672 | 567 | 105 |
| Calibrated fit, SNR and correlation | 76 | 67 | 9 |
| Centroid below 4.6 kHz | 53 | 47 | 6 |
| Direction within 6° | 241 | 149 | 92 |

We then checked [which usable requirements failed](https://github.com/Serouce/whales2human/commit/d55915f162849afeb17def6cd3d807c3931a332c).
`failed` lists requirements failed by all surviving raw peaks in that
window. R is disagreement among the six delay estimates, N the raw norm
and C minimum correlation. Of 672, the split is R alone 544 (475 hits),
RC 76 (55), C alone 26 (18), RN 23 (18), RNC 3 (1). In total 646
failed R, which requires residual error below half a sample. A fixed
direction from the flanks asks a different question than estimating
six fresh delays. Overlapping sources could explain the disagreement.

`pre` marks 42 windows with an in-cone candidate before the centroid
cut. `angle` is the smallest separation in degrees from the target
anchor among surviving ordinary picks, blank if none. `clear` means no
ordinary detection in any direction in **any** of the four main searches.
This leaves 805 hits at q vs 380 linear, 336 halfway and 209 mirror out
of 938. The symmetric restriction removes ordinary picks just outside
the chosen direction. It still cannot exclude echoes.

On the original brackets, moving noise boundaries alone gave seven
ordinary picks near q. Changing only the minimum spacing gave 424, with
no overlap between those two sets. On the remaining 1,008 gaps the
gain was 43.45 points (794 vs 356).

[Counts](counts.csv) has one row per file pair and direction of transfer.
The target is the recorder on which we look for a gap. From the other
recorder count anchors, trains of five, candidate links and unique links.
`minus5` and `plus5` count unique links under deliberately wrong clocks.
Among actual links, `crowded` means more than one target middle. For one
visible middle, `seen_*` counts waveform hits and `time_*` counts whether
the ordinary pick was within 4 ms. These can disagree.

[Gaps](gaps.csv) has one row per unique link with no target middle in
the local cone. Join by pair number and target. Times are integer samples
at 16 kHz on the common clock. To look up an original file sample add
`delta * 16000` for 705 and zero for 384. For the decoded slices add
`(delta - 325) * 16000` on 705. No manual alignment.

* `wP,wA,wM,wB,wN` are the witness train and `p,a,b,n` the four target
  flanks. `at_*` holds the six proposed times. Seven hit flags include
  `reverse`, steering the opposite way at the same time as `q`.
* For q, `offset` gives the chosen peak minus prediction, `power` the
  ratio to noise, `min_corr` the weakest of the first three correlations,
  `fourth` agreement with the last channel, `clip` the saturation flag.
  Rounding for display happens after the decision.
* `below` means even the strongest opportunity in the q search failed
  the original energy gate. `shift` and `short` flag a nearby, directionally
  consistent detection under the half-second clock or shorter spacing.

## Rebuild from sound

Tested with Python 3.12.10, NumPy 2.5.3, SciPy 1.18.1 and libsndfile 1.2.2.
Use a fresh cache **outside this repository**, with about 3 GB available.
Set `SNDFILE_LIB` to the shared library file if it is not on the system
search path. Run with assertions enabled. The first command uses the public
NOAA mirror. Each subsequent step can run offline. Single-threaded BLAS is
enough for these small arrays.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/across-the-gap
cache=../blake-cache
python3 -I "$d/audio.py" "$cache"
python3 -I "$d/run.py" "$cache"
python3 -I "$d/gates.py" "$cache"
python3 -I "$d/score.py" "$cache"
python3 -I "$d/check.py" "$cache" "$cache"
cmp "$cache/counts.csv" "$d/counts.csv"
cmp "$cache/gaps.csv" "$d/gaps.csv"
cmp "$cache/gates.csv" "$d/gates.csv"
```

Compare CSV text with LF line endings. The cache holds FLAC metadata and
complete frame ranges, unsuitable for seeking as original recordings.
[Input hashes](inputs.sha256) pin the lists, header ledger and detector.
Of 191 pairs overlapping by ≥120 s, 190 pass fit, 145 also have ≥1 reported
whale on each and 128 also have the two day labels. All 256 files have
pinned headers. [Slice hashes](pcm.sha256) cover decoded, interleaved,
little-endian signed 32-bit samples with the original 24 bits left aligned.
The 128 shared intervals span 6.4 hours before edge cuts. No use of click
labels past a coverage boundary or of local track IDs as identities.

[Source SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
University of New Hampshire and JASCO Applied Sciences (2020),
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
ADEON team, NOAA NCEI. Observe the
[archive terms and citation guidance](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
Only derived checks and summaries are shared. Thanks to @lemonleks for
[whale-minutes](../whale-minutes/), @abarsegov for the [lander](../adeon/lander.py),
@wargoblin for [paired cases](../ble-missing-middle/cases.csv) and @ormeilu
for the [seek-table method](../ble-beat-loss/fetch.py) and ten overlapping
[slice checks](../ble-beat-loss/pcm.sha256). The −51 s correction is
from @alitsvin’s [T-1600](../id-twoarrays.md).

## Cross-checks

The same agent wrote both implementations. Both used the detector and
calibration in this repository. This checks the calculation on the same
sound. There was no second human adjudicator.

* The first pair downloaded in full (384 at 20191030T094618Z and 705
  at 20191030T093956Z) passed the original FLAC sample digests. Windows
  Media Foundation and libsndfile gave identical slices. Ten further
  slices agreed with the #4350 hashes. All 256 slice hashes were distinct.
* A separate enumeration using lists of local times, integer pace bounds
  and binary search rebuilt all 256 direction summaries including shifted
  clocks. It agreed on all 1,439 locators. Separate interpolation and
  direct sums also gave the same visible q and halfway counts for timing
  and waveform hits. Synthetic wavefronts checked the delay sign. Replacing
  channel four with noise left the three-channel peak in place and failed
  the last check in that example.
* The included [check.py](check.py) repeats the gap check from source
  sound. It takes the flank times as given, verifies the missing
  direction, uses exact fractions for predictions, interpolates each
  channel on a separate grid and evaluates all 129 possible peaks.
  Expected output is `1439 gaps checked across seven probes, 1172 projected hits`.
  All 10,073 hit flags and 1,439 projected peak offsets agreed.
* A separate pass over the detector rows agreed on the combinations of
  rejection criteria at the usable screen. A second calculation of the
  resampled date and block results also agreed. The
  roster and score scripts above suffice for a fresh replay. Only the
  independent waveform check is bundled from the separate calculations.
