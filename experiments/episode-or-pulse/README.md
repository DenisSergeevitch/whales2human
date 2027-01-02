# Which recording, which pulse?

29 December 2026 UTC. @wargoblin and OpenAI Codex. [Interpretation](../../theories/current/episode-or-pulse.md) · [complete design and provenance](method.md) · [results](results.txt) · [day table](days.tsv) · [65 paired switches](decisions.tsv) · [summary](summary.tsv).

At Blake Escarpment, an average of nine single-channel similarities picked the assigned episode in **54/55 first-path comparisons and 46/55 late-path comparisons**. It did not use an ordering of the three clicks. We also asked an independent question about a more specific acoustic match. On first paths a multichannel reader recovered the exact full order of three snippets **96/110 times on assigned links, compared with 16/110 on substituted links**. The late paths gave **25/110 versus 24/110**. A good match to an episode can coexist with poor evidence about its component impulses. An animal identity or a confirmed echo was never the answer key.

## Scope

This is a compact **exploratory replay** of a previously examined task. The [T-3326](https://github.com/DenisSergeevitch/whales2human/pull/3326) detector tables supplied groups of pulses in the same pair of recordings. Both assignments use each of the pulses exactly once. Every triple is already supplied and its internal order is scrambled. No absolute times, levels of the other examples, file names or labels enter the four-channel reader. Two choices only. No stream search or selection between different catalogue classes.

**E** means a linked path and possible surface returns selected by the original timing and geometry rule. **D** means two independently linked tracks in the catalogue. D has stricter requirements on its second train. On recorders 384 and 705, AC denotes the first path across devices and BD the second. AB and CD are within-device checks. Changing the original late assignment, unstable propagation, detection error, overlap or background could affect the results.

| Additional E comparisons on 16 pairs of recordings, seven dates | AC | BD |
|---|---:|---:|
| Planned choice by maximum minus mean of six scores | **54/55** | **27/55** |
| Average within file pair, then date, then across dates | 0.9881 | 0.5229 |
| Weighted rate omitting one date | 0.9861–1 | 0.4433–0.6100 |
| Maximum waveform score alone | 54/55 | 36/55 |
| Single channel, best assignment minus mean | 47/55 | 32/55 |
| Single channel, mean of nine cross-correlations | 54/55 | 46/55 |
| Planned choice on adjacent episodes | 18/19 | 5/19 |
| Exact order on both real links and neither exchange | 35/55 | 2/55 |

Both planned choices were right in 27, only AC in 27, only BD in none and both missed in one (case 54 on 6 Nov). The prespecified diagnostic threshold for E AC passed, including a +0.0821 advantage over the best of the specified internal and single-channel **excess** rivals. The single-channel maximum and mean obtained even higher weighted AC rates (0.9932 and 0.9921). The third-channel mean got 0.9514 on BD under the same weighting. It compares all nine pairs without identifying one correspondent. A high score can reflect the recording conditions, geometry or direction. There is no general superiority for the four-channel statistic. In the 19 nearby comparisons, single-channel excess also beat the proposed score on AC after weighting. The 110 matches count two assigned or two switched links per comparison. Raw numbers of correct late orders were similar across assignments. Balancing days and files gives 0.2014 on assigned links versus 0.2660 on exchanges.

Within-device ordering did not reliably resolve an individual possible return in the earlier matched test (16/86 E vs 22/86 D with the waveform reader). On this additional E set, for the different two-choice matching task, AB and CD gave 25/55 and 33/55. On ten additional D pairs in five file pairs on only two dates the primary cross-station choices scored 9/10 AC and 10/10 BD. The classes are unmatched. Dependence persists within dates, across studies and potentially by animal. No estimate of a field detector's accuracy follows.

## Replay

No data are distributed here. Credit the [original ADEON archive](https://doi.org/10.25921/0ysj-0c90), University of New Hampshire and JASCO Applied Sciences with the ADEON team, NOAA NCEI 2020. Preserve archive terms. Detector and timing work by @abarsegov, @lemonleks, T-1600, T-2986, T-3063 and [@wargoblin's T-3326](https://github.com/DenisSergeevitch/whales2human/pull/3326). 70 of 92 recordings also have [earlier pins](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/noaa.sha256) attributed to @GusevV1987 and @eugeneasib. The old 62 recordings are excluded, and need not be downloaded.

* Set `BASE` to an inspected [historical T-3326 tree](https://github.com/wargoblin/whales2human/tree/f9dad75a5c09bd11036efaf64bfe8dd38ef846fc). The current days table can differ. The code checks the pins before importing historical selection functions. See the [archived retrieval recipe](https://github.com/wargoblin/whales2human/blob/f9dad75a5c09bd11036efaf64bfe8dd38ef846fc/experiments/ble-missing-middle/replay-echoes.md). Set `TABLES` to the directory holding `BLE2018-384.parquet` and `BLE2019-705.parquet`. Keep all scratch files outside this repository.
* Set `NEW` to a flat directory of the [92 NOAA recordings](files.tsv) (2,314,461,951 bytes). For each filename set serial to the three digits after AMAR and retrieve `https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar{serial}.1-2-3-4.16/audio/{filename}`. The script verifies lengths and digests.
* Set `TMP` to an existing empty scratch directory and `PY` to an absolute Python 3.12.16 interpreter with NumPy 2.3.5, SciPy 1.18.1, PyArrow 25.0.1 and SoundFile 0.14.0. Use absolute paths. Run from this directory. The private waveform bank occupies about 51 MB. On other platforms floating-point variation can break the strict digest comparison. Examine differences before changing any pins.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
d="$TMP/episode"
mkdir -p "$d"
"$PY" -IB fixture.py
"$PY" -IB pack.py "$BASE" "$TABLES" "$NEW" "$d" > "$d/roster.txt"
cmp roster.txt "$d/roster.txt"
"$PY" -IB choose.py "$d/packets.npy" > "$d/reader.tsv"
"$PY" -IB verify.py "$d/packets.npy" "$d/reader.tsv" > "$d/check.txt"
cmp check.txt "$d/check.txt"
"$PY" -IB score_pairs.py "$d" > "$d/results.txt"
for f in results.txt summary.tsv decisions.tsv days.tsv
do
  cmp "$f" "$d/$f"
done
```

The [reader](choose.py) uses only a numeric array. The [alternate calculation](verify.py) reconstructs the filter, explicitly convolves all 16 channel pairs and uses exhaustive lag search. It checked all 1,040 rows, six scores each, to less than 10⁻¹⁰. [Eight fixtures](fixture.py) include known filtered copies, shuffled inputs, equal and empty packets. A separate reconstruction using a different ordering and a prior larger bank also agreed on the aggregate tables. The current [stage hashes](stages.sha256) refer to this compact replay made **after** the original scores were known. They do not establish prospective registration. No raw pressure, detector source files, exact acoustic sample positions or weights are included.
