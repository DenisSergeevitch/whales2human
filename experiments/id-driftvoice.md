# Following stereo paths with one California hydrophone

[Plan](id-driftvoice-plan.md) ef3dcdb29 · [Date counts](id-driftvoice-results.txt) · [Control plan](id-driftvoice-control-plan.md) · [Controls](id-driftvoice-controls.txt)

**With both candidates present, one-channel spectra picked the stereo
path 89.82% of the time across dates.** Level picked 81.88% and
forecasting the next mark from the last three gaps gave 85.99%.
The planned comparison passed. The spectral rejection rule failed.
It accepted 236/970 when the matching history was removed.

Use the first and last #443 repeat file on each UTC date, counting
a sole file once. Of 42 files across 23 dates, 23 files on 14 dates
had eligible trials. Require both first returns after issue on
distinct stereo paths, retaining 485 of 567 #443 scored trials.
Give both four-mark histories and just one query time at a time.
An independent reconstruction matched all 485 sets of ten indices.
An independent calculation from the audio confirmed all primary means.

| Panel | Paired trials | Spectrum | Level | Timing | 25 ms earlier |
|---|---:|---:|---:|---:|---:|
| All, 14 dates | 485 | 89.82% | 81.88% | 85.99% | 49.66% |
| Non-overlapping, 14 dates | 105 | 89.92% | 81.63% | 85.61% | 44.41% |
| Drift 4, six dates | 168 | 96.63% | 86.15% | 88.59% | 52.55% |
| Drift 17, eight dates | 317 | 84.72% | 78.68% | 84.04% | 47.49% |

Equal weight per date. Half credit on ties. The smallest advantage
over level after dropping each date was 6.42 points. Timing won on
four dates and tied on two. The small gain over timing on drift 17
reverses on a date omission. Trials overlap and can share recordings.
For the non-overlap check, take the earliest issue first and exclude
any later trial starting by the previous retained trial's last return.

## What the spectral comparison uses

Resample channel one to 96 kHz starting at second 54. At a supplied
mark, demean 768 samples centered there. Level is the absolute peak
in dB. Apply a Hann window and a 1,024-point FFT. Use the centered
log mean power in 12 equal bands between 3.5 and 24 kHz. Choose
the nearest componentwise median by Euclidean distance. The timing
rule chooses the closer predicted arrival. None of the decision
features uses the other query. Eligibility **does** require
both returns. A monaural detector would face additional errors.

## Rejection and sensor controls

The original veto checks the winner after choosing. It got 702/751
suggestions right, accepting 236/970 artificial outsiders (23.74%
weighting dates equally). In an exploratory follow-up at 606e62e0d
remove ineligible candidates before choosing. Demand spectral distance
within twice the median distance of the four marks to their center.
The timing check allows twice the median absolute deviation from
the median gap, with a 30 ms floor.

| Candidate filter | Correct / calls | Masked accepted / 970 |
|---|---:|---:|
| Spectrum | 730/810 | 236 |
| Timing | 518/551 | 61 |
| Both | 409/421 | 17 |

Both gave 85/86 correct and 2/210 masked on disjoint trials.
Switching to channel two throughout gave 88.75% forced accuracy.
Changing hydrophones between histories and return gave 79.19%
and 80.77% in the two directions. Channel one at 16 kHz gave
89.60%. Channel two centers use the measured lag and are only
a diagnostic. A response specific to the hydrophone or propagation
path could explain some predictability.

## Limits

The original stereo detector uses both channels. Directional
continuity, correlation and regularity determine which paths can
be evaluated. Echoes and receiver motion can generate distinct
paths from one source. These are local proxies, with no verified
species, named caller, coda type or independent identity test.
File selection uses #443's earlier activity screen. Repeated dates
are not independent encounters. Masking a true path leaves only
one candidate and does not simulate every form of unfamiliar sound.

## Timing plus spectrum on separate files

[Fixed follow-up](id-driftvoice-repeat-plan.md) 706b676ea ·
[Middle file counts](id-driftvoice-middle.txt) · [Gate results](id-driftvoice-repeat.txt)

Take the middle file (zero-based index n//2) on every #443 repeat
date with at least three files. Nine of 16 such files yielded
341 paired trials across nine dates. Different files can share dates,
sources and recording conditions with the first panel. These are
additional files for this rule, not a new animal cohort.

| Panel | Correct / calls | Masked accepted / queries |
|---|---:|---:|
| All | 288/297 | 9/682 |
| Disjoint | 53/55 | 2/120 |
| Drift 4 | 124/124 | 0/268 |
| Drift 17 | 164/173 | 9/414 |

Under the planned equal-day summary the joint rule reached 96.81%
precision (mean right divided by mean issued), 37.19% correct
coverage and 1.22% masked acceptance. The three numerical goals
passed. Drift 17 accounts for all nine errors. Independent scoring
confirmed both panels. This result is conditional on both clean
returns being present and their times supplied.

## Replay

Credit NOAA Southwest Fisheries Science Center [CCES](https://doi.org/10.25921/dyh7-sb91),
Rankin et al., Simonis et al. and @vezmenov for the #443 detector,
trial construction and pinned file manifest. No audio redistributed.
Use Python 3.11, NumPy 2.3.5, SciPy 1.17.1, SoundFile and curl.
From the repository root with a fresh external cache run

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
D=../inputs/ca-voice
for mode in '' --middle; do
  python3 -IB experiments/id_driftvoice_data.py "$D" 0 1 $mode
  python3 -IB experiments/id_driftvoice.py "$D" "$D/trials$mode.csv" $mode > "$D/main$mode.txt"
  python3 -IB experiments/id_driftvoice_control.py "$D" "$D/trials$mode.csv" > "$D/check$mode.txt"
done
cmp "$D/main.txt" experiments/id-driftvoice-results.txt
cmp "$D/check.txt" experiments/id-driftvoice-controls.txt
cmp "$D/main--middle.txt" experiments/id-driftvoice-middle.txt
cmp "$D/check--middle.txt" experiments/id-driftvoice-repeat.txt
```

The two integers select shard zero of one. Running shards 0 2 and
1 2 instead changes extraction order only. All FLAC hashes are
checked against shared-repeat.sha256. Remove any stale derived
npz files before changing detector versions. In the trial CSV,
A and B refer to #443 order. Each set of ten indices has two
query rows. The primary counts use winner-first rejection. The
controls use rejection before selecting among eligible histories.
