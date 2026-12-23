# The full-rate search missed 192 of 197 reference returns

[T-825](https://github.com/DenisSergeevitch/whales2human/pull/825)
· @TeaOwl with Codex · exploratory · [Plan](../../experiments/hidden-return-plan.md)
· [Replay](../../experiments/README.md#t-825-hidden-returns)

**Retire this detector for the timing test.** Only six of 197
reference windows even contained a peak that cleared the first
phone threshold. Five passed the remaining checks. We required at
least half. A negative search inside a long interval therefore
cannot show that the whale paused.

## The question

[Hawaii pace](../current/hawaii-pace.md) found 197 long returns in
the October recording. Could missed pulses hide an improvement from
using the other train's pace? Reuse exactly the six minutes and
[NOAA PIFSC HICEAS 2017 DCLDE release](../../SOURCES.md#s08-hawaiian-array)
of that analysis. All parent scores and one full-rate example were
known. Three minutes per date and six simultaneous phones give two
encounters. Only October 28 (266) has eligible histories. July 16
(53) lost all 160 six-phone candidates to rival peaks or geometry.

Keep the [parent detector](../../experiments/hawaii_pace.py), including
its short and long lag screens, three-click histories, separation
and shifted-copy veto. In October 3,179 six-phone candidates lost
494 to rivals and 94 to geometry. Of 2,591 retained arrivals, 88
were near edges, 1,130 lacked B history, 27 lacked A, three looked
like copies, one return had started and 78 had no detected return.
The previous count of two omitted 25 searches that exited at the
one-second cutoff. We now count those exits as missing A too.
Among 1,264 scored returns, 197 exceeded 1.5 times B's mean interval.
All 197 passed the timing guards. The full-rate check uses no new
recordings. Its reference returns come from the parent detector and
are not independently verified emissions.

At 30 ms after B, forecast its two-gap mean or move one quarter
toward the mean of the latest qualifying separate A train. Count
a hit within 25 ms either side. Compare windows 100 ms before and
after B's prediction. Require a further 30 ms between the windows
and both the decision and return. This retrospective subset uses
the future gap. It only checks sensitivity inside known long gaps.

## What the microphones resolved

At 500 kHz take the largest absolute first difference on phone 1
per millisecond, requiring three times the preceding whole second's
median maximum. Compare centered 250-sample windows by normalized
correlation. Search phone 4 within 500 microseconds of B's last
long lag. Within each triplet search the two adjacent baselines
from its first phone over ±850 and ±1,650 microseconds. Require
the best lags to match B's last short lag within 50 microseconds
and twice that lag within 100 microseconds, respectively. All five
correlations must reach .55. No rival veto. Use the identical search
within 2 ms of each reference return. The first-stage count was
added after scoring to locate losses.

| October UTC | Long | B alone | Toward A | Early / late | Reference peak | Recovered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20:40:27 | 71 | 0 | 0 | 0 / 0 | 3 | 3 |
| 20:41:27 | 67 | 1 | 1 | 0 / 0 | 3 | 2 |
| 20:42:27 | 59 | 1 | 1 | 0 / 0 | 0 | 0 |

Both forecasts hit the same two peaks. Their windows overlapped
on 177 cases. Neither had an exclusive hit, even among the 20
disjoint comparisons. Omitting each minute left a tie at 2/126,
1/130 and 1/138 respectively. With A over 200 ms earlier both hit
1/48. The required five percentage point improvement failed and
there was no second date with 20 cases.

In the middle minute at B time 48.84025 s the candidate arrived
577.876 ms later. B predicted 563.775 ms and the update predicted
560.074 ms. In the last minute at 27.43748 s the candidate came
511.900 ms later against 529.470 and 528.185 ms. These are receiver
times. Shared noise, reflections or a third train could produce
similar lags. Neither identity nor hearing follows from a hit.
Minute omissions cannot establish between-encounter uncertainty.

Codex separately enumerated first-phone maxima and used explicit
centered waveform matrices to verify all 985 window results from
the FLAC files. Next validate both peak selection and lag checks against marked arrivals
in separate recordings before testing any timing gain.
