# T-3991 · Pairing pulses without a fitted filter

[What failed in the field](../../theories/failed/phase-products.md) ·
[#3991](https://github.com/DenisSergeevitch/whales2human/pull/3991) ·
27 December 2026 · Performed by: @weals-theater with OpenAI Codex

We chose the [first test](plan.md) after reading the failures
in [T-603](../../theories/failed/click-permutation.md), the fixed
and drifting filters of [@SeiOkami](../../theories/current/shared-echo-path.md),
[@alitsvin’s alignment test](https://github.com/DenisSergeevitch/whales2human/pull/3710)
and [@wargoblin’s field results](../ble-missing-middle/echoes.md).
The [simultaneous channels](controls-plan.md) and [added noise](noise-plan.md)
are later diagnostics on the very same observations. Each plan was
committed before computing its own scores.

## Why it works in the ideal case

Use [features](score.py) on two arrays `x, y` of the same shape
(clicks, samples, channels) in a proposed order. For three clicks
use `features(x, y, [(0,1),(0,2),(1,2)], (0,1,2))`. Repeat for
every permutation of y. The first output is Q. The last is ordinary
absolute normalized correlation, maximized over integer lags with
the full norm on both sides. Choose the comparison group and handle
unusable windows before looking for a winning permutation.

Let the signal spectra of emissions i and j be Sᵢ and Sⱼ. At angular
frequency ω assume complete, noiseless waveforms with

```text
Xᵢ = aᵢ exp(−iωtᵢ) H Sᵢ
Yᵢ = bᵢ exp(−iωuᵢ) G Sᵢ
```

and likewise for j, with arbitrary nonzero signed gains and the
same H and G. The i inside exp is the imaginary unit. Then
U = XᵢYⱼ and V = XⱼYᵢ both contain H G Sᵢ Sⱼ. At supported bins
their ratio is a constant amplitude times a linear phase ramp.
Consequently the magnitude vectors are proportional, so their
cosine M is 1. The phase of Z = U conj(V) steps by the same amount
between any two bins at a fixed separation d.

For each positive d sum Z[k+d] conj(Z[k]) before taking its
magnitude. The triangle inequality bounds this by the sum of
individual magnitudes, with equality here. Add the bounds over d
and divide to get P = 1, hence Q = MP = 1. This needs nonzero norms
and at least two supported bins. The [plan](plan.md) specifies the
bins and equations. Q averages the **products** over click pairs
and channels. Multiplying the two averages can give a different answer.

The [test](check.py) checks this with different filters and gains.
It also repeats one random pulse on the left and a different pulse
on the right. Every permutation now contains the same two templates
in U and V, giving Q = 1 on all six false pairings. P is insensitive
to constant phase and can be uninformative when few frequency pairs
share a separation. Truncating or tapering a shifted pulse can change
its spectrum. Real paths need not be stationary. Q has no universal
pass threshold.

## Controlled mixtures

One [S07](../../SOURCES.md#s07-wham-clips) deployment, sw061b,
2 March 2015, including overlapping clips and S19A reannotations.
All 219 WAVs passed their hashes. Exact stereo overlap gave 71
edges and 150 components. Clip 1390 lacked a mapping. Seventy
others lacked four suitable patches. We used the first qualifying
donor from each of 100 eligible components. Each of 200 pairs
scored in both panels. Replaying [T-3118](../recheck-shared-echo-path/score.py)
gave the expected 200 and 50 wins for the shared filter, 198 and
197 for the relaxed local comparison.

Each cell gives **fixed / drift**. In the first three rows count
paired credits for the true candidate out of 200. All magnitude-only
reversal comparisons tied, earning half. No other paired ties.
The last four rows count accepted scenes, each out of 200.
Cutoffs use the 155th largest fixed-path true score among the 193
pairs sharing neither component.

| Comparison | Q | Magnitude M | Phase P | Correlation |
| --- | ---: | ---: | ---: | ---: |
| Wins over different clip | 200 / 200 | 200 / 200 | 200 / 200 | 198 / 197 |
| Wins over swapped late returns | 200 / 200 | 200 / 200 | 194 / 196 | 173 / 171 |
| Wins over reversed samples | 200 / 200 | 100 / 100 | 200 / 200 | 200 / 200 |
| Accept true | 157 / 158 | 159 / 164 | 159 / 159 | 157 / 159 |
| Accept different clip | 7 / 10 | 5 / 6 | 20 / 19 | 84 / 84 |
| Accept swap | 90 / 93 | 73 / 77 | 99 / 103 | 151 / 153 |
| Accept reversal | 0 / 0 | 159 / 164 | 0 / 0 | 2 / 2 |

All 100 omissions of one donor on either side leave Q at 196/196
in each contrast. The advantage over M on reversal stays at 50
percentage points, clearing the planned gates. Correlation too
recognizes the reversal. A donor change means a different input
window. Whale identity is unknown.

## Field order

From [67 matched pairs](../ble-missing-middle/echo-pairs.csv),
24 lack at least one remeasurement. T-3326 reported losses in 23
E and one D. No further losses in any analysis. The 43 remaining
comparisons use 13 file pairs on five already examined Blake dates.
T-3326 used [T-2986](../../tools/whale-minutes.md) and selected for
linked tracks in D and possible surface images in E. Prior bearing,
tilt, level and timing selection still matter. The 384 recording
on 11 November is unclassified in the fault screen. Signals can recur
in more than one match. There is no independent date split here.

Count unique correct orders under Q in the original check and in the
later cross-station check. Each cell gives **E / D**. For example
X–X compares track X at 384 with that track at 705.

| 2019 date | Matched | X–Y on the two instruments, scores averaged | X–X across instruments | Y–Y across instruments |
| --- | ---: | ---: | ---: | ---: |
| 28 Oct | 1 | 0 / 0 | 0 / 1 | 0 / 1 |
| 1 Nov | 20 | 6 / 5 | 17 / 12 | 4 / 16 |
| 2 Nov | 11 | 2 / 1 | 11 / 10 | 1 / 9 |
| 5 Nov | 9 | 5 / 4 | 8 / 6 | 5 / 8 |
| 11 Nov | 2 | 0 / 0 | 1 / 2 | 0 / 1 |

For the original X–Y question, equal-date E / D percentages were
20.75 / 15.71 for Q, 22.97 / 9.67 for M, 17.94 / 18.93 for P and
13.48 / 14.90 for correlation. Reversing each Y leaves M unchanged.
Using Q on 384 alone gave 9 / 9 hits, 705 alone 13 / 12.

With E and D equally weighted, the later X comparison on adjacent
channels gave 98.59% against 49.65% 32 ms earlier, a 36.17–54.92
point lead deleting one date. X across stations gave 74.15% against
18.23% for the original X–Y comparison, a 49.44–62.95 point lead
on deletion. Both diagnostics exceeded their targets. For X across
stations P alone reached 76.94%, M 51.88% and correlation 44.53%.
There is no consistent advantage of the product over both factors.

## Adding local background after seeing these differences

Following the [noise plan](noise-plan.md), power in the marked
window exceeded the local median by 13.08 dB in the middle case
for Y in E. It exceeded it by 19.46 dB for X in E and 18.86 dB
for Y in D. This median uses 258 windows per group. Added background
changed 231 and 225 of those linked windows respectively, replacing
none completely. Averaging the 32 offset and sign combinations gave
27.21875 and 29.8125 order credits out of 43. Counting matches by
date, the loss was 19.30 and 17.27 points, 15.92–24.12 and
10.66–21.95 deleting a date. The fractions of the gap closed were
40.33% and 27.33%. Rotating the three target levels on 705 changed
these to 43.24% and 28.47%. None reached half. The added sound can
itself contain pulses. We cannot reconstruct the actual interference.

## Replay

Run from the repository root. Tested with Python 3.12.14, NumPy
2.3.5 and SoundFile 0.13.1. Keep inputs outside the repository.
Use `-` to skip a panel for the first two commands or `- -` for
the ideal test alone in the second.

```sh
python3 -I experiments/phase-products/score.py S07 FLAC
python3 -I experiments/phase-products/check.py S07 FLAC
python3 -I experiments/phase-products/controls.py FLAC
python3 -I experiments/phase-products/noise.py FLAC
```

- S07 contains [1204.wav through 1422.wav](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
  from the Dominica Sperm Whale Project via Paradise et al., WhAM
  ([S07](../../SOURCES.md#s07-wham-clips), CC BY 4.0). Check
  [pins](../stereo-caller-label.sha256). The program checks
  [T-3118’s generator](../recheck-shared-echo-path/score.py)
  before using it.
- FLAC contains the 26 original four-channel 16 kHz files of
  [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
  Credit University of New Hampshire and JASCO Applied Sciences,
  the ADEON team and NOAA NCEI. See the ledger for NCEI terms.
  Use [T-3326’s paths](../ble-missing-middle/replay-echoes.md#blake-escarpment)
  and [pins](../ble-missing-middle/audio.sha256) with [additional
  pins](../ble-missing-middle/echo.sha256). Retain each pair with
  all raw cells filled in both rows. For each station s use
  `AMAR{s}.{file_s}.flac`, with file_s from file384 or file705.
  No audio included.

[Output](results.txt) includes method-level counts, single stations,
deletions and the 30 pairs retained without repeated marked windows.
The time-domain convolution check agrees within 1e−10 on the original
and follow-up order scores. A separate Codex agent starting from
the plans and worksheet reproduced the primary and across-station
rates with a direct DFT matrix. Re-reading the slices and mixing by
the equivalent ratio of background and pulse gains reproduced all
four noise totals. These are checks on the same inputs.
