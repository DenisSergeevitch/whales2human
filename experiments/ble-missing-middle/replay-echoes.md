# Replay the field checks

[T-3326](../../theories/current/ble-missing-middle.md) · [Results and limits](echoes.md) · [Before the pilot](echo-pilot.md) · [After the pilot](echo-plan.md). Run from the repository root. No manual annotation, resampling, mixing or access tokens.

## Count the main result without downloads

[The worksheet](echo-pairs.csv) has one E and one D row for each of the 67 matched comparisons outside development. Each time is a zero-based 16 kHz sample within that file. At 384 use a,b and at 705 use c,d. Suffixes 0–2 are the earlier, middle and later marks of a train. Empty raw fields indicate a failed measurement screen on that triplet. `returns_D` counts additional local return candidates for D, zero by convention for E.

For the 1 ms allowance, 32 samples cover two uncertain marks. Use integer arithmetic for the 1415/1385 ratio. Count rejections required on **both** measures of the same event.

```sh
python3 -I - <<'PY'
import csv
from collections import Counter
from pathlib import Path
p = Path("experiments/ble-missing-middle")
with (p / "echo-pairs.csv").open() as f:
    rows = list(csv.DictReader(f))

def reject(r, source, paths):
    a, b = [[int(r[f"{source}_{k}_{i}"]) for i in range(3)] for k in paths]
    for i, j in [(0,1), (1,2), (0,2)]:
        u, v = a[j]-a[i], b[j]-b[i]
        if 1385 * (max(u,v)-32) > 1415 * (min(u,v)+32):
            return True
    return False

for source in ("table","raw"):
    totals = Counter()
    n = 0
    for e, d in zip(rows[::2], rows[1::2]):
        assert e["pair"] == d["pair"] and (e["reference"],d["reference"]) == ("E","D")
        if not all(v for r in (e,d) for k,v in r.items() if k.startswith(source+"_")):
            continue
        n += 1
        for r in (e,d):
            totals[r["reference"]] += all(reject(r,source,x) for x in ("ab","cd"))
    print(source, n, totals["E"], totals["D"])
PY
```

Expected `table 67 0 66` and `raw 43 0 42`. This verifies the arithmetic, including abstentions. Recovering the times requires the files below.

## Rebuild from source

Follow [Set up](README.md#set-up) and the two Parquet downloads under [Rebuild the cases](README.md#rebuild-the-cases-from-clicks). Use the same shell with `p`, `py` and `d`. The tested versions are Python 3.12.16, NumPy 2.3.5, PyArrow 25.0.1, SciPy 1.18.1, Numba 0.68.1 and SoundFile 0.14.0. Use the same single-thread settings. Other BLAS or audio builds may change borderline detections.

### Blake Escarpment

62 original four-channel recordings (1.745 GB), including all 17 from the first audio test. The loop skips existing files. The readers verify SHA-256 before processing. [First 17 pins](audio.sha256) · [45 more](echo.sha256) from @GusevV1987 via [@eugeneasib](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/noaa.sha256). [Tables and detector pins](audio-plan.md).

```sh
mkdir -p "$d/flac"
root=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
for pins in "$p/audio.sha256" "$p/echo.sha256"
do
    while read -r hash file
    do
        id=$(printf '%s' "$file" | cut -c5-7)
        if [ ! -f "$d/flac/$file" ]; then
            curl -fsSL --retry 3 "$root/adeon_ble_amar$id.1-2-3-4.16/audio/$file" -o "$d/flac/$file"
        fi
    done < "$pins"
done
"$py" -IB "$p/return_score.py" "$d" "$d/flac" "$d/echoes.csv" > "$d/echo-result.txt"
diff -u "$p/echo-result.txt" "$d/echo-result.txt"
"$py" -IB - "$d/echoes.csv" > "$d/echo-pairs.csv" <<'PY'
import csv, sys
with open(sys.argv[1]) as f:
    data = csv.reader(f)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(next(data)[1:31])
    for r in data:
        if r[0] == "flanks" and r[3] not in {"20191030", "20191031"}:
            out.writerow(r[1:31])
PY
diff -u "$p/echo-pairs.csv" "$d/echo-pairs.csv"
"$py" -IB "$p/return_cases.py" "$d" "$d/flac" > "$d/echo-cases.txt"
diff -u "$p/echo-cases.txt" "$d/echo-cases.txt"
```

Expect three empty diffs. [Selection](returns.py) · [waveform measurement](return_wave.py) · [scoring](return_score.py) · [earlier cases](return_cases.py).

- [echo-result.txt](echo-result.txt) prints E/D, pilot then check dates. The flagged rows repeat the pilot eligibility rule. The geometry rows use the main rule. Tempo columns are 384, 705 and both. The ratio columns use 1.1, 1.3, 1.5 and 2. Raw lines show common support and the table test on the very same comparisons. `alternate` rows report **compatible** alternatives. Their settings are bearing tolerance in degrees, timing allowance per mark in samples and speed in m/s.
- The full local `echoes.csv` includes pilot and check dates and both matches. Pair numbers restart in each date split and comparison type. Only the centre rows have the ungated one-channel score. `first` and `second` are remeasured W peaks, `dB1` and `dB2` their energies over median noise, `repeats` the zero-drift count, `plus50` and `plus100` the shifted scores in the same windows.
- [echo-cases.txt](echo-cases.txt) preserves the [first 24](cases.csv) in shift-zero order. W is the recorder with the wider separation. Signed gaps are in samples. R needs exactly one hit for each projection. A dash means abstain. A one in ratio, flip, Wpace, Rspan or WrawP denotes rejection by that check. `returns` counts plausible extra returns on W and `repeats` uses the same one-channel rule. The three alternative bits follow the settings above in order. Final columns count R hits per gate. The last rows locate all successes and ambiguous peaks in the original recordings. Case 7 uses the files starting at 09:46:18 on 384 and 09:39:58 on 705 on 31 October 2019, recorder clocks.

### Mauritius and the Azores

This block can run independently after [Set up](README.md#set-up). About 520 MB. Use the [S130](../../SOURCES.md#s130-mauritius-sparring) public CIAN release and [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) on Zenodo. Only original data are fetched. Do not fetch or run external notebooks. Five [table](../sparring-raw.sha256) and [WAV](../optical-times/inputs.sha256) pins and [three MAT pins](../recheck-echo-direction-native-traces/plan.md#inputs-and-known-results) are checked by [mobile.py](mobile.py).

```sh
mkdir -p "$d/other"
cian=https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data
for s in 081356 085452
do
    name=20230504_${s}_validated_clicks.csv
    curl -fsSL --retry 3 "$cian/ground_truth_acoustic/$name" -o "$d/other/$name"
    name=20230504_${s}UTC_V12.wav
    curl -fsSL --retry 3 "$cian/raw_audio/$name" -o "$d/other/$name"
done
name=localization_optical_dataset.csv
curl -fsSL --retry 3 "$cian/ground_truth_optical/$name" -o "$d/other/$name"
for suffix in data dive echo
do
    name=sw17_196a_$suffix.mat
    curl -fsSL --retry 3 "https://zenodo.org/records/3981161/files/$name?download=1" -o "$d/other/$name"
done
"$py" -IB "$p/mobile.py" "$d/other" > "$d/mobile-result.txt"
diff -u "$p/mobile-result.txt" "$d/mobile-result.txt"
```

Expect an empty diff. In [mobile-result.txt](mobile-result.txt) the Mauritius centre checks give counts exceeding the two shallow-water limits. Pace results give the number eligible followed by rejections at 1, 2 and 4 ms. `prior` tests the first interval of the same complete sets. The Azores rows give numbers tested and failures for native pairs and triples, including a common subset for the shifted index. Only the tag gives marked echoes. Those are annotated times, without raw waveform checks.

## Attribution and independence

The [Blake source and terms](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) credit University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI. We reuse @lemonleks's [T-2986](../../tools/whale-minutes.md) release, @abarsegov's lander detector, the T-1600 clock correction and T-3063's panel. All recordings were available to earlier studies.

For Mauritius credit Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano, Olivier Adam and Pascale Giraudet, La Voix des Cachalots, Longitude 181, Un Océan De Vie and Label Bleu Productions for the study, fieldwork, video and assignments. [S130](../../SOURCES.md#s130-mauritius-sparring) documents prior use and the unverified separate media terms. No source media or original tables are included. For the Azores credit Pernille Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen, [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg), CC0. Thanks to the teams behind T-2545, T-2856, T-2800 and T-3077 for the input checks and interpretation.

OpenAI Codex wrote the public analysis. Separate Sol runs reconstructed the Blake catalogue matches from the pinned tables, checked the waveform results from the supplied centre and flank times, recounted the earlier 24 using the original detector and reconstructed the Mauritius and Azores scores from their sources. The numerical checks agreed. All read the same specifications and observations. There was no independent annotation or biological replication.
