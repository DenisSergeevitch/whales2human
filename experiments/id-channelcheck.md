# Delay groups transfer unevenly across a second pair of hydrophones

[T-2187](https://github.com/DenisSergeevitch/whales2human/pull/2187) · [Support plan f3c99cc3a](id-channelcheck-support-plan.md) · [Scoring plan ce7a35f59](id-channelcheck-plan.md) · [Results and omissions](id-channelcheck-results.txt) · [Marks](id-channelcheck-marks.csv) · [Shifts](id-channelcheck-shifts.csv)

**Below the planned margin.** Delay on channels 3 and 4 recovered
groups defined on 1 and 2 at 80.375% balanced accuracy, versus 70.411%
for channel 3 level. The difference is **9.964 percentage points**,
below the required 10 before rounding. Removing both nearby July
dates shrinks the gain to 0.676 points. This measures acoustic
consistency conditional on shared event times. Reflections, geometry
or noise could produce consistent delays. There is no independent
species, source or animal identification.

## Selection before evaluating the second pair

We used the [BLE inventory](adeon-codas-files.csv), a previously
studied archive. Its held designation refers to the earlier [coda
study](adeon-codas-plan.md). Remove 50 UTC filename dates identified
from locally held AMAR files or explicit prior identification references.
This conservative screen across sites left 446 BLE files on 71 dates.
Adjacent dates can represent the same encounter. No OpenWhale events
or assigned tracks enter this test.

A local 18-date pilot reached only four qualifying dates. Keep that
pilot out of every calculation below. Freeze [all 53 remaining files](id-channelcheck-files.txt),
one per date, before retrieval. [Screen](id-channelcheck-support.txt)
the first 15 s per file on channels 1 and 2. Four 1 MiB prefixes did
not decode for the full duration. The 49 complete excerpts yielded
1,131 channel-1 peaks, 651 paired peaks and exactly five qualifying dates.
There were no replacements. Select one pair of lag bins per date
by maximizing the minimum group-by-half count, then total count,
then taking the lexicographically first pair.

## Same times, different channels and different test clicks

On channels 3 and 4, summarize each group's early 7.5 s by its
median integer lag. Assign later clicks by the closer median with
half credit for ties. Level uses log RMS instead. Nearest early time
always chooses the last early group, scoring 50% balanced. Late
time controls wrap 29 shifts in quarter-second steps within the
late half. Early and late raw cuts are disjoint (minimum center
separation 1,241 samples, cut extent 144). Filtering uses all 15 s.
Of 366 supplied marks, 352 have correlation >=.60 on the second pair.
All are retained. Average recall equally over groups then dates.

| UTC date | Late group sizes | Delay credit | Balanced delay | Level | Mean shifted |
|---|---:|---:|---:|---:|---:|
| 2018-12-09 | 9, 8 | 17/17 | 100% | 100% | 49.57% |
| 2019-04-15 | 10, 6 | 8/16 | 50% | 75% | 50% |
| 2020-06-20 | 10, 74 | 75/84 | 55% | 27.97% | 47.85% |
| 2020-07-03 | 16, 16 | 31/32 | 96.88% | 84.38% | 49.25% |
| 2020-07-04 | 17, 17 | 34/34 | 100% | 64.71% | 50.41% |

Pooled delay credit 165/183 conceals poor minority performance on
June 20 (1/10 versus 74/74). On April 15 all second-pair delays
were zero. Level gets 114/183 and nearest time 126/183. Equal-date
shifted delay averages 49.413%. All single-date deletions preserve
the sign against level, with gains from 3.632 to 18.705 points.
Combining July 3 and 4, separated by about 2 h 20 min, as one block
gives 75.859% delay versus 69.378% level. Excluding both gives
68.333% versus 67.658%. Five dates offer little evidence of transfer
to new recording conditions.

## Replay

Credit University of New Hampshire, JASCO Applied Sciences, ADEON
and NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
([DOI](https://doi.org/10.25921/0ysj-0c90)). No audio redistributed.
The [prefix digests](id-channelcheck-prefixes.sha256) give original
filename then SHA-256 of bytes 0–1048575. Acquisition checked HTTP
206, exact Content-Range and total archive size against the inventory.
To retrieve the same 53 MiB manually in Bash, from the repository root:

```bash
set -eo pipefail
dst=../inputs/channelcheck
mkdir -p "$dst"
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
while read -r name; do
  recorder=$(printf '%s' "${name%%.*}" | tr '[:upper:]' '[:lower:]')
  url="$base/adeon_ble_$recorder.1-2-3-4.16/audio/$name"
  curl -fsSL --range 0-1048575 --max-filesize 1048576 "$url" -o "$dst/$name.prefix"
done < experiments/id-channelcheck-files.txt
```

Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and soundfile 0.13.1.
Replay verifies all digests, frozen exclusions and first-pair counts.

```bash
set -eo pipefail
python3 -IB experiments/id_channelcheck.py ../inputs/channelcheck | cmp - experiments/id-channelcheck-results.txt
git diff --exit-code -- experiments/id-channelcheck-marks.csv experiments/id-channelcheck-shifts.csv
```

## Correction on 27 December 2026

The [frozen plan](id-channelcheck-plan.md) reported 1,136 channel-1 peaks. Summing the 49 complete rows of the [support table](id-channelcheck-support.txt) gives **1,131**. The 651 paired peaks, five qualifying dates and failed verdict are unchanged.
