# Can four raw clicks recover the worksheet pulse interval?

@weals-theater with OpenAI Codex. [T-71](../theories/current/voice-marker.md)
uses differences of 0.10 ms in apparent inter-pulse intervals (IPI).
Before using that scale on May data, can an estimator blind to the IPI
column recover the **row's own value**, beyond recording and role?
[#534](https://github.com/DenisSergeevitch/whales2human/pull/534)
used worksheet values. [#603](https://github.com/DenisSergeevitch/whales2human/pull/603)
asks about click order across recorders. Here the target is the single
worksheet summary, not identity or a response.

## Freeze before measuring

Exploratory reuse of [S04](../SOURCES.md#s04-may-recordings). I know
the headers, prior timing, pulse and clipping studies and their coverage.
No fitted values. Use both dates and the 27 launch XLS and mono FLAC
pairs, omitting the known extra views. No independent caller or listener.
Rows from one date share an encounter. Pool no dates for a decision.

- On the first sheet require finite positive IPI in ms, a Focal flag
  and four marked times in order. Round times to 60 kHz samples.
  Take [−2,+8) ms at each of the first four. Exclude a row if any
  window is incomplete, flat or intersects an equal window about any
  other marked click, including marks on other rows in the same file.
- At 8 ms past the fourth mark, subtract the mean of each window.
  For each lag 120 through 300 samples (2–5 ms), take the absolute
  lagged dot product divided by the full window's centered energy.
  Average these four curves. The earliest maximum is the estimate.
  Never consult worksheet IPI, intensity or role in this estimator.
- For each row require another eligible row of the same Focal value
  in that file. Compare its absolute error with **all** such wrong
  estimates averaged within target. Also compare a constant 3.2 ms,
  near the named examples in T-71. A recording or role center can
  mimic agreement. Score estimates within six samples (0.10 ms) and
  report mean absolute error, misses and exclusions by file and date.
- For a repeatability check estimate clicks 1+3 and 2+4 separately
  and compare their within-six-sample agreement with pairing 1+3
  to the other rows' 2+4 estimates in the same file and role.
  Repeat without any row containing an absolute raw sample ≥0.999
  of full scale in its windows. Rebuild comparisons after filtering.

Average rows within each date. Require at least 20 matched rows and
two files per date, else inconclusive. To use this estimator at the
T-71 scale require ≥90% agreement, lower mean absolute error than
both alternatives and higher split agreement than wrong pairings on
**each** date. Otherwise retire it. Report single-file omission ranges.
These are screening targets for a method, not a replication of #71's
different caller test. Check the lag calculation on synthetic pulses
and independently recalculate the observed decisions.

Replay with `python3 -I experiments/raw_ipi.py "$D" --rows` under the
[launch inventory](README.md#other-recordings). Record the exact
commands and next decisive test. No external data in the contribution.
