# Replaying the early peak forecast

[T-3582](https://github.com/DenisSergeevitch/whales2human/pull/3582) · [Plan](plan.md) · [Inputs](inputs.csv) · [JASCO Applied Sciences via NOAA NCEI, S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)

Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, SoundFile 0.14.0 with
libsndfile 1.2.2. Run from the repository root without Python optimization.
For a quick replay from the daily table, only NumPy is needed.

```sh
python3 -I experiments/early-peak/replay.py
```

## From the original recordings

Use a new directory outside the checkout. Allow 3.6 GB. No manual picks.
The overlap check reads five public manifests. The fetcher reads only
versioned FLAC prefixes from the NOAA public bucket. Keep those files local.
The score program checks all SHA-256 pins, rates, lengths and decoded duplicates.

```sh
E=experiments/early-peak
D=$(mktemp -d)
python3 -I "$E/test.py"
python3 -I "$E/overlap.py"
python3 -I "$E/fetch.py" "$D" > "$D/hashes"
cmp "$D/hashes" "$E/prefixes.sha256"
python3 -I "$E/score.py" "$D"
cmp "$D/dates.csv" "$E/dates.csv"
python3 -I "$E/check.py" "$D"
python3 -I "$E/replay.py" "$D/dates.csv"
```

The external cases.csv lists every eligible quartet by file and zero-based
2 ms frames. Blank wait means no next detection through the deadline.
The five final columns count hits at the old beat, after repeating the short
gap, after a full period from the early peak and 80 ms either side of the
old beat. A zero is a miss. First and second in [dates.csv](dates.csv)
split the early arrival before and after half a period. Disjoint drops
overlapping windows as specified in the plan.

The independent check uses integer PCM, full complex Fourier transforms,
direct neighborhood comparisons and absolute target times. It re-detects
through the first forecast of every contributing file with the future cut
off and compares individual forecasts and daily hit counts. This checks
the calculation on the same recordings. The two recording periods supply
the separate tests.

## Expected output

The overlap check finds 31 dates outside 651. The daily replay reports
377 and 1,136 cases, +26.177 and +11.286 percentage points, then
`INCONCLUSIVE`. The independent check should print
`verified cases 1513 prefix cuts 510`. The SHA-256 of cases.csv is
`925a4827eef877b17c4f35693596c08a60725e222eb893dab71037ec462dae1a`.

The fetcher and the detector follow [#3397](https://github.com/AlexandrYZ/whales2human/tree/cb897dcc3edc82959f42d02a467763c3461042f9/experiments/next-gap-trend).
As a separate overlap audit during the run we compared the SHA-256 of
each 960,000-sample little-endian signed int32 SoundFile decode with
the saved hashes for all 4,248 clips from #3377 and #3397. All 5,736
were distinct. Repeating this extra check requires those earlier inputs.
Neither this nor the public date check excludes recurring animals.

[Result and counterexamples](../../theories/current/early-peak.md)
