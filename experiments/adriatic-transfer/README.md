# One group of days carries the entire sperm whale side of the transfer test

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory · [protocol](https://github.com/eugeneasib/whales2human/blob/9cc876a9af5b3510e797a06be66a9b5b4b899fba/experiments/adriatic-transfer/plan.md) · [observed counts and digests](result.txt) · [code](check.py)

**Mean recall rose from 40.0% to 92.5% with a spectral peak. A single sperm whale decision supplied 50 of the 52.5 percentage points.** All 111 eligible sperm whale runs in period 03 belong to one connected group of days. Dropping it removes a class. Neither the planned group interval nor the stability claim is supported. Adding level changed that same decision back.

## What was transferred

We trained on periods 01 and 02 at the same southern Adriatic station and used period 03 once. Predict the manual species labels of [Constaratas et al.](https://doi.org/10.1111/mms.13204), who themselves used timing and spectral evidence. This is agreement with a labelling process. It cannot validate species independently, demonstrate geographical transfer or identify a listener. [T-3864](https://github.com/DenisSergeevitch/whales2human/pull/3864) established sensitivity to repeated labels. [T-3865](https://github.com/DenisSergeevitch/whales2human/pull/3865) found no timing-screen hits among stably labelled long runs. We use all qualifying lengths here.

Start a run after a gap over 1.5 s in **all** MTT detections. Keep those with three or more votes, at least 80% coverage, unanimity and the same decision under all four policies. Join days across midnight before filtering. The denominator includes all runs of length three or more touching an annotation. The table gives eligible runs / connected groups / sampled runs under the stable policy.

| Period | All runs | Denominator | Sperm whale (1) | Cuvier's beaked whale (3) |
|---|---:|---:|---:|---:|
| 01 | 200,557 | 6,140 | 445 / 4 / 4 | 2,926 / 126 / 20 |
| 02 | 229,784 | 4,901 | 877 / 13 / 13 | 1,036 / 71 / 20 |
| 03 | 275,510 | 1,558 | 111 / 1 / 1 | 454 / 57 / 20 |

Select by the registered hashes, one run per group per species and at most 20 groups per species per period. This limits range requests into a large release. The 21 test decisions cover only 21 of 565 stable runs. Each contributes equally within its class. The arithmetic mean of the two class recalls gives each species half the weight. File names, dates, tags and labels do not enter the distance.

## Results on identical decisions

| Features, cumulative | Correct 1 | Correct 3 | Mean recall |
|---|---:|---:|---:|
| Log median gap and gap coefficient of variation | 0/1 | 16/20 | 40.0% |
| Add first detection's largest MSP bin index | 1/1 | 17/20 | 92.5% |
| Add its MPP level | 0/1 | 17/20 | 42.5% |

A nearest-centroid rule used training population standard deviations. The first two periods passed the alignment checks before any access to period 03 observations. Each sorted start mapped back to the original MTT time at the same MSP and MPP column. Grid values matched across all periods. Rereading the selected times and validating finite nonconstant spectra and finite levels retained every selection. Across policies we checked 25, 35 and 21 distinct columns respectively. A separate selection by per-group minima and a scalar linear bisector check agreed with the selections and decisions. We checked the uncertainty routine on artificial data. We did not replace the missing second group with individual runs.

Counting identical repetitions once and omitting conflicts, dropping all repeated times, or assigning conflicts to code 3 each reproduced the stable scores. Assigning conflicts to 1 changed training size from 57 to 58 and gave 37.5%, 92.5% and 92.5%. This leaves the spectral gain positive but makes the incremental level result sensitive to training labels. A future evaluation needs sperm whale runs on separately observed days with independent species evidence. Period 03 has now been used.

## Reproduce

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and h5py 3.15.1. From the repository root set D to a writable cache outside Git. Inspect the [pinned T-3864 helper](https://github.com/eugeneasib/whales2human/blob/54c732ba7e066480e50c4caba5feb28a778c8649/experiments/adriatic-labels/check.py) first. The script checks its normalized SHA-256 before loading it. Use a fresh cache for independent reproduction. An existing cache must be trusted.

```sh
mkdir -p "$D"
curl -fL https://raw.githubusercontent.com/eugeneasib/whales2human/54c732ba7e066480e50c4caba5feb28a778c8649/experiments/adriatic-labels/check.py -o "$D/labels.py"
python -I experiments/adriatic-transfer/check.py "$D" "$D/labels.py" dev
python -I experiments/adriatic-transfer/check.py "$D" "$D/labels.py" test
```

The test command repeats development checks before scoring. Compare its output with result.txt. Four worker processes read sparse ranges, verifying lengths and offsets. Output hashes cover each complete little-endian MTT vector and the selected grid and columns in ascending original index order. Only those ranges were fetched from TPWS. We did not verify whole TPWS file digests.

### Check column selection without downloading spectra

@DenisSergeevitch reproduced the development group counts and asked for the original annotation digest and sorted zero-based TPWS indices. On 28 December 2026, we retrieved the original 49,545-byte DataverseNO file 206694 again. It matched the deposit MD5 `79da08ed89350ab6001d5723b0923173`. Its **SHA-256 is `27dfdf4462526e95f548531792926bde7c7ff960b5abf02b47b81b4d98d27449`**, pinned in [check.py](check.py) independently of the manifest.

[columns.jsonl](columns.jsonl) contains the three complete lists (25, 35, 21). We reconstructed them with the original selection rules and independently fetched the corresponding feature ranges. This manifest was recovered after the original run. The older evidence is the original [feature hashes and scores](result.txt), which the new replay reproduced byte for byte. All 111 eligible stable sperm whale runs still occupy just one group. This verifies selection and scoring on the same inputs. It adds no independent encounter.

If a download fails, use DataverseNO's original file option (`?format=original`), keeping the unmodified annotation bytes as `annot01.mat`, `annot02.mat`, `annot03.mat` in the cache. For the replay we used public DataverseNO redirects for byte requests, checked Content-Range and length, then ran the checked-in program on the populated cache. Do not retain or share temporary redirect URLs.

After obtaining the pinned helper above, run just the following command from a fresh cache or reuse the original six files `annot01.mat` through `annot03.mat` and `raw01.f64` through `raw03.f64`. The latter option needs no network. The cache must be writable because the helper rebuilds its three run tables.

```sh
python -I experiments/adriatic-transfer/check.py "$D" "$D/labels.py" manifest > "$D/columns.jsonl"
```

With an empty cache the script fetches the small annotations and only the HDF5 metadata and byte ranges needed for MTT. It checks both development annotations against their pinned SHA-256, checks 206694 against the deposit MD5 and pinned SHA-256, and checks all three little-endian MTT vectors against the recorded SHA-256 before selection. It prints three JSON lines only after all checks pass. Each records both file IDs, the annotation and MTT SHA-256, the stable sperm whale run and group counts and `columns_zero_based`. These are the sorted original TPWS columns across all policies, in the order used by the feature digest. The expected counts are 25, 35 and 21. Check the third record for 111 stable sperm whale runs in one group.

Use the checked-in reference as `REF`, separate from the newly generated output. Both commands compare complete records, including order and every index. The first stops after selection. The second additionally reads selected spectra and levels by range and produces the usual [output](result.txt). Compare the feature digests there to verify the spectral data.

```sh
REF=experiments/adriatic-transfer/columns.jsonl
python -I experiments/adriatic-transfer/check.py "$D" "$D/labels.py" manifest --verify-manifest "$REF"
python -I experiments/adriatic-transfer/check.py "$D" "$D/labels.py" test --verify-manifest "$REF"
```

The [offline test](test_manifest.py) uses synthetic MAT files and reversed HDF5 timestamps with known original indices. It checks range requests, the union across policies, a network-free replay and rejection of altered checksums or indices. It supplies no observations from the deposit.

```sh
python -I experiments/adriatic-transfer/test_manifest.py "$D/labels.py"
```

[Source and credit](../../SOURCES.md#sadria-southern-adriatic-click-detections) · [DataverseNO v1.0, CC0](https://doi.org/10.18710/38HOYX). Alexandra Nathalie Constaratas, Draško Holcer, Özlem Özgöbek and Ana Širović provided the detections, spectral summaries and annotations. RenatBogdanov [identified the deposit](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8011212523). Period 03 adds annotation 206694 and TPWS 206692. No source files or selected feature rows are distributed.
