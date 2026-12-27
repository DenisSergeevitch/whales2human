# T-2872 · Replay the waveform comparison

[Frozen plan](plan.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2872)
· [Source and terms](../../SOURCES.md#s2101h-california-harp-clocks)

From the repository root with Python 3.12, curl and about 2.5 GB free.
Use an empty temporary directory or supply the six originals by basename.
The manifest has NOAA object key, byte length and base64 MD5. The scorer
checks each whole file before decoding. No manual marking.

```sh
d=$(mktemp -d)
p=experiments/harp-repeat
python3.12 -m venv "$d/env"
"$d/env/bin/pip" install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
cut -f1 "$p/files.tsv" | while read -r key; do
  curl -fSL --retry 3 "https://storage.googleapis.com/noaa-passive-bioacoustic/$key" -o "$d/${key##*/}"
done
"$d/env/bin/python" -I "$p/score.py" "$d" > "$d/replay.csv"
diff -u "$p/results.csv" "$d/replay.csv"
"$d/env/bin/python" -I "$p/check.py" "$d"
```

[Results](results.csv) give twelve signed cosines per cycle. For example,
`shift10_lag74` moves the reference ten seconds later and compares it
with the window 74 seconds after that. `net` is the contrast after both
controls. Expect an empty diff at nine decimals. The checker reopens the
originals with integer millisecond offsets, uses scalar sums of products
and checks all 360 similarities and 30 contrasts within 1e-9. It shares
libsndfile and SciPy's filter implementation. It prints each date mean,
mean without its best cycle, pass flag and three device omissions.

## Recording split

Every [manifest row](files.tsv) is a separate test date, named YYMMDD
and HHMMSS UTC. Each covers channel one from zero to 411 seconds.
Archive selections used object metadata only, with no annotation joins
or exclusions based on sounds. All six dates are now spent for this rule.
The CINMS dates in [T-1425](../dclde15-manifest.tsv) and
[T-2101](../harp-clock/files.tsv) together cover April 7, 8, 10, 13,
16, 17, 20 and November 2, 5 of 2012. No shared intervals identified
in those studies or the open PR search. The same hardware and background
conditions can recur. Unknown animals could occur repeatedly.

All six dates also occur in the [OpenWhale clip list from T-2176](../openwhale-click-coda-fastscan/detector_check.csv).
For each recorder and UTC date, compare the manifest start plus 411 s
with the earliest clip start encoded in the OpenWhale filenames.

| 2012 UTC | Recorder | Test ends | First clip starts | Clips |
| --- | --- | --- | --- | ---: |
| Apr 15 | B DL68 | 00:14:22 | 08:38:29 | 4 |
| Apr 21 | B DL68 | 00:36:52 | 09:15:33 | 2 |
| Apr 9 | C DL77 | 00:08:24 | 01:31:03 | 4 |
| Apr 12 | C DL77 | 00:19:39 | 03:18:43 | 1 |
| Nov 1 | C DL17 | 00:25:10 | 04:51:54 | 7 |
| Nov 6 | C DL17 | 00:22:46 | 06:25:17 | 1 |

All 19 clips start after the corresponding test interval. The
[correction to the plan](plan.md#26-december-2026-correction-after-scoring)
records when we identified the four shared C dates.
