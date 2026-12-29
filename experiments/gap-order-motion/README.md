# T-4091 · Replay the gap-order forecast

[Result](../../theories/failed/gap-order-motion.md) · [Plan](plan.md)
· [Decisions and fixes](implementation.md) · [PR #4091](https://github.com/DenisSergeevitch/whales2human/pull/4091)

## Run

From the repository root, use a data directory outside the checkout.
The example uses a POSIX shell and a Python environment with NumPy and
SciPy. The first run used Python 3.13.7, NumPy 2.4.1 and SciPy
1.17.0. Replaying on Python 3.12.11, NumPy 2.2.6 and SciPy 1.15.3
on the same machine reproduced the event table and all three output
files line for line.

```sh
D=../whale-data
E=experiments/gap-order-motion
python -I "$E/checks.py"
python -I "$E/fetch.py" "$D"
python -I "$E/cohort.py" "$D"
python -I "$E/score.py" "$D" --events "$D/gap-order-events.csv"
python -I "$E/recount.py" "$D" "$D/gap-order-events.csv"
python -I "$E/redundancy.py" "$D"
```

[fetch.py](fetch.py) gets about 414 MB, checks all nine hashes in
[inputs.sha256](../inputs.sha256) and refuses to replace a different
file. Only this step needs the network. Skip it if the pinned files
are present. They can also be downloaded from the original sources.

| Paths under D | Origin and use |
| --- | --- |
| `S19A/dswp-2014-2016-retagged-maor-2025.csv` | [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant (2026), DSWP recordings, [retagged CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) at `aab40e2`. Times, roles, pulses and bout labels. Separate data terms unclear. Link only. |
| `S06/sw14_119{a,b}prh10.mat`, `S06/sw15_078{a,c}prh10.mat`, `S06/sw15_090{a,b}prh10.mat` and `S06/sw15_091{a,b}prh10.mat` | [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024), [v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Two files per brace pair. Tag acceleration `A`, pressure `p` and sampling rate `fs`. |

The included [T-3074 list](../../tools/coda-pairs.md) fixes the
same-coda links. Both programs check its LF-normalized digest. No
hand assignments or downloaded notebooks. [S293P](../../SOURCES.md#s293p-paired-click-spectra)
was consulted only for feasibility and is unnecessary for the replay.

## Expected results

* [checks.py](checks.py) runs four synthetic tests. [cohort.py](cohort.py)
  reproduces 70 opportunities without loading any S06 values.
* [score.py](score.py) uses [motion.py](motion.py) and [model.py](model.py).
  Expect **RETIRE** and **−0.391%** on 69 main rows. Compare
  [score.txt](score.txt) and [events.csv](events.csv). `--events`
  is optional. Give it a new path for the table.
* [recount.py](recount.py) starts from the same raw files and archived
  link list. It imports none of the first program. It rebuilds the
  cohort and features, uses direct sine and cosine sums and solves an
  augmented least squares problem. It opens the saved forecasts only
  after refitting. Expect [70 matches](recount.txt) within 1e−9. This
  checks the primary and sparse scores, flags and membership. It does
  not re-establish links, rerun the 999 shuffles or add new dates.
* [redundancy.py](redundancy.py) is the post hoc challenge
  [recorded separately](https://github.com/thread-of-ariadne/whales2human/blob/d404c9840cd7eb655b57c350241e6164c95929ad/experiments/gap-order-motion/implementation.md).
  Expect 63 of 63 distinguishable swaps and [−0.963%](redundancy.txt).

## Reading the files

`day` is the three-digit tag code in the [date table](plan.md#what-was-seen).
`078` is the one sparse check, excluded from fitting and all main
scores. Line numbers point into S19A with header line 1. Each row
represents one paired coda. `stricter` and `isolated` are **flags**.
`cue_A` and `cue_B` give the two readings of the same order statistic.
`H` is observed entropy. `persist` carries the last H forward.
`B_only`, `joint`, `order` and `unrestricted` are predictions.
`joint_sqerr` and `order_sqerr` give each squared error. `outcome` and
the `_result` columns compare each directional forecast with its own
baseline. Blank means outside that control. A tie includes falling back
to the joint fit. Average within dates first. Averaging all the rows in
one go gives the most numerous date greater weight.
