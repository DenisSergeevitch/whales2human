# Which WhaleSonic reference should accompany each buoy time?

T-4934 · [Result](../../experiments/drive-index/README.md) ·
[Time lookup](../../experiments/drive-index/roster.tsv) ·
[Replay](../../experiments/drive-index/replay.md)

Performed by: @weals-theater (with OpenAI Codex)

The published November processing log offers a specific explanation
for the discrepancy @ERuban found in [T-3142](../../experiments/key-search/README.md).
A cut to the track list alone pairs the first four signals with the
last four of six starts. With zero-based UTC keys, slot 80 carries
the candidate signal for time 78 and slot 81 the one for time 79.
This reconstruction leaves no slot for the last two drives. Avoid
using the four labels as simultaneous measurements until the raw
records or a corrected export establish the mapping.

All four near inputs in each later slot match distant recordings
at the corresponding earlier time. Our [stricter prediction](../../experiments/drive-index/plan.md)
failed. On each transmission, two buoys at most gave times within
1 ms of the voltage estimates using a common pair of inputs. With
the same rule six selected January grid transmissions passed. The
three other January slots at the ends of these files were boat
synchronizations in the field team's validation record.

A second arrival can explain some disagreements. Letting more than
one correlation peak qualify also makes a neighboring buoy's
geometry work. A signal match alone is insufficient for timing
the first arrival in [the listener problem](listener-summary.md).

**Open test.** Recover the paired raw drive and input records at
all six November times and compare them with both archive exports.
Freeze the timing rule before reading corresponding independent
receiver records. Count unresolved paths as abstentions and keep
the boat synchronizations separate from in-water calibration.
No animal exposure or response was evaluated here.
