# T02 · Replaying the May audio test

[Finding and limitations](../../theories/failed/audible-start.md) · [Plan](plan.md) · [Checks after scoring](challenges.md) · [#864](https://github.com/DenisSergeevitch/whales2human/pull/864)

## Inputs

Use the [S04 archive](../../SOURCES.md#s04-may-recordings) from Guy Gubnitsky,
Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant. The Dominica
Sperm Whale Project recorded these tags. Follow the original folder terms.
Manually obtain the [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K)
and [audio](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE).
Keep both in a private directory outside the clone, under `$D/S04`.
Use the original filenames, e.g. `sw140a_Coda_2.xls` and `sw140a_Coda_2.flac`.

| Tag | Clip numbers |
| --- | --- |
| sw140a | 2, 3, 15, 16 |
| sw140b | 7, 8, 11, 12, 13, 14, 19, 21, 25, 26, 27, 28, 30, 31, 33, 36, 38 |
| sw143a | 1 through 9 |

The union of [launch worksheets](../inputs.sha256), [May audio](../may-audio.sha256)
and [paired views](../sensor-shape.sha256) pins all 60 files by SHA-256.
Only the first worksheet is used. No manual matching or listening.
Do not use Python optimization flags that disable assertions.

## Commands

From the repository root with Python 3.12.14 and FFmpeg 7.1.5
(including ffprobe) on PATH. Set `D` to the input directory above.
Use a fresh output name each time. The CSV contains local case locators
and predictions and should remain outside Git.

```sh
python3 -m venv "$D/audit-env"
PY="$D/audit-env/bin/python"
"$PY" -m pip install numpy==2.3.5 scipy==1.17.0 xlrd==2.0.1
export OPENBLAS_NUM_THREADS=1
P=experiments/audible-start
"$PY" -I "$P/run.py" "$D" "$D/clocks.csv"
"$PY" -I "$P/check.py" "$D" "$D/clocks.csv"
"$PY" -I "$P/challenge.py" "$D"
"$PY" -I "$P/stability.py" "$D"
```

* [run.py](run.py) prints the annotated comparisons, waveform controls,
  then the two-date forecasts for all 17 clips, without the two flagged
  paired clips, and without sw140b. Expect launch O 53, E 28.14111,
  HR 2.102036. Equal-date audio gains should round to −0.15927, −0.17059,
  +0.08409. The CSV contains the primary run only. Tick is file time in
  centiseconds. Start is the binary outcome. Cue is the maximum frame
  score. Remaining columns are probabilities. Filter start=1 and audio
  below 0.1 to see every miss at the descriptive alarm threshold.
* [check.py](check.py) imports no study code. It builds clocks forward
  from each prior start using Decimal, worksheet column five and ffprobe,
  checks every target and recomputes gains from probabilities. Expect
  2,648 clocks / 107 starts / −0.44133 and 2,108 / 69 / +0.12279.
  Allow an absolute difference of 0.00005 nats per 1,000 forecasts
  in each audio gain for optimizer stopping differences across systems.
  The clock and outcome checks remain exact.
* [stability.py](stability.py) repeats the post-review single-sheet
  deletions. For each of 19 role-labelled launch sheets in turn,
  recompute flags, risk sets, the pooled HR and both cross-date fits.
  Keep alternate views for flags only in the second screen. Expect
  0 and 5 nonpositive gains on May 20 and 23 for launch, then 0 and 3
  for the full screen. The bootstrap interval in the report is from
  [the independent review](https://github.com/DenisSergeevitch/whales2human/pull/864#pullrequestreview-6443840807).
* [challenge.py](challenge.py) checks prefix invariance at one cutoff per
  file, first vs second frames (95 and 40 first wins), and what survives
  knowing any other click occurred (marked gains +0.797 and −0.967).
  These are follow-ups. Last decimals can vary by numerical library.

## What the scripts implement

[replay.py](replay.py) independently implements the May portion of
[@Takexito's #737](https://github.com/Takexito/whales2human/blob/705154db9ab70bcccf4651ff1d4fbe2554b2c78f/experiments/may_wearer_join.py).
Use exact fractions of the stored worksheet times. Start at the wearer's
last click. Follow to the next start, 60 s or cluster end, whichever
comes first. A gap over 30 s starts a new cluster. A flagged row blocks
an origin if it intersects the previous 60 s, and censors at its start
if later. At each event compare intervals on the same tag still observed
at that elapsed time. Expected count sums the fraction with an opening
in the preceding second. The Cox fit uses a unit ridge penalty and
controls for another end within 2 s and log(1+count) of earlier other
ends (2–60 s), other starts (1–60 s) and own ends (0–60 s). The gain
compares partial log likelihood per event with and without the cue on
the other date. No rotations or power estimate repeated here.

[audio.py](audio.py) learns to rank 10 ms frames containing a marked
nonwearer start using only the frame and prior second. No next frame
or full-file normalization. The input is mono 60 kHz PCM. We use five
spectral bands and first-difference peak, crest, and recent level and
activity contrasts. Skip the first second for detector training and
evaluation. Both logistic stages standardize on their own training rows,
clip standardized inputs to ±10, and minimize summed binary log loss
plus half the penalty times squared slopes (5 detector, 10 forecast).
The intercept is free. To generate training predictors, exclude the
file being predicted from detector fitting. All test files use a
detector fitted on the other day alone. Overlapping views never enter
either fit. A detector can learn annotation practice and tag geometry.

At time t the baseline uses prior wearer onset age and log age, previous
period and availability, distance to that period, recent start and click
counts, plus peak, median background, low-band level and transient count
in [t−0.8,t−0.2) and [t−1,t). All models see the same supplied wearer
history. Add one predictor at a time and refit. The older audio band is
[t−1.8,t−1.2). The mirrored label band is [t+0.4,t+1), an offline check.
The full-coverage line excludes clipped mirror windows at evaluation.
Neither the mirrored labels nor the opening labels enter the audio model.
The target is a new annotated start in [t,t+0.2). A forecast can be wrong
even when the detector identified a real sound.
