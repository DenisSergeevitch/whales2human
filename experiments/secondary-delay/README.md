# T-3579 · Reproduce the secondary delay test

[Plan](plan.md) · [PR #3579](https://github.com/DenisSergeevitch/whales2human/pull/3579) · [Source ledger](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)

## From daily counts

Run from the repository root using Python 3.11+ and NumPy.

```sh
python3 -I experiments/secondary-delay/replay.py
```

[dates.csv](dates.csv) gives one row per selected UTC date. From marks,
subtract edge, no_history and clipped to get issued. Subtract absent,
early and target_clip to get pairs. The five fields after pairs count
hits on those same pairs. The last three fields give the nonoverlapping
pair count and two hit counts. Sum by ISO week, take rates, then average
weeks equally within recorder. The [plan](plan.md) specifies the limits.

## From original recordings

Tested with Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, SoundFile 0.14.0
and libsndfile 1.2.2. Use an external directory with 2 GiB free.
The partial FLAC headers describe longer files. Only the first two
minutes are decoded. No manual intervention or fitting.

```sh
E=experiments/secondary-delay
D=$(mktemp -d)
python3 -I "$E/fetch.py" "$D" > "$D/hashes"
diff "$E/prefixes.sha256" "$D/hashes"
python3 -I "$E/score.py" "$D"
diff "$E/dates.csv" "$D/dates.csv"
python3 -I "$E/check.py" "$D"
```

Both diffs should be empty. The scorer verifies the SHA-256 of every
prefix and checks for repeated decoded audio. In `$D/cases.csv`, j, i and k
are zero-based 2 ms frames for the older, current and next mark. A blank k
means no further detection within one second. The next six values after
status give distances in frames after and before those three marks.
The last flag selects the nonoverlapping subset. The checker independently
uses integer samples, sine and cosine projections, a second-highest test,
and a forward cursor for older marks. It also truncates each contributing
file at the first decision to check the available marks and both guesses.

## Audit the recording split

JASCO Applied Sciences collected the [ESRF raw recordings](https://doi.org/10.25921/sbnr-8505)
(2025) and supplied the [daily detections](https://doi.org/10.25921/34f1-fh74)
(2026), hosted by NOAA NCEI. Accessed 27 December 2026. NCEI asks for
citation and gives no warranty. Only identifiers, checksums, derived
counts and code are included. The downloaded objects are fixed by
[inputs.csv](inputs.csv) and [prefixes.sha256](prefixes.sha256).
The detector, downloader and independent projections adapt @AlexandrYZ's
[#3397 code](https://github.com/AlexandrYZ/whales2human/tree/cb897dcc3edc82959f42d02a467763c3461042f9/experiments/next-gap-trend).

The daily file in the NOAA bucket `noaa-passive-bioacoustic` is
`jasco/products/detections/jasco-esrf/stn8/jasco_esrf_mammal_detections_stn8/data/ESRF_stn8_SpermWhale_Presence.csv`,
generation 1791566934871844. Use its hash and the earlier manifests in
the plan to audit selection. [fetch.py](fetch.py) gives the two audio
prefixes. The date in each filename is UTC.

## Expected checks

| Recorder | Scored | Weeks | Latest hits | Older hits | Mean weekly gain, points | 95% bootstrap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AMAR144 | 4,208 | 6 | 988 | 899 | +1.342 | −1.819 to +4.740 |
| AMAR142 | 11,659 | 9 | 1,979 | 1,959 | −3.005 | −9.669 to +0.824 |

The checker should report agreement and 397 prefix checks. The extra
bootstrap lines excluding the smallest and largest weeks were added
after seeing the daily counts. They use the same seed and procedure.
See the [result](../../theories/failed/secondary-delay.md).
