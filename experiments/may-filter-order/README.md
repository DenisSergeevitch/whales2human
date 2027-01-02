# A fixed short filter improves similarity but loses click identity

[T-5036](../../theories/failed/may-filter-order.md) · @wargoblin with OpenAI Codex · 29 December 2026 UTC

Exploratory, one seven-position sequence on two S04 recorders,
20 May 2018. [#485](https://github.com/DenisSergeevitch/whales2human/pull/485)
and [#1451](https://github.com/DenisSergeevitch/whales2human/pull/1451)
previously studied this sequence. A local recheck also suggested later,
weaker arrivals about 52 ms after the pulses in line 7. We knew plain
waveform matching was poor. **Learning a filter on three preceding pairs does not
recover the next three individual matches.** The filter improves
the mean similarity, but an incorrect cyclic permutation beats the
assigned order on each recorder. This does not resolve echo versus
another emission.

## What was hidden

[Plan including the synthetic controls](plan.md). We knew the
timing, the two selected views, the clipped b19 first peak and
earlier shape failures before fitting. Only the early line 7 marks
enter this new calculation. The a15 line 8 marks and late pressure
on the other recorder are never used to place the local late peaks.
Fit separately on each recording. Skip the first pulse on both.
For positions 2–4 locate the strongest 43-sample late window at
52.5 ±4 ms from the local early center and fit linear delay drift.
On positions 5–7 use only the extrapolated delay ±1.5 ms to locate
each late packet before comparing any waveform proposals. The largest
deviation from forecast is 40 ticks (0.667 ms). Within a query every
donor uses exactly the same late packet. No clipped primary block.

Learn a shared 61-tap linear filter on centered voltage at each
receiver. Use ridge regression with alternating time and sign
alignment on the training pulses. Measure absolute normalized
correlation over a fixed 181-sample window, allowing ±30 ticks of
shift for **every** proposed donor, including wrong ones. Scores
therefore allow last-step sign and lag adjustments. They do not
measure signed waveform prediction at a prespecified sample.
The [full specification](plan.md) covers normalization, filter
starts, search windows, ties and artificial controls.

## Held positions 5, 6, 7

| Device | Plain | Learned, own | Training mean | Best wrong assignment | Best cyclic shift | Own rank / 6 | Own donor wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| a15 | .4151 | .6505 | .5419 | .6834 | .6769 | 6 | 0/3 |
| b19 | .4169 | .5030 | .5298 | .5066 | .5066 | 4 | 1/3 |
| Equal-weight joint scores | .4160 | .5767 | .5359 | .5923 | .5881 | 6 | 1/3 |

On a15 the late fifth pulse scores .5310 with early pulse five
and .6499 with seven. On b19 donor seven wins all three queries.
Both channels give higher **training** scores to at least one wrong
permutation of the three prefix associations. Compare [all training
orders](training.tsv), [each donor and query](matrix.tsv) and
[localization errors](centers.tsv).

No variant passes the rule of every own donor winning, mean score
above the common template and unique best assignment. With no lag
allowance the joint rank is 3/6. Filters of 21 and 121 taps both
give 5/6. Taking the first three as prefix (omit b19 first) gives
7/24 on the remaining four. Including the clipped first waveform
in the four-position prefix gives 5/6. [Full table](real.tsv).
Ranks describe these particular permutations. In the equal-weight row,
a win means the diagonal of the averaged matrix beats both alternatives
in its row. The primary decision checks each recorder separately.

## Can this method work here?

We added artificial delayed copies of the real early pulses to
24 nearby background arrangements. Keep waveform level, arrival
schedule and background fixed when substituting a wrong donor.
Refit timing and filters from the artificial prefix each time.
The gate must pass separately on **both** recorders.

| Planted late waveform | Joint passes / 24 |
| --- | ---: |
| Stable response at measured level | 16 |
| Held donors rotated by one, scored in original order | 0 |
| Same held donor repeated | 0 |
| Signs changed on held 5 and 7 | 19 |
| Held tap spacing doubled | 0 |
| Stable response at one tenth amplitude | 7 |
| Quiet rotated or quiet repeated | 0 each |

The rotated correspondence itself was recovered on 16/24. Under
the stationary condition a15 recovered 23/24, b19 16/24. The control
met its prespecified 12/24 minimum and maximum of 2/24 in each negative
class. The simulated filters were chosen within the fitted family.
Doubling tap spacing defeated recognition even though the same donor
was retained. One quiet trial per arm exceeded its local buffer on
timing extrapolation. The first attempted calculation stopped on
this error. The [dated amendment](plan.md) counts those trials as
failures. [Every comparison](planted.tsv) · [Counts](controls.tsv).
Nearby backgrounds overlap and are not certified silent. These
are artificial stress tests on this one train.

## Two further challenges

**No phase.** After the first failure, [apply a constant correction
per band](spectrum-plan.md) learned from positions 2–4 to predict
late log power across 2–20 kHz. Smaller RMS dB error is better.
On a15 the corrected error is 4.76 dB vs 3.97 for the common
late spectrum, on b19 5.94 vs 4.63. The correct donor wins on 1/3 and
2/3 targets, respectively. Neither recording passes the full test.
The bandwidth sensitivity fails too. The spectrum rule passes the
planted-control criterion. Stable copies pass jointly in 14/24
backgrounds (a15 23/24, b19 14/24). Rotations and repetitions
each pass jointly in 0/24.

**Correction, 29 December 2026.** [The initial calculation](https://github.com/wargoblin/whales2human/blob/b678e591578e33064db5ce55d9ffae8b702d3d9e/experiments/may-filter-order/spectra.tsv)
counted 0/3 on each tag and 4/24 jointly for stable copies. As
flagged in review, replacing a donor's own entry by −1 when taking
the best alternative imposed a hidden 1 dB cutoff on negative RMS
scores. We now exclude that cell with negative infinity. Replaying all
four inputs changes the spectral win counts and synthetic gates.
The individual scores, rankings, primary waveform results and
failure on the real sequence are unchanged.

Cross-recorder comparisons do not give a positive real-data
control. For early a15 to early b19 the waveform score reaches .894,
yet the common template scores .955. For late to late the supplied
order ranks last in both directions. [Scores](spectra.tsv),
[donor comparisons](spectral-grid.tsv), [injections](spectral-controls.tsv).
X and Y mean early and late. Spectrum scores use negative RMS dB.

**Delay deviations.** Subtract each recorder's least-squares line
in early time. The seven residuals correlate at −.443, or −.435
excluding the first position. We could not verify shared fine structure.
Holding the early time regressors fixed, independent timing errors
bounded by e ticks per center allow ±2e on delay. At 43 samples,
7.77 and 7.28 ticks per center suffice to erase the whole variation
around a line on a15 and b19 respectively. Only 6.36 ticks (0.106 ms)
are needed to admit a common sequence of arbitrary deviations plus
separate trends. Using one common elapsed-time regressor gives 6.52
ticks. Changing the energy window to 21 or 121 samples gives correlations
of −.601 or −.298 over all seven. Individual delay ranges across the
three widths reach 32 and 50 ticks. Width sensitivity is not a measured
error distribution. [Residuals](residuals.tsv) · [Error budgets](delay-summary.tsv)
· [Common-axis check](reference.tsv) and [plan](delay-check-plan.md).

## Scope and replay

[#3118](https://github.com/DenisSergeevitch/whales2human/pull/3118) and
[#3710](https://github.com/DenisSergeevitch/whales2human/pull/3710)
studied filter fitting and alignment on synthetic mixtures.
[#3991](https://github.com/DenisSergeevitch/whales2human/pull/3991)
tested real click permutations by phase products. [#202](https://github.com/DenisSergeevitch/whales2human/pull/202)
showed problems with spectral matching on these recordings. Here
the donors are from the same real sequence on the same instrument.
The present method cannot exclude time-varying propagation, different
radiation angles, pulse interference or different emitting sources.
No independent encounter, confirmed path, caller identity or
perception measure.

S04, Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and
Roee Diamant (2025), [Automatic detection and annotation of eastern
Caribbean sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z).
DSWP, R/V Balaena crews and Project CETI collected and curated the
recordings, with annotation by Mevorach and Gero and processing by
Gubnitsky. [Ledger](../../SOURCES.md#s04-may-recordings).
Put these [four pinned originals](inputs.sha256) in MAY from
[worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K)
and [sound](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE).
Article CC BY-NC-ND 4.0, file-specific rights unclear. No audio saved.

With Python 3.12 alone run `python3 -IB recount.py` from this
directory to enumerate all six orders from the published scores and
check the control counts. Rounded inputs can shift the last digit.
Expected ranks are 6, 4 and 6 on a15, b19 and their equal average.

For the full replay we used Python 3.12.16, NumPy 2.3.5, scipy 1.18.1, soundfile 0.14.0, xlrd 2.0.2.
Run from this directory. The last program uses explicit shifted columns
and augmented least squares, checks every primary held score and refits
the same coefficients with all later samples physically truncated.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
out=$(mktemp -d)
for prog in pathfit controls residual spectrum verify
do
  python3 -IB "$prog.py" /path/to/MAY "$out" || exit 1
done
for f in *.tsv
do
  cmp "$f" "$out/$f" || exit 1
done
```
