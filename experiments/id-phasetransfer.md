# T-2160. The waveform gate fails on a synchronous stereo tag

[Plan a36ea4012 and 7dffada11](id-phasetransfer-plan.md) · [Support](id-phasetransfer-support.csv) · [Decisions](id-phasetransfer-decisions.csv) · [All clusters](id-phasetransfer-results.txt)

**Reject transfer.** The frozen [#2155](https://github.com/DenisSergeevitch/whales2human/pull/2155)
waveform rule agreed with a table mark on 364 of 459 issues. Spectrum
agreed on 431 at the same issue count per crop. After target removal,
waveform matching still issued 324/678 answers and spectrum matching
362/678. Both exceeded the 10% limit. This checks
alignment to the same annotated event across synchronous channels.
It supplies no independent emitter identity or hearing evidence.

## What was available

The 2007 [#1535](id-outsiders.md) stereo clips have nearly identical
channels. Of 33 Remote recordings checked, only CETI22-027 is stereo,
with channel r=.992 over its first ten seconds. Here use the 120 kHz
sw061b tag on March 2, 2015. The [#914 study](../theories/current/stereo-caller-label.md)
describes two tag hydrophones with varying relative arrival times.
Their precise spacing was unavailable. Both channels varied in each
retained file. No channel pair was identical. Whole-crop absolute
zero-lag Pearson r ranged from .134 to .996, median .935. Best absolute
cross-correlation lags within ±5 native samples ranged from −2 to +2,
nonzero for 82/146. This supports distinct signals on a common clock.
A digital check alone cannot certify physical sensor provenance.

Join 218 crops by the existing #914 sequence map. Connect overlapping
padded intervals transitively, keep the earliest crop per component
before audio screening and require a complete row. This leaves 146
of 148 components. The 146 crops contain 898 supplied marks, 852
isolated by more than 16 ms from all other sw061b marks. Of these
708 had a channel A detection within 2 ms and 678 also had a B
detection within 2 ms of the same table mark. The 144 isolated marks
without A detection never enter retrieval. All 146 crops had 10–22
B candidates, so all 708 queries in 143 crops and five 30 s activity
clusters permit the original three-candidate minimum, even after
removing a target. No extra context was appended.

The [activity clusters](stereo_caller_label.py#L82-L95) use all sw061b
rows before crop selection. Sort by start time, breaking ties by table
line. Start a new cluster when the next start is more than 30 s after
the latest reconstructed click reached so far in the cluster.

## Results

| Method | Linked first | Agree / issued | Recovery | Unlinked issued | Masked issued |
|---|---:|---:|---:|---:|---:|
| Waveform |470/678|364/459|53.69%|12/30|324/678|
| Spectrum |621/678|546/569|80.53%|13/30|362/678|
| Nearest time |678/678|678/680|100%|2/30|0/678|

The time comparator chooses the nearest B detection within 3 ms of
the A peak. Both methods defining the reference and the time baseline
use this shared clock. Its advantage is expected. The reference uses
neither waveform correlation nor score ranking. The table marks
can still depend on the audio and the crop boundaries. A missing B
mark can reflect an imprecise annotation or missed detection.
Artificial masking instead removes a known time candidate.

Weighting crops equally where each denominator is defined gave
76.78% agreement, 59.69% recovery and 47.98% masked issues for
waveform versus 96.26%, 82.40% and 54.35% for spectrum. At waveform
volume the spectrum lead survived omitting each cluster, ranging
from 33 to 68 extra agreements. Cluster 0 contained 24 of 30
unlinked queries. All clusters share a tag and day.

## Attempts to explain the loss

[Control plan 137880143](id-phasetransfer-control-plan.md) · [Output](id-phasetransfer-control.txt).
No filtered candidate windows repeated exactly across retained crops.
A native search comparing all positions against nonconstant
1200-sample aligned blocks on either channel also found no inter-file
match. Shorter or transformed excerpts could escape both checks.
Dropping six crops reaching .999 absolute amplitude and thirteen
different crops with absolute r at least .99 left 127. Reversing
the channels rebuilds each query and reference independently.

| Panel | Waveform agreements | Spectrum agreements at same count | Waveform masked issues |
|---|---:|---:|---:|
| Exclusions |310/399|371/399|288/601|
| Reversed |369/472|448/472|310/678|
| Both |313/411|388/411|270/601|

These changes do not rescue the method. A calibration learned on
distant devices can behave differently with synchronous stereo,
shorter candidate lists and multiple pulses per crop. These factors
cannot be separated on this tag. A further transfer test would need
a different independently timed receiver pair with marked events.

## Replay

Credit Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips),
Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant
[S19A](../SOURCES.md#s19a-retagged-deployment), and Jankauskaite
et al. [S2149H](../SOURCES.md#s2149h-hydromoth-paired-deployments)
([HydroMoth](https://doi.org/10.5281/zenodo.17282717)). T-2160 used
only the [two frozen cutoffs from #2155 at 517a2771](https://github.com/alitsvin/whales2human/blob/517a2771a29c8007fb07edadfb23737456080d70/experiments/id_phasebank.py#L181-L188),
0.2769037594651947 for waveform and 0.20457400070136805 for spectrum.
No HydroMoth audio entered this transfer test.
No raw timing table is redistributed. Follow the [#914 input manifest](stereo-caller-label.sha256).
The scorer uses Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile
0.13.1. Detection, scoring and all cutoffs appear in the plan.
The decisions CSV uses one-based query and candidate ordinals within
crop. Empty target and masked fields indicate no time target.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_phasetransfer.py ../inputs > ../transfer.txt
cmp ../transfer.txt experiments/id-phasetransfer-results.txt
python3 -IB experiments/id_phasetransfer_control.py ../inputs > ../transfer-check.txt
cmp ../transfer-check.txt experiments/id-phasetransfer-control.txt
git diff --exit-code -- 'experiments/id-phasetransfer*.csv'
```
