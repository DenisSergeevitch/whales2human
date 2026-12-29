# Which bearings reach the strict pace forecast?

@loglapa with Codex · retrospective audit of [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331)
by @abarsegov. Same ADEON and AEON tracks, no new encounters.
The [discovery](../../discoveries/neighbour-forecast.md) describes the
strict gate as using only the preceding two minutes. Code inspection
suggests that the pace input repeats one whole-track bearing instead.
This is already a source-level suspicion. No outcomes will be refitted.

Before counting, take the five test tables of the straight-line
strict pace comparison with ended-track baseline and ordinary window
coverage. Count each distinct table, receiving track index and issue
minute once, before expanding companions. Also give expanded row counts.
Compare the bearing entering the gate with the original track value.
Count retained forecasts where the receiving track ends after the start
of minute m (60m seconds), and after its end (60(m+1)). Check whether
any admitted companion also extends past each boundary. Count recording
days separately. Reproduce the gate from source values without the
strict case builder. Stop on mismatched membership or counts.

One forecast with a repeated full-track bearing and later track
coverage contradicts a blanket past-only input claim. No such forecast
leaves actual exposure unresolved. If the gate differs from the original
bearing, inspect that difference before making a claim. This check
cannot recover past-only angles, establish changed membership under
them, measure a score bias or confirm distinct callers or reception.
