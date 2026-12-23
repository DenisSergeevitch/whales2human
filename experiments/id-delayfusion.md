# Does an extra receiver help at equal workload?

[Plan](id-delayfusion-plan.md) · [Daily counts and omissions](id-delayfusion-counts.txt) · [Timing checks](id-delayfusion-rotate.txt)

On the 46 automatic-only BLE pairs, 16 files had competing seeds.
Adding receiver delay evidence yielded **375 versus 349 correct out
of 408 suggestions** (+6.37 percentage points). Gains stayed positive
after omitting each date (+8 to +26 hits). Both methods reviewed
the same number per file, potentially different marks. The full rule
failed its joint target. It recovered 375/1,267 represented marks
(29.6%), issued on 9/118 outsiders (7.6%) and issued on 138/1,267
masked trials (10.9%). No independent species confirmation.

| November 2019 | Calls | Full hits | Local hits | Shifted hits | Masked full / represented |
|---|---:|---:|---:|---:|---:|
| 1 | 257 | 229 | 211 | 214 | 51/787 |
| 4 | 7 | 7 | 7 | 7 | 0/27 |
| 6 | 122 | 117 | 111 | 115 | 85/385 |
| 11 | 22 | 22 | 20 | 20 | 2/68 |

## Method and controls

Reuse #1638 early groups at the first receiver only. Within each
20-second block require multiple tracks with five or more marks
at 2–7 s. Score each 12.02–16 s mark separately. The #1641 SAV
fit supplies one logit per seed relative to the outside choice.
Recalibrate on the original five BLE transfer dates with an
intercept and standardized slopes, adding a flag for whether a
sparse delay passed the earlier test and another for a peak within
10 ms of that prediction. The local model only recalibrates the
logit. The shifted control fits and scores with predictions moved
0.5 s later. All fits include an additional masked trial for each
represented mark. No training on the four extra dates.

Keep floor(30% of real marks) per file. Apply its last retained
score to masked trials, with no quota on those trials. The raw SAV
ranking got 350/408, the shifted fit 356/408. Local had 26/118
outside and 299/1,267 masked calls. A separate Newton solve
reproduced full, local and shifted counts from the feature cache.

In a post-score check (ac031f67d), early delay availability alone
added to the local logit gave 353/408. Rotating the joint hit
vector within blocks with the full fit fixed gave 261–307 hits
(median 285, 999 draws). Only 52/77 blocks, containing 950/1,385
marks, varied. The rotation disrupts temporal structure and can
create misleading evidence. It is not a significance test.

## Fixed training cutoff and original dates

With a 70th percentile cutoff from real training scores the full
model got 376/402, compared with local 276/304 and shifted 278/306.
Only 5/118 outsiders passed the full rule but 122/1,267 masked
marks still passed. On the original five dates with calibration
trained on the other four dates, full and local gave 384 and 380
hits at 409 slots. The smaller gain cautions against generalizing
the size of the improvement. The fixed rule there gave 401/420
with 2/146 outside and 56/1,236 masked calls. These dates and
the extra dates were studied previously. Offline tracking, clock
correction and whole-file ranking limit deployment. A local
directional track does not establish an individual identity.

## Replay

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
and #1060 and #1152. Follow [#1641](https://github.com/alitsvin/whales2human/blob/0e562d9e0497079472b800c2ab56566eb4ea5003/experiments/id-longgap.md#replay)
through generation of longgap.npz. Follow [#1638](https://github.com/alitsvin/whales2human/blob/ce8ef07353acfead3f0bf14973369c247ec79ba6/experiments/id-oneanchor.md#automatic-only-replication)
for both sets including its pinned #1631 extension. Keep #1600
and #1615 at the revisions specified by #1638. Run in the same
Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile environment

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
src=../research-id-longgap/experiments
data=../inputs/fusion.npz
python3 -IB experiments/id_delayfusion.py ../research-id-oneanchor/experiments "$src" ../research-id-twoarrays/experiments ../research-id-lagtag/experiments ../research-id-crossmono/experiments ../inputs "$data"
python3 -IB experiments/id_delayfusion_score.py "$src" "$data" > ../inputs/fusion.txt
python3 -IB experiments/id_delayfusion_rotate.py "$src" ../inputs "$data" > ../inputs/rotate.txt
cmp ../inputs/fusion.txt experiments/id-delayfusion-counts.txt
cmp ../inputs/rotate.txt experiments/id-delayfusion-rotate.txt
```

## Pulse shape after the timing test

[Plan](id-delayfusion-wave-plan.md) at 05a438d23 · [Daily counts](id-delayfusion-wave.txt)

On the first receiver use 128 demeaned, Hann-windowed samples on
channel 2, scaled to unit norm. Compute maximum signed correlation
over ±16 samples for each pair. Summarize the median, maximum and
last similarity to the seed, plus median and maximum within it.
Replace correlations with cosine of the magnitude spectra to
discard phase, or take waveforms 50 ms earlier as a control.
Add these five features to the second fit. Compare the same file
budgets with the same held dates as above.

| Additional dates | Correct / 408 | Outside / 118 | Masked / 1,267 |
|---|---:|---:|---:|
| Original delay model | 375 | 9 | 138 |
| With pulse correlation | 381 | 8 | 131 |
| With magnitude | 379 | 10 | 136 |
| With earlier background | 372 | 11 | 128 |
| Local with pulse correlation | 359 | 17 | 225 |

Removing November 1 leaves 144/151 for pulse correlation,
144 for magnitude and 146 for the original delay model. Both
false-call criteria failed overall. At the training cutoff, pulse
correlation gave 296/308 but only 296/1,267 represented marks.
On the original dates with whole dates held out, pulse correlation
gave 397/409, 4/146 outside and 44/1,236 masked. Of those 44
errors, 23 came from just 126 cases on October 28. This exploratory
gain did not transfer reliably. Reusing the replay variables run

```sh
python3 -IB experiments/id_delayfusion_wave.py "$src" ../research-id-twoarrays/experiments ../research-id-lagtag/experiments ../inputs "$data" ../inputs/wave1648.npy > ../inputs/wave1648.txt
cmp ../inputs/wave1648.txt experiments/id-delayfusion-wave.txt
```

## Second receiver waveform and timing residual

[Plan](id-delayfusion-receiver-plan.md) d355a0902 · [Results](id-delayfusion-receiver.txt) · [Masked audit](id-delayfusion-audit.txt)

At each predicted arrival take the nearest sparse peak on the second
receiver. The residual is the absolute offset from the median early
delay in milliseconds. Use a 2.5 ms early and 10 ms late search
around the frozen lag. Add features to the original delay model.
Cases without a hit use zeros and keep the original indicator.
An independent Newton fit confirmed these totals.

| Extra features | Correct / 408 | Outside / 118 | Masked / 1,267 |
|---|---:|---:|---:|
| Residual | 392 | 4 | 116 |
| Waveform similarities | 379 | 10 | 134 |
| Both | 391 | 5 | 119 |
| Residual and off-mark similarities | 393 | 5 | 114 |

Waveform comparisons did not improve on timing. With the fixed
training cutoff, residual alone gave 414/423 with 3/118 outside
and 93/1,267 masked calls. On original dates with calibration
held out, the same method gave 403/418 with 5/146 outside and
46/1,236 masked. In a subsequent audit of the 116 quota errors,
98 selected a track with no early delay. On November 6, all
82 came from two files with one remaining candidate. In one file
all 62 errors had no early delay. These are associations with
missing timing evidence, not independent source diagnoses.

```sh
python3 -IB experiments/id_delayfusion_receiver.py ../research-id-oneanchor/experiments "$src" ../research-id-twoarrays/experiments ../research-id-lagtag/experiments ../research-id-crossmono/experiments ../inputs "$data" ../inputs/receiver1648.npy > ../inputs/receiver1648.txt
python3 -IB experiments/id_delayfusion_audit.py "$src" "$data" ../inputs/receiver1648.npy > ../inputs/audit1648.txt
cmp ../inputs/receiver1648.txt experiments/id-delayfusion-receiver.txt
cmp ../inputs/audit1648.txt experiments/id-delayfusion-audit.txt
```

## Requiring timing evidence after the error audit

[Plan](id-delayfusion-confirm-plan.md) 6d1dda5f2 · [Daily counts](id-delayfusion-confirm.txt)

The residual model still permits a strong local match when no
delay was found. Keep the training cutoff and require both a
usable earlier delay and a later peak at that lag. Do not promote
a lower-ranked alternative. This is an exploratory response to
the error audit on these same files.

| Set | Rule | Correct / calls | Known | Outside accepted | Masked accepted |
|---|---|---:|---:|---:|---:|
| Original multi | Residual | 403/418 | 1236 | 5/146 | 46/1236 |
| Original multi | Require timing | 299/310 | 1236 | 4/146 | 24/1236 |
| Additional multi | Residual | 414/423 | 1267 | 3/118 | 93/1267 |
| Additional multi | Require timing | 333/338 | 1267 | 0/118 | 19/1267 |
| Original single | Residual | 201/203 | 446 | 2/51 | — |
| Original single | Require timing | 118/118 | 446 | 0/51 | — |
| Additional single | Residual | 463/488 | 815 | 25/213 | — |
| Additional single | Require timing | 306/309 | 815 | 3/213 | — |

The early veto alone produced the same counts as requiring both.
The two tests cannot be credited separately. Additional multi-seed
recall fell from 32.7% to 26.3%, below 30%. In exchange 74 masked
errors disappeared. The test on original dates held out each date
for calibration. Masking a singleton leaves no possible suggestion.
The selection of either operating point depends on the cost of a
miss versus a false suggestion. All outputs require human review.

```sh
python3 -IB experiments/id_delayfusion_confirm.py ../research-id-oneanchor/experiments "$src" ../research-id-twoarrays/experiments ../research-id-lagtag/experiments ../research-id-crossmono/experiments ../inputs "$data" ../inputs/receiver1648.npy > ../inputs/confirm1648.txt
cmp ../inputs/confirm1648.txt experiments/id-delayfusion-confirm.txt
```

## Review without audio

[Candidate table](id-delayfusion-slots.csv.gz) · [Newton scorer](id_delayfusion_check.py) · [Output](id-delayfusion-check.txt)

This table covers all multi-seed queries, including masked trials.
It contains model inputs derived from the NOAA ADEON files above.
Group by query in row order. Block numbers start at zero and seconds
are relative to the 20 s block. Track is the original local mark label.
Truth becomes outside when absent from the offered seeds. Each seed
has its original SAV logit, delay availability, aligned and shifted
hit flags, absolute residual in ms and the three waveform and three
background features from the receiver comparison. Masking removes
the true candidate before normalization. Track, truth, block and
seconds never enter the fit.

Only Python, NumPy and SciPy are needed for this check. It recomputes
the calibration, file quotas, masked thresholds and fixed-cutoff
confirmation. All 165 aggregate and daily rows match the corresponding
original outputs. This does not verify extraction from audio, the
SAV logit fit, the first-receiver waveform extension or singleton cases.

```sh
python3 -IB experiments/id_delayfusion_check.py
```

To rebuild the table after the recording-based replay above, run

```sh
python3 -IB experiments/id_delayfusion_export.py ../inputs ../research-id-twoarrays/experiments ../research-id-lagtag/experiments "$data" ../inputs/receiver1648.npy experiments/id-delayfusion-slots.csv.gz
```
