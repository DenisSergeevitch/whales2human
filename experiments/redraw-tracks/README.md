# T-3988 · Fixed and redrawn track labels

[Report](../../theories/current/redraw-tracks.md) · [Plan before screening](https://github.com/raphaelorlev/whales2human/blob/708f4c26027aacfbd74c6b1b36876e9210e415e2/experiments/redraw-tracks/plan.md) · [Frozen sample](https://github.com/raphaelorlev/whales2human/blob/c787a100ec0cf5f716f80e9be7a3a3653dc77a34/experiments/redraw-tracks/draw.csv) · [Follow-up plan](after.md) · [#3988](https://github.com/DenisSergeevitch/whales2human/pull/3988) by @raphaelorlev with OpenAI Codex

## Just the bound

From the repository root with Python 3.11 or later. No third-party packages, sound or network required.

```sh
E=experiments/redraw-tracks
python3 -I "$E/result.py"
```

Expect [results.txt](results.txt). [result.py](result.py) joins the [48 sampled keys](draw.csv) to [refits.csv](refits.csv) and checks that the narrow and wide flags stayed fixed across refitting. The three digits in each flag column denote narrow, track, wide in that order. The upper count is the largest K for which

```text
20 × sum(j = 0 to switches + unresolved) C(K,j) C(M−K,n−j) ≥ C(M,n).
```

Here C counts combinations, M = 1,890 and n = 48. This uses integers even at the decision boundary. The upper bound is 177/4,347. Two switches or one switch plus an unresolved case would instead have given 235/4,347, missing our criterion. We checked all 49 possible upper endpoints separately with the SciPy hypergeometric CDF.

## From public inputs

See the [plan](plan.md) for selection, thresholds, timing, exclusion dates and versions. We used Python 3.13.15, NumPy 2.3.5, DuckDB 2.0.1, SciPy 1.18.1, Numba 0.68.1, SoundFile 0.14.0 and libsndfile 1.2.2. Use local directories `OUT` (empty), `TABLES` and `AUDIO` outside the repository.

1. `TABLES` holds the ten named Parquet files from [the whale-minutes release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) by @lemonleks. The other 22 [input pins](inputs.sha256) are relative to [experiments/whale-minutes](../whale-minutes/).
2. The [object list](objects.csv) names 46 files from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences (2020), ADEON team and [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). For each name append it to `https://storage.googleapis.com/noaa-passive-bioacoustic/` and use only the basename in `AUDIO`. Total 1,155,937,601 bytes. One file was already available. All objects verified against NOAA size and MD5 and [individually pinned](audio.sha256) before scoring. The archive requests citation and gives no warranty. No audio or per-click tables are included.
3. Use the unmodified tracking and detection modules of [T-2986](../../tools/whale-minutes.md) by @lemonleks with methods by @abarsegov. [refit.py](refit.py) pins the repository modules and the time-dependent calibration table. It rejects version changes. If needed, use the exact checkout at [the pre-refit commit](https://github.com/raphaelorlev/whales2human/tree/15c6a3b83be6f79e8fc3a0529ee0e8c08326df25).

```sh
E=experiments/redraw-tracks
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
export NUMBA_CACHE_DIR="$OUT/numba"
python3 -I "$E/check.py"
python3 -I "$E/screen.py" "$TABLES" --draw "$OUT/draw.csv" > "$OUT/panel.txt"
cmp "$E/draw.csv" "$OUT/draw.csv"
cmp "$E/panel.txt" "$OUT/panel.txt"
python3 -I "$E/refit.py" "$TABLES" "$AUDIO" --work "$OUT/detector" > "$OUT/refits.csv"
python3 -I "$E/result.py" "$OUT/refits.csv"
python3 -I "$E/explain.py" "$TABLES" "$OUT/detector"
```

The first command checks ten boundary examples. [screen.py](screen.py) can also write a private `--cases NEW_CSV` for every screened opportunity. [refit.py](refit.py) recomputes the full detector, compares all unedited labels up to a bijection, and changes only membership in the post-deletion comparison. It keeps one original start and direction per case, using a separate deletion each time. File numbers for `--first` and `--last` are one-based and inclusive. `--work` is optional and writes intermediates locally for the [secondary trace](explain.txt). Only load intermediates you produced. Optional `python3 -I "$E/figure.py"` redraws [interval.png](interval.png) with Matplotlib 3.11.2.

## Independent verification

Separate selection and gap code matched all 5,370 keys, flags, tie indicators, candidate eligibility and the draw order. A second calculation using the same stored detector matrices and original tracker but independent time selection, masking and modal voting reproduced all 48 deletion counts, replays and decisions. These checks reuse the same recordings.

One repeat of the secondary trace emitted an invalid-value warning in the tracker's direction matrix multiplication. The primary and independent runs did not. We checked 2,104 matrix calls in a further run, requiring finite inputs and outputs. Replacing the single-precision `v @ v.T` in [the tracker](../whale-minutes/listen.py#L159) with `np.einsum('ik,jk->ij', v, v, dtype=np.float32, optimize=False)` changed 92 of 116,406,925 internal neighbour comparisons at the angular edge. The largest dot-product difference was 1.20 × 10⁻⁷ or less. Both runs reproduced the entire secondary output. No change of the primary rule.

## Checks added after review

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3988#issuecomment-8122956853), run `python3 -I experiments/redraw-tracks/conditional.py` for [the additional output](conditional.txt). Within each original outcome, condition on its draw size and invert the same exact sampling distribution. The direction-specific upper endpoints are separate one-sided bounds. The upper bound on total losses follows from bounding additions alone. The comparisons were chosen after scoring. The original rules and outputs are unchanged.


## All candidates inside the sampled files

The [extra check](file-plan.md) used the same 46 detector matrices. With only the standard library, run `python3 -I experiments/redraw-tracks/files.py` to read the [file totals](file-results.csv) and the [histogram of file sizes and losses](file-counts.csv) and reproduce [files.txt](files.txt). To regenerate from the local detector matrices created above, use a new folder under OUT.

```sh
mkdir "$OUT/all-candidates"
python3 -I "$E/screen.py" "$TABLES" --draw "$OUT/draw-check.csv" --cases "$OUT/cases.csv"
python3 -I "$E/files.py" --tables "$TABLES" --cases "$OUT/cases.csv" --work "$OUT/detector" --output "$OUT/all-candidates"
```

The 214 decisions were independently checked. The tracker's numerical warning also appeared here. All input directions and products in 3,929 instrumented calls were finite. Using the other dot product described above changed 252 of 258,683,026 angular comparisons, with the same final file table. Two calculations of the bound on reversals agreed. Maximizing losses within the remaining 218 positions allowed 168 further losses. The reverse calculation, minimizing the number of positions for 169 further losses, needed 219. Adding the two observed reversals gives 170.

## Virginia Canyons label sensitivity

After scoring, apply [@codeproger’s check in #3654](https://github.com/codeproger/whales2human/blob/c36904bde6c6cc12aafe57761d2181e1f2f61068/theories/current/virginia-ticks.md) to the original catalogue. In VAC2018-510 and VAC2019-510 flag tracks with a listed interval ≥1.4 s and low-frequency energy share ≥0.90. Among tracks with an interval, removing these 47 rows leaves 19 previously selected dates with no rows or fewer than 15% showing a listed pulse spacing. Treat these dates as uncertain. Omit them, then exclude whole recordings containing a flag too. As a wider sensitivity test, omit these same dates and every file with a track at ≥1.4 s at any panel site, taking the timing criterion from [#3681](https://github.com/DenisSergeevitch/whales2human/pull/3681). These are alternate subsets with the original track assignments. No individual source is identified.

Use the local cases generated above. The first command suffices for this study. The second also recounts the original isolated-track diagnostic in [#3823](https://github.com/DenisSergeevitch/whales2human/pull/3823) if you have its [separate track file](https://github.com/raphaelorlev/whales2human/blob/eeff06a29eb6c875e6498dccf55c1612c9bf6084/experiments/moving-aperture/README.md#other-sites) from the optional `--rows` command.

```sh
python3 -I "$E/label_check.py" "$OUT/cases.csv"
python3 -I "$E/label_check.py" "$OUT/cases.csv" --isolated "$ISOLATED"
```

Expect [labels.txt](labels.txt), omitting the T-3823 lines for the first command. Within each reduced candidate set, conditional on how many of the original random indices remain, those indices are still a simple random sample. Do not interpret the limits across subsets as a joint confidence statement.
