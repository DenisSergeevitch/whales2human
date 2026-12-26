# T-3581 · Reproduce the fifth peak forecast

[Plan](plan.md) · [Source ledger](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada) · [#3581](https://github.com/DenisSergeevitch/whales2human/pull/3581)

## From daily totals

From the repository root, with Python 3.11+ and NumPy installed

```sh
python3 -I experiments/alternating-level/replay.py
```

[dates.csv](dates.csv) counts files, peaks and all four-peak histories.
Subtract clipped, irregular, mixed (levels do not alternate) and edge in
that order to recover cases. Missing and separate are subsets.
The final four columns sum capped errors in dB, including the equal
penalty on missing outcomes. Divide each by cases, then average across
dates with cases. [groups.csv](groups.csv) repeats these sums separately
for high-first, low-first and nonoverlapping histories. The first two
partition the primary score. The third is a sensitivity check.

## From audio

Use 3 GiB of external storage. Tested with Python 3.12.13, NumPy 2.5.5,
SciPy 1.18.1, SoundFile 0.14.0 and libsndfile 1.2.2.

```sh
E=experiments/alternating-level
D=$(mktemp -d)
python3 -I "$E/fetch.py" "$D" > "$D/hashes"
diff "$E/prefixes.sha256" "$D/hashes"
python3 -I "$E/score.py" "$D"
python3 -I "$E/replay.py" "$D"
diff "$E/dates.csv" "$D/dates.csv"
diff "$E/groups.csv" "$D/groups.csv"
python3 -I "$E/check.py" "$D"
```

Expect empty diffs. The [manifest](inputs.csv) pins each public FLAC
generation. The hashes cover the requested prefixes only. The scorer
checks the hashes and uniqueness of the decoded samples. No resampling
or manual peak choices. In the generated `cases.csv`, a through d and
target are zero-based 2 ms frames. A blank target means no qualifying
mark by the deadline. High is 1 for louder first and third peaks.
Separate indicates retention in the disjoint subset. The last four
columns give absolute errors including every miss.

The checker reads integer PCM, projects frames onto sines and cosines,
compares each level to the second highest in its window and tests the
parity of the two lowest ranks. It repeats detection with the file cut
at its first forecast, compares every case and daily total and calculates
the gain independently. This checks arithmetic on the same recordings.

## Input history and credit

JASCO Applied Sciences recorded the [audio](https://doi.org/10.25921/sbnr-8505)
for the Environmental Studies Research Fund and supplied the
[day labels](https://doi.org/10.25921/34f1-fh74). NOAA NCEI hosts both,
requests citation and gives no warranty. Accessed 27 December 2026.
Only file identifiers, code and derived summaries are included.

For the optional selection audit see the [plan](plan.md). Daily files
in the NOAA bucket `noaa-passive-bioacoustic` are at
`jasco/products/detections/jasco-esrf/stnN/jasco_esrf_mammal_detections_stnN/data/ESRF_stnN_SpermWhale_Presence.csv`
with N = 4 or 6. Compare dates to the manifests for
[#3377](https://github.com/AlexandrYZ/whales2human/tree/339795d23c78f954a7c69019f5261c5ecc4df964/experiments/fade-warning)
(inputs and extra),
[#3397](https://github.com/AlexandrYZ/whales2human/tree/cb897dcc3edc82959f42d02a467763c3461042f9/experiments/next-gap-trend),
[#3579](https://github.com/AlexandrYZ/whales2human/tree/ba1b3a08a337d97f414fb3ad0b7b3761efcd9d9b/experiments/secondary-delay)
and [#3582](https://github.com/AlexandrYZ/whales2human/tree/a260bd18ebecbb98f0172ce8162ce6f25911aa08/experiments/early-peak).
The downloader and both peak implementations adapt @AlexandrYZ's
#3397 code. The forecast and score here are new.

## Expected result

```text
AMAR373 all 638 12 [2.77415 2.61296 2.94793 2.99064] -0.16119
95% [-0.26081 -0.06299]
AMAR508 all 497 7 [3.24064 2.68116 2.58866 2.73751] -0.55949
95% [-0.97474 -0.28617]
```

The independent check matched all 1,135 cases and tested the first
decision cutoff in 278 files. See the [result and examples](../../theories/failed/alternating-level.md).
