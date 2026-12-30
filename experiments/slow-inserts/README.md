# Replay T-4442 · Adding slow clicks to real hunting sound

[Question and results](../../theories/current/slow-inserts.md) · [Plan](plan.md) · [#4442](https://github.com/DenisSergeevitch/whales2human/pull/4442) · @Serouce with OpenAI Codex

## From the committed counts

From the repository root with Python 3.12 and NumPy. These commands need no network or recordings.

```sh
python3 -I experiments/slow-inserts/cohort.py
python3 -I experiments/slow-inserts/score.py
python3 -I experiments/slow-inserts/sensitivity.py
```

Expect ten weeks, 74 directed transfers, 592 placements. The 400 ms slow cuts gave 223 rescues versus 32 with 90 ms in 14,244 distant opportunities. The difference was +1.341 points, +0.751 to +1.491 after deleting any date in both roles. The two-second-earlier cuts gave 207 versus 27. The post hoc sensitivity removes all three dates whose first recovered gap was ≥9 s.

* [dates.csv](dates.csv) gives host ISO week, recording, printed A onset in seconds, A and B angles, published and remeasured earlier counts, grid, measured series (group start / strongest peak in samples from file start), real pre and post counts, and B peak samples relative to floor(a)−82 s. [cohort.py](cohort.py) uses the dev/spent dates from [#1863](https://github.com/yesetsissenov/whales2human/blob/4f9901a7d06b8ab3c4fff234c4c811eb5809803c/experiments/aeon-coupling-dates.csv).
* [trials.csv](trials.csv) has 74 × 8 × 2 lengths × 2 sources. Phase k means k/8 s. Prior is two seconds earlier at the donor. Cuts and hits count attempted and matched donor peaks. Pre and clean refer to unedited B at moved clock times. Lost and new compare normal detection against clean. Fixed uses the same mixture with the clean host noise powers. Far, far_lost and far_fixed count distant opportunities and their losses under each threshold. Rescued counts distant losses restored with clean powers, outside counts those sharing no second with an edit, samples gives the restored positions on the same clock as field in dates.csv.
* [score.py](score.py) checks every clean and distant denominator against field and every rescue against those positions. It draws dates jointly for hosts and donors and uses the product of the two multiplicities, excluding self-pairs. The bootstrap describes these ten weeks. The table entries and the eight phases are dependent.

## From audio

Tested with Python 3.12.10, NumPy 2.5.3 and SciPy 1.18.1. Limit BLAS and OpenMP threads to one per worker. The last argument to replay.py is the worker count. These example paths keep all audio and fresh results outside the repository. Use an empty output directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -I experiments/slow-inserts/test.py
python3 -I experiments/slow-inserts/audio.py ../slow-inserts-pcm
python3 -I experiments/slow-inserts/replay.py ../slow-inserts-pcm ../slow-out 3
python3 -I experiments/slow-inserts/score.py ../slow-out
python3 -I experiments/slow-inserts/check.py ../slow-inserts-pcm ../slow-out
python3 -I experiments/slow-inserts/future.py ../slow-inserts-pcm ../slow-out
```

Allow several minutes. The [fetcher](audio.py) asks the NOAA bucket for WAV headers and ten PCM ranges (326.4 MB). It checks the size against [T-2038](../slow-listeners/sha256.csv) and verifies [our range digests](ranges.sha256). The headers carry four channels, 24 bits, 16 kHz. With t = floor(a), each byte range is [72 + 192000 × (t−125), 72 + 192000 × (t+45)). We did not download or hash each complete WAV. The original whole-file hashes remain in T-2038.

[detector.py](detector.py) runs the repository [lander detector](../adeon/lander.py) with SciPy filtering, vectorised energy and peak selection. [test.py](test.py) compares these kernels against the original loops on a generated trace and checks PCM and boundaries. The optional JIT compiler is unnecessary. [replay.py](replay.py) writes dates.csv and trials.csv. The plan and code before scoring are preserved in [c789056](https://github.com/Serouce/whales2human/commit/c789056d4d610b776c635b7e5fab4d5a9e9f5a3f) and [d444b4f](https://github.com/Serouce/whales2human/commit/d444b4fcc).

[check.py](check.py) independently predicts lost distant peaks using the original assigned B times, separate PCM decoding, a new reconstruction of the edited seconds and the ratio of eight-sample power to the median for that second. Expect 56,976 opportunities over the four conditions, 6,764 in seconds with nearby edits including a guard, 489 predicted and observed, zero disagreements. [future.py](future.py) is the post hoc single-cut test. Expect 19/19 and 112/112 with slow cuts, 13/13 and 106/106 with earlier cuts. It checks the unaltered prefix on all channels. No manual review or modification of peaks.

## Sources

University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI, [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Accessed 28 December 2026. No named licence in the ledger. NOAA requests citation and offers no warranty. Only code and derived measurements are included. @yesetsissenov identified the source. @abarsegov supplied the T-2038 direction calibration, inventories and event method. See the [input revision](https://github.com/DenisSergeevitch/whales2human/tree/27e7da480e8908306dbfd04e87af08a85d64b1b2/experiments/slow-listeners), the [window in T-1439](../male_slow_clicks_posthoc.py), the [T-3274 proposal](../../theories/current/slow-click-summary.md#what-a-next-test-would-need) and [#4305](https://github.com/DenisSergeevitch/whales2human/pull/4305) on planted peaks.
