# T-5032 · Replay the two arrival models

[Finding](../../theories/current/same-receivers.md) · [Plan and selection rules](plan.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/5032)

## Run offline

From this directory use Python 3.12 with NumPy. We used 3.12.16,
NumPy 2.3.5 and, for the audio only, SciPy 1.18.1. Use assertions.

```sh
python3 -IB timing.py
```

[The timing check](timing.py) reads only [picks](picks.tsv) and
[geometries](cases.json). It rebuilds the bent geometries from
412/413 and the stated choices, then evaluates both models with
80-digit decimals. NumPy supplies singular values. Expect 16 sets
of 17 fronts, with all 21 alternatives checked. A straight example
works by rotation, mid and spread work off a plane, near fails
because the alternate depth is −631.638 m. The equality between
models is analytic. Decimal residuals measure numerical agreement.

## Replay the audio from one original minute

Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian
Beedholm, Stacy DeRuiter and Peter Teglberg Madsen collected and
released [S06](../../SOURCES.md#s06-depth-and-posture),
[The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442).
From [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
6 February 2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
place the file on [line 5](../vertical.sha256) in a directory of
your choice. Keep its original name ending in
`deployment1_file005__20180413_190142.wav`. These derived picks,
models and level measurements are our analysis. No WAV is included.

```sh
work=$(mktemp -d)
python3 -IB audio.py /path/to/wav-directory "$work/tables"
```

[The audio replay](audio.py) checks the hash before opening the
minute and reconstructs the picks from pressure. It finds 1,513,
1,476, 1,545 and 1,216 peaks on 3, 4, 5 and 1, with 521 triples
on 3/4/5. It compares all 21 linked IDs, track assignments and
four times against the table, then four derived tables to 0.00001
absolute tolerance. It checks all 2,016,000 samples of channel 2
in [42,49) s are zero. No fifth time is available there.

This is a replay of a chosen neighborhood. In a wider earlier search
we looked for nearby pairs with different repeated delays on 3,4,5,
then checked 1. The first depth argument for this pair only required
about 5.11 m at 1, compatible with the assumed 10 m. This earlier
screen is context only and is outside the replay. A subsequent
tilt constraint made this pair interesting. IDs 412/413 are supplied
here. The replay does not rediscover a best pair across the deployment.
Channels, doublet choices and paths share one date. The array clock and
[shape uncertainties](../../theories/current/vertical-line.md) remain.

[The pick table](picks.tsv) has zero-based ticks at 72 kHz. Columns
`target` and `id` identify the seed and row. The original `edge`
is the weakest magnitude in the decimated match. The [native
check](coherent.tsv) gives minimum 0.794767, no sign errors and
maximum lag closure error one sample. This checks cross-phone shape
at those times. It cannot prove a path label. The close alternatives
on 3 are 395/396, 400/401, 422/423 and 434/435.

## How to construct the ambiguity

Take depth positive. For seed 413 pick direct range D at receiver 1
and let T be B emission time minus A emission time. With measured times
a and b in seconds, the direct and image ranges to receiver i are

```text
d_i = D + c (b_i − b_1)
m_i = D + c (a_i − b_1 + T)
m_i² − d_i² = 4 z h_i
```

Here z is source depth and h is receiver depth. Choose h₁ = 10 m.
For mid and spread D is 600 and 300 m respectively, c = 1540 m/s,
T = 51.20 and 50.94 ms. These are example parameters selected
after inspecting the seed. Recover z, then the remaining depths and
horizontal radii. Use the cosine rule and the turn signs of the stored
coordinates to join successive points with the chosen chords. Mid uses
50, 25.1 and 24.7 m. Spread uses 52.499, 26.249 and 26.249 m. The
separate near case uses 1500 m/s. The straight case permits residuals
on the two seed marks. None of these shapes is a measurement.

Let V be the mirror of the common source across the flat surface,
rᵢ the receivers, lᵢ = |V−rᵢ|. Seek an underwater Q with ranges
lᵢ + δ. Subtract the squared first equation from the other three.
For a full-rank matrix M with rows rᵢ−r₁ the nontrivial solution is

```text
M w = (l₁ − lᵢ)  for i after 1
Q = V + δ w
δ = 2 [l₁ − (V − r₁)·w] / (w·w − 1)
```

Check positive ranges, the original unsquared equations and depth.
Replacing every emission time e on A by e − δ/c preserves
`e + lᵢ/c` everywhere on the array. All B emissions stay fixed.
Per-front emission times are inferred from the data in the first
model only. All three bent first models fit within [−4,+1] ms.

| Check | mid | spread |
| --- | ---: | ---: |
| Receiver tetrahedron volume (m³) | 954.251 | 599.335 |
| Condition number of M | 26.63 | 37.37 |
| Range difference Jacobian condition numbers at V / Q | 150.93 / 19.56 | 99.29 / 43.57 |
| Depth of common source / Q (m) | 245.745 / 56.684 | 117.535 / 47.414 |
| Range shift δ (m) | −506.713 | −178.687 |
| Minimum gap across both sources in ms, range over choices | 214.341–216.369 | 1.598–3.626 |

The very short combined gaps in spread involve different putative
sources. The minimum within each train for the earliest selection is
681.701 ms on A and 674.771 ms on B. In mid, a direct companion to
the observed A reflection would arrive **23.783 ms earlier** at 4.
A reflected companion to the alternative direct A would arrive
**41.385 ms later**. No equality of those extra arrivals is claimed.

## Relative levels fail to choose a model

[Predicted](expected.tsv) and [measured contrasts](gain.tsv) in dB,
2–20 kHz, 289 samples per pulse. [Individual ratios](levels.tsv)
are based on RMS at the unshifted peaks. Compare A minus B after
normalizing each pulse by phone 1. A fixed scalar gain cancels.

| Phone | Measured | mid one / two | spread one / two |
| --- | ---: | ---: | ---: |
| 5 | +0.423 | −0.136 / +3.122 | −0.307 / +1.443 |
| 3 | −1.458 | −0.244 / +5.617 | −0.574 / +2.491 |
| 4 | −3.939 | −0.488 / +7.104 | −1.174 / +2.705 |

A differential correction on 4 would need at least 3.45 / 11.04 dB
in mid and 2.76 / 6.64 dB in spread at the nominal centers. Phone 4
still gives −3.939 dB in all 16 selections. Single deletions give
−4.027 to −3.852 dB. Including ±29-sample centering uncertainty over
these checks gives an outer interval of −4.511 to −3.445 dB. Neither
model meets the 1 dB tolerance even there. The 577-sample contrast
is −3.958 dB. In the 289-sample sub-bands 2–5, 5–10 and 10–20 kHz
it is −1.239, −3.300 and −7.460 dB.

The table's `low/high` use the earliest picks with independent
centering shifts. `alt` and `omit` vary cluster choices and single
deletions without shifts. `worst` adds shifts to both sets of checks.
These are sensitivity ranges on one selected episode, without
population error bars. Weak early companions, directional sources,
other propagation paths and uncertain geometry remain open.

## Companion check after review

Run [companions.py](companions.py) with the same input directory as
the audio replay. The hash and all 60 seconds of channel 2 are checked.

```sh
python3 -IB companions.py /path/to/wav-directory
```

This retrospective check follows [the review of 075af46](https://github.com/DenisSergeevitch/whales2human/pull/5032#pullrequestreview-6549980175).
We knew the reported lags before writing our implementation. Use the
earliest mark in each cluster, nine A and eight B. Filter [42,49) s
at 288 kHz with the fourth-order Butterworth bandpass design at
2–20 kHz applied forward and backward. At each offset take mean square
over 289 samples centered there, divide by the value at the mark and
take 10 log10. Take the median in dB across each train at each lag.
Search 3–70 ms before and after, in 0.1 ms steps rounded to samples.

We first maximized over the closed interval. Two winners were at the
3 ms boundary after B, −9.1 dB on phone 3 and −7.5 dB on 4. We then
required a local maximum interior to the grid on both sides for all
phones. This changed those two picks. The endpoints are still printed.
Here are the retained peaks as signed delay in ms and level in dB.

| Phone | A before | A after | B before | B after |
| --- | ---: | ---: | ---: | ---: |
| 1 | −63.5 / −19.5 | 5.1 / −1.9 | −55.6 / −23.0 | 7.3 / −4.2 |
| 5 | −8.2 / −23.1 | 24.7 / −3.7 | −29.1 / −29.3 | 36.2 / −7.8 |
| 3 | −24.3 / −24.1 | 31.8 / −4.0 | −24.8 / −28.5 | 48.3 / −9.6 |
| 4 | −23.5 / −22.7 | 39.1 / −5.9 | −45.1 / −30.2 | 61.7 / −12.2 |

For each phone i take the median of tᵢ − t₁ separately for B and A.
Subtract A from B and add the difference between the B companion
lags at i and 1. Before rounding the inputs this gives 0, 23.493,
31.660 and 35.854 ms in phone order 1, 5, 3, 4. Under a static common
source and the same surface path we would expect zero throughout.
This pattern combines medians. It does not track a single wavefront
across phones. The review's polarity, flexible cable fits and random
source experiment are outside this replay.

At the chord midpoint m between 1 and 5 the two predicted A arrivals
differ by | |Q−m| − |V−m| − δ | / c in seconds, keeping the fitted
emission times. We get 1.028 and 0.671 ms, both below the width of
the original 5 ms residual interval. This is a hypothetical position.
