# T-3826 · Replay a change in recorded level

[Result](../../theories/failed/reheard-level.md) · [Original plan](https://github.com/raphaelorlev/whales2human/blob/b953b0b528bb7aee1466513bc09adbe96131da7d/experiments/reheard-level/plan.md) · [Input manifest clarification before scoring](plan.md#before-scoring) · @raphaelorlev with OpenAI Codex · [#3826](https://github.com/DenisSergeevitch/whales2human/pull/3826)

## From the saved results

Run from the repository root with Python 3.13 and NumPy 2.3.5. No external data needed.

```sh
E=experiments/reheard-level
python3 -I "$E/report.py"
python3 -I "$E/report.py" --each
```

Compare the first command with [report.txt](report.txt). Expect 50 joint windows over 24 pairs and 0.443942 dB, below the 1 dB criterion. The second command prints pair means for secondary contrasts too. Optional `python3 -I "$E/figure.py"` redraws the figure with Matplotlib 3.11.2.

[windows.csv](windows.csv) has one row per recording, reference time `a` and relative amplitude `r`. `catalogue` means fewer than nine marks to set a direction, `train` means the earlier detections failed the regular train rule. `pre` is the earlier median. `host_n` and `late_n` count later peaks in the host and displaced controls. The latter runs only at half amplitude. For each gain `post`, `listed` and `changed` are later medians before a gain, after editing the list, and after redetecting the sound. `post_n`, `list_n` and `new_n` are their counts. `shared` counts matches in the unchanged and changed sound, `base_shared` and `new_shared` are medians restricted to those matches. `entered` counts unmatched changed peaks and `assigned` counts those matching an original catalogue mark. Blank medians have fewer than four peaks or no eligible earlier observation.

## From four-channel sound

Use the [NOAA ADEON archive](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) by University of New Hampshire and JASCO Applied Sciences, ADEON and NOAA NCEI, [DOI](https://doi.org/10.25921/0ysj-0c90). Each `object` in [clips.csv](clips.csv) is relative to `https://storage.googleapis.com/noaa-passive-bioacoustic/`. Keep only the basename in `AUDIO`. Use [@lemonleks's T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) for the eight external [Parquet files](inputs.sha256) in `TABLES`. Both directories must be outside the checkout. Use the access and credit terms at the linked sources. No field sound is distributed here.

See [the plan](plan.md) for the exact thresholds and versions. Tested with Python 3.13.15, NumPy 2.3.5, SciPy 1.18.1, DuckDB 2.0.1, SoundFile 0.14.0, libsndfile 1.2.2 and Numba 0.68.1. Use an empty working directory outside the checkout for `OUT`. The detector is [lander.py](../adeon/lander.py) by @abarsegov. Its code, the arm geometry table, the clip inventory, eight external tables and 66 audio objects have [fixed hashes](sound.py) checked before detection.

```sh
E=experiments/reheard-level
export NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export NUMBA_CACHE_DIR="$OUT/numba"
python3 -I "$E/check.py"
python3 -I "$E/run.py" "$AUDIO" "$TABLES" > "$OUT/windows.csv"
python3 -I "$E/report.py" "$OUT/windows.csv"
```

The first command checks eight boundary examples including a median of 35 versus 21 dB. Expect all 8,214 assigned marks found in isolation. Optional `--private "$OUT/peaks"` on the second command saves intermediate detection lists in a new local directory for checking. Keep them private. [sound.py](sound.py) constructs the digital sums. [run.py](run.py) extracts each window. [report.py](report.py) refuses an incomplete inventory. No manual scoring or threshold adjustment.

## Verification

A separately written replay from the original waveforms on pairs 1, 19 and 32 matched all 625 source marks and the primary admission and level results at all 24 reference times. Applying independent scoring to the detection lists of all 33 pairs gave the same 264 decisions, 58 admissions, 50 joint readings and 24 pair means. Integer sample and floating time comparisons agreed. The two implementations gave the same bootstrap endpoints.

The first run stopped during an array cast in pair 25. We reduced the size of the temporary arrays to one second, retaining double precision for the sum and single precision on output. **The band filter still sees the entire clip.** We checked every intermediate list for all 49 completed clips and all 392 earlier rows against the new run. They agreed. No exclusion, method or threshold changed.

## Checks added after review

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3826#issuecomment-8122954705), run `python3 -I experiments/reheard-level/after_review.py` for [the additional output](after_review.txt). On the same windows compare the sign-adjusted difference of the two later medians with the original score, then recompute with shared detections only. The table gives equal-window as well as equal-pair weighting when stratifying on the observed entry of an extra peak. The comparisons were chosen after scoring. The original rules and outputs are unchanged.
