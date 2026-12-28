# T-3374 · Replay the Monterey pulse test

[First plan](plan.md) · [First output](results.txt) · [Second plan](repeat.md) · [Second output](repeat-results.txt)

Use Python 3.12.13, NumPy 2.5.5 and SciPy 1.18.1. No manual decisions.
From the repository root with an empty external directory D, allow about
4 GB for the audio. The data belong to the MBARI Ocean Soundscape Team,
[Pacific Ocean Sound Recordings](../../SOURCES.md#s470m-monterey-recordings),
CC BY 4.0. See [Ryan et al. 2016](https://doi.org/10.1109/OCEANS.2016.7761363).
Only our derived counts and locations are included.

```sh
set -eu
D=$(mktemp -d)
E=experiments/monterey-ping
python3 -I "$E/audit.py"
python3 -I "$E/test_score.py"
for run in first repeat; do
    flag=""
    prefix=""
    if [ "$run" = repeat ]; then flag=--repeat; prefix=repeat-; fi
    python3 -I "$E/fetch.py" "$D" $flag > "$D/fetched"
    sort "$D/fetched" > "$D/pins"
    diff -u "$E/${prefix}inputs.txt" "$D/pins"
    python3 -I "$E/score.py" "$D" $flag > "$D/score"
    diff -u "$E/${prefix}results.txt" "$D/score"
    python3 -I "$E/check.py" "$D" $flag
done
```

Each input row lists UTC date, zero-based start byte and SHA-256 of
46,080,000 bytes. Bucket names are pacific-sound-256khz-YYYY in AWS
us-west-2. [First keys](dates.txt) and [second keys](repeat.txt) include
calendar exclusions and dates without a listed WAV in the selected hour.
The lists freeze the choice even if the bucket later changes.
The [audit](audit.py) checks calendar coverage, exclusions and overlap
with daily files, and rejects repeated dates or digests.

In each output row the first counts are high and low peaks in the full
minute, then high peaks before 30 s. A skip ends the row. Otherwise
read fit hits, clock parameters (first run in tenths of ms, second in
ms), beat count, high then low hits in order early / on / late, then
the within-date median level contrast. Each of the two digit strings
gives one digit per beat in order. Add 4 for early, 2 for on, 1 for
late. For instance 2 means only on, 0 misses all three. The final
two numbers in the second run give equal-spacing high hits and trials.

[check.py](check.py) decodes the same audio another way and independently
fits the clocks, walks every window and checks the codes and equal-spacing
counts. It shares SciPy filtering and peak selection. This checks the
arithmetic and timing, not the identity of a sound.

**Earlier views.** For each key, listing the same bucket with the
prefix through the date and hour 12 (then 13 if needed) found a WAV
earlier in the same four-hour slot on all 87 dates on 26 December 2026.
Thus the first-file rule of [T-1568](../monterey-codas/mars_scan.py)
selects another file in the live listing. A past listing could differ.
The 16 kHz stream in #2734 covers all 87 dates. Allow overlap down to
the second with that view.

Expected results are four synthetic tests, 87 distinct dates and hashes,
37 first-run skips, then 26 supported dates and 596 beats. The last
decision line is `fail fail retire` before the two additional year
summaries. The independent check reports 0 and 596 beats, respectively.
See the [result and limits](../../theories/failed/monterey-ping.md).
