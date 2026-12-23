# Finding a return in raw California audio

[Plan](id-driftsearch-plan.md) · [Counts by date](id-driftsearch-results.txt) · [Waveform extension](id-driftsearch-wave-plan.md) · [Waveform counts](id-driftsearch-wave.txt)

The precision from #1668 depended on knowing when to listen. When the
same channel had to find the return too, most choices fell outside the
two reference marks. Spectral screening still helped at equal workload.

| Files | Targets | Rule | Suggested | Within 1 ms | Other path | Replacement |
|---|---:|---|---:|---:|---:|---:|
| Edge | 970 | Timing | 861 | 142 | 3 | 839 |
| Edge | 970 | Timing capped | 673 | 111 | 1 | — |
| Edge | 970 | Timing and spectrum | 673 | 207 | 2 | 560 |
| Middle | 682 | Timing | 612 | 98 | 5 | 602 |
| Middle | 682 | Timing capped | 427 | 76 | 2 | — |
| Middle | 682 | Timing and spectrum | 427 | 177 | 3 | 321 |

Within each file cap both methods at the lower count by smallest
absolute deviation from the forecast, with ties in trial order.
Spectrum improves the matched count on 14/14 and 7/9 dates, tying twice.
Disjoint trials gave 53/136 and 37/77 correct suggestions with spectrum.
A separate implementation reproduced the middle totals. The main rule
missed all three targets on both panels. Outside the paired sample,
it still suggested 215/360 and 127/194 times. Those lack paired verification.

## Interpretation

The #443 mono power trigger uses channel one before checking the
second channel. Filter from second 54. Retain the timing and spectral
gates of #1668. Wait until each search window closes to choose. No later
stereo measurement enters that choice. Full-file matching is retrospective.
Remove the true peak neighborhood for one target at a time, leaving audio
and histories intact, and recompute both choices. A substitute could
be another pulse from the same source. Matched columns in the raw tables
show replacements on the originally selected subset only. Use uncapped
columns for replacement rates. Reused dates, overlapping histories,
echoes, shared trigger and inferred stereo paths limit interpretation.
These scores measure agreement with a detector, not animal identity.

## Short impulse follow-up

After seeing the middle failure, freeze the waveform rule in aef3b7de4.
Use a signed, lag-tolerant normalized comparison at 3.5–24 kHz. The
four groups of counts in the waveform file are unrestricted, spectral
veto, correlation threshold alone and both. Each group reports calls,
correct, other path and replacement. Unrestricted ranking found 384/851
and 310/614. At .8 it found 210/264 and 184/221. With both gates it
found 157/197 and 143/164, with 53/970 and 36/682 replacements.
Even this missed the targets. Test whether a model trained on another
drift can recognize reliable peaks from their local prominence and
their agreement with early waveforms.

## Replay

Credit NOAA SWFSC [CCES](https://doi.org/10.25921/dyh7-sb91), Rankin et al.,
Simonis et al. and @vezmenov for #443. No audio redistribution. Use
Python 3.11 with NumPy 2.3.5, SciPy 1.17.1 and SoundFile. From repo root
use a fresh cache and a separate checkout of the #1668 dependencies.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
git clone --branch id-driftvoice https://github.com/alitsvin/whales2human.git ../voice
git -C ../voice checkout 6ea0e26724db8b44f53dc797b82a0876c8cc878b
D=../ca-voice
S=../voice/experiments
for mode in '' --middle; do
  python3 -IB "$S/id_driftvoice_data.py" "$D" 0 1 $mode
done
python3 -IB experiments/id_driftsearch.py "$D" "$S" > "$D/main.txt"
python3 -IB experiments/id_driftsearch.py "$D" "$S" --wave > "$D/wave.txt"
cmp "$D/main.txt" experiments/id-driftsearch-results.txt
cmp "$D/wave.txt" experiments/id-driftsearch-wave.txt
```
