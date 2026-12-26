# T-3326 · Check a missing click against a second recorder

[Result and limits](../../theories/current/ble-missing-middle.md) · [First plan](plan.md) · [Waveform plan](audio-plan.md) · [Later diagnostics](guards.md) · [Can one echo explain it?](echoes.md) · [Field replay](replay-echoes.md) · [One doublet and the choice of peak](isolated.md) · [Replay directions and waveforms](replay-isolated.md)

For the four-channel comparison with known inputs see the [two tests and failures](mixtures.md) and [replay commands](replay-mixtures.md). The 2023/24 panel was used to develop the cancellation check. [The two test deployments](test-files.csv) use different dates and devices.

Start at the repository root on this branch. No manual annotation, credentials or changes to the detector are needed.

## Check the arithmetic offline

This short read of the published summaries requires only Python. It should print 24 comparisons, 22 vs 6 track gaps, then 1 → 13 and 21 → 22 waveform successes. For a check from the source files, continue below.

```sh
python3 -I - <<'PY'
import csv
from pathlib import Path
p = Path("experiments/ble-missing-middle")
rows = [r for r in csv.DictReader((p / "cases.csv").open()) if r["shift"] == "0"]
print(len(rows), *(sum(r[key] != "0" for r in rows) for key in ("g", "u")))
audio = [line.split() for line in (p / "audio-result.txt").read_text().splitlines()[1:1+len(rows)]]
for column in (5, 6):
    print(*(sum(r[column].split("/")[i] == "0" for r in audio) for i in (0, 1)))
PY
```

## Set up

Run the remaining blocks in the same shell. Python 3.12.16 on the original run. Downloads and caches stay outside the checkout.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-missing-middle
uv venv --python 3.12 "$d/venv"
py="$d/venv/bin/python"
uv pip install --python "$py" numpy==2.3.5 pyarrow==25.0.1 scipy==1.18.1 numba==0.68.1 soundfile==0.14.0
export NUMBA_CACHE_DIR="$d/numba" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
```

## Rebuild the cases from clicks

About 122 MB from [@lemonleks's release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes). Both implementations check the [seven hashes](plan.md#sha-256), including the five small tables already in the repository.

```sh
release=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for id in BLE2018-384 BLE2019-705
do
    curl -fsSL --retry 2 "$release/$id.parquet" -o "$d/$id.parquet"
done
"$py" -IB "$p/score.py" "$d" --cases "$d/cases.csv" > "$d/results.txt"
diff -u "$p/cases.csv" "$d/cases.csv"
diff -u "$p/results.txt" "$d/results.txt"
"$py" -IB "$p/recount.py" "$d"
```

Expect empty diffs and agreement on all 90 rows. The [first implementation](score.py) builds a delay matrix. The [second](recount.py) uses sorted time lists, rational interpolation and adjacency of flanks. Both were written by the same agent. The second reconstructs the comparisons from the inputs before checking their multiset against [cases.csv](cases.csv). It reports 22 vs 6 out of 24 by track, 22 vs 3 ignoring track labels, and 15 gaps among 20 unmatched overlaps. [Full flow and date breakdown](results.txt).

## Replay the same sound twice

About 487 MB from the NOAA mirror. The [replay](audio.py) checks the [17 FLAC hashes](audio.sha256), [detector and calibration hashes](audio-plan.md), reconstructs all cases with the second implementation and runs the unmodified detector at both peak spacings.

```sh
mkdir -p "$d/flac"
root=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
while read -r hash file
do
    id=$(printf '%s' "$file" | cut -c5-7)
    curl -fsSL --retry 2 "$root/adeon_ble_amar$id.1-2-3-4.16/audio/$file" -o "$d/flac/$file"
done < "$p/audio.sha256"
"$py" -IB "$p/audio.py" "$d" "$d/flac" > "$d/audio-result.txt"
diff -u "$p/audio-result.txt" "$d/audio-result.txt"
```

Expect an empty diff. In [audio-result.txt](audio-result.txt) the original detector agrees with all 48 presence masks at ±12 ms. At ±2 ms the counts with both directions are 1 → 13 close and 21 → 22 control. The time tolerance stays fixed within each comparison.

## Inspect one gain

Case 7, 31 October. On 384 the witness clicks are 809 samples apart. On 705 the projected centres are 7,512,419 at 106.50° and 7,512,313 at 131.85°. Track 4 has no qualifying non-echo mark between samples 7,501,373 and 7,522,855. Inspect the peaks near those projections before assigning tracks.

```sh
"$py" -IB - "$d" <<'PY'
from pathlib import Path
import runpy, sys
p = Path("experiments/ble-missing-middle")
sys.path.insert(0, str(p.parent / "adeon"))
import lander
path = Path(sys.argv[1]) / "flac" / "AMAR705.20191031T093958Z.flac"
data = runpy.run_path(str(p / "audio.py"))["picks"](path, lander)
for width, (t, b) in data.items():
    print(width, [(int(s), float(a/10)) for s, a in zip(t, b) if 7512200 <= s <= 7512532])
PY
```

```text
8 [(7512418, 106.6)]
2 [(7512314, 131.3), (7512418, 106.6)]
```

The two peaks are 104 samples (6.5 ms) apart. Both are within one sample of the respective predictions. Bearings are array-relative.

## Read the derived files without the downloads

- `cases.csv` has one row per match. Filter `shift` to 0 for the 24 main comparisons. The other rows reclassify the second projection at +120 or −120 ms. `day` uses corrected UTC. `file384` and `file705` are original recording stamps. `minute` starts at zero on 384. `target` is the recorder being checked (R), the other is the witness (W).
- `ids` gives W1/R1/W2/R2, ordered by W track number. `close` and `control` are two zero-based centre indices in the screened W tracks within that minute. `sep` and `refsep` are absolute **unshifted** projected separations in samples (16 per ms).
- `g,u` mark a track gap for the close pair and its control. `h,v` mark a missing direction at ±12 ms ignoring track and echo labels. In each mask 0 means neither missing, 1 first only, 2 second only, 3 both. For exactly one close track gap, `R/20` gives the difference in mean flank level in dB, `W/10` the difference at the witness centre, missing minus retained.
- `audio-result.txt` numbers the zero-shift rows from 1. `disjoint` flags retention after dropping repeated witness centres. `same12` counts agreements out of two. Each `8/2` entry is a pair of missing-direction masks at the two spacings. A zero is success. `-/-` and `None` skip direction swaps and delay comparisons at separations ≤4 ms. Positive delay margins favour the train's own flanks.

## Provenance

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire and JASCO Applied Sciences, ADEON team (2020), [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), NOAA NCEI. Blake Escarpment AMAR384 and AMAR705, 16 kHz, four channels, accessed 26 December 2026. [NCEI access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data) apply. Only derived counts and locators are included.

We used [T-2986](../../tools/whale-minutes.md) by @lemonleks, [@abarsegov's detector](../adeon/lander.py), [the clock correction](../id-twoarrays.md) from @alitsvin and [@eugeneasib's panel](https://github.com/DenisSergeevitch/whales2human/pull/3063), including @GusevV1987's checksums. Repository inputs are pinned from `a2aac97bd`. The day screen uses only `kind` from clicks. The same day table also credits [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), Bruce Martin and Jennifer Miksis-Olds, [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. The hourly labels were unused.
