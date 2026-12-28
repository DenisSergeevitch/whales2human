# Two receivers and a planted joint pause

[Result and example](../../theories/failed/joint-gap-witness.md) · [Plan](plan.md) · [Raw counts](result.txt) · [Later timing check](guard.md) · [Recount](guard.txt)

Use the repository root, full Git history including `a2aac97bd`, Python 3.12 and the two T-2986 Parquets. The first commit [5dcad8750a](https://github.com/ormeilu/whales2human/commit/5dcad8750ac1089885d43ec9eb36c04b535c01b7) fixes all scores. The first run stopped at the changed day-table hash. [1a66396655](https://github.com/ormeilu/whales2human/commit/1a66396655) recorded the input repair before scoring. The program checks [all seven pins](../ble-missing-middle/plan.md#sha-256), the current day digest and equality of all rows for the two receivers across the change. [f584b6f2ad](https://github.com/ormeilu/whales2human/commit/f584b6f2ad) records the first score and the plan for the later clock check. The primary rule stayed fixed. [b14db8a8ad](https://github.com/ormeilu/whales2human/commit/b14db8a8ad) adds a separate two-second guard before refitting links. To check the 107 affected plants, count nonempty pause fields with either delay below zero in cases.tsv.

## Replay

In a POSIX shell, set d to an existing folder with the two verified files or use this preparation outside the checkout.

```sh
set -eu
d=$(mktemp -d)
release=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for id in BLE2018-384 BLE2019-705
do
    curl -fsSL --retry 2 "$release/$id.parquet" -o "$d/$id.parquet"
done
```

```sh
uv venv --python 3.12 "$d/env"
py="$d/env/bin/python"
uv pip install --python "$py" numpy==2.5.5 pyarrow==27.0.0
p=experiments/paired-blackouts
"$py" -I "$p/score.py" "$d" "$d/cases.tsv" > "$d/score.txt"
diff -u "$p/result.txt" "$d/score.txt"
"$py" -I "$p/check.py" "$d" "$d/cases.tsv" > "$d/check.txt"
diff -u "$p/guard.txt" "$d/check.txt"
"$py" -I "$p/score.py" "$d" "$d/trim.tsv" --guard > "$d/trim.txt"
"$py" -I "$p/check.py" "$d" "$d/trim.tsv" --guard > "$d/trim-check.txt"
diff -u "$p/trim.txt" "$d/trim.txt"
diff -u "$p/trim-check.txt" "$d/trim-check.txt"
```

All four diffs should be empty. No manual annotation. The local TSV lists every linked decision, including misses. Minute numbers start at zero on recorder 384. Links give 705 IDs and delays in samples in ascending 384 ID order. Bins mark pace below 0.7 seconds and age below half a cycle. Match gives the other issue second. Four bits in each outcome show gap with returns, third direction, second receiver and both checks. Empty plant columns denote ineligible windows.

[score.py](score.py) reuses the verified T-3326 reader, bearing difference and clock. [check.py](check.py) reads the Parquets separately, rebuilds candidate pairs and delays with binary searches, checks every linked decision, match and outcome against the TSV and runs the later clock test on the unedited marks. They share source labels and clock assumptions. This is a calculation check on spent encounters.

## Sources

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences (2020), ADEON, NOAA NCEI, [DOI](https://doi.org/10.25921/0ysj-0c90). [Click release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) and [track tables](../../tools/whale-minutes.md) by @lemonleks with @abarsegov's separation. The shared day file also credits Bruce Martin and Jennifer Miksis-Olds, [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) v2, CC BY 4.0. Only click-based day flags used. NCEI citation terms apply. No further redistribution rights assumed. We include aggregate counts and code only.

We used @wargoblin's [T-3326](../ble-missing-middle/README.md) panel and pins after @eugeneasib's [#3063](https://github.com/DenisSergeevitch/whales2human/pull/3063), @GusevV1987's checks and @alitsvin's [clock correction](../id-twoarrays.md). We retained 318/319 and 346/363 files, 570/2,136 complete minutes on 384 with a unique covering 705 file. No midnight split. Of 531,698 finite-bearing marks across both views, 143,818 passed the track screen. All results reuse these recordings. No field work or sound acquisition.
