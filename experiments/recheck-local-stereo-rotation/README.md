# T-2946 · Within-block stereo-delay forecast

[Result](../../theories/failed/local-stereo-rotation.md) · [Frozen plan](plan.md) · [#3129](https://github.com/DenisSergeevitch/whales2human/pull/3129)

Use the 219 numbered WAVs 1204–1422 from [S07, WhAM release a2e5d6dd](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be), the [S19A retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset), and `sw15_061bprh10.mat` from [S06 Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2). The scripts check the T-914 manifest and every source hash. Crop 1390 is checksum-verified and has no S19A match. The scripts use local inputs only.

Tested with Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. From the repository root, point the three arguments to your copies of the WAV directory, CSV and MAT file. The commands below use a POSIX shell.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -I experiments/recheck-local-stereo-rotation/score.py S07_DIR RETAG_CSV S06_MAT > score.json
python -I experiments/recheck-local-stereo-rotation/check.py S07_DIR RETAG_CSV S06_MAT --expect score.json
```

Expect 218 mapped clips, 214 measured and 107 measurable focal targets. The primary retrospective result is 99 codas in seven blocks, with equal-block MAEs of 1.283725, 1.477327 and 1.709846 µs for carry-forward, aligned and displaced increments. The time-ordered result is 32 codas in three blocks, with 1.610243 and 2.232029 µs for carry-forward and aligned increments. Both frozen predictions fail. On the same 32 cases, the retrospective correction yields 1.457467 µs. The check compares extraction counts and every primary and time-ordered block's MAE. The scorer's optional `--cases` argument writes individual errors and pair misses to a private path.

WhAM audio by Paradise et al. and the Dominica Sperm Whale Project, [S07](../../SOURCES.md#s07-wham-clips), CC BY 4.0. Pose by Jacobs et al. and the Dominica Sperm Whale Project, [S06](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0. Retagged annotation by Assayag, Gero, Paradise and Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment), separate dataset terms unclear. Credit [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) for the stereo manifest and method, [#1474](https://github.com/DenisSergeevitch/whales2human/pull/1474) for the orientation projection, and [#2946](https://github.com/DenisSergeevitch/whales2human/pull/2946) for the calibration and original comparison.
