# Can earlier calls guide a blind search for the next first mark?

T02 · @weals-theater with OpenAI Codex · 21 December 2026.
Retrospective measurement test. [#81](https://github.com/DenisSergeevitch/whales2human/pull/81)
recovered 21/22 first marks within 1 ms using **later clicks of those
same calls**. [#917](https://github.com/DenisSergeevitch/whales2human/pull/917)
shows why later clicks can arrive too late. Now supply three earlier
call pairs and the current first mark on one recorder. Will the largest
local pulse on the other recording improve on that earlier clock alone?
The rivals are stable offsets, louder later pulses, clipping, a different
source and multipath. No behavioral forecast, assigned caller or recipient.

## Before scoring

Use Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings), 20 May 2018,
[14 pinned files](sensor-shape.sha256). Recordings a15/b19 and a16/b21.
The other worksheets check uniqueness. One date, two reused windows,
no independent validation. We know the published 9 and 13 links,
credit conflicts, #81's a15/b19 rows 18/14 and 14/12, the level and
clipping concerns of [#389](https://github.com/DenisSergeevitch/whales2human/pull/389)
and [#731](https://github.com/DenisSergeevitch/whales2human/pull/731)'s
hidden third. No scores yet for this extrapolation.

- Reproduce [#202](../theories/failed/sensor-shape.md) for retrospective
  reference only. Use binary roles, size and increasing marks, rounded
  to 60 kHz samples. Equal counts ≥4, each gap discrepancy ≤120 samples,
  unique each way across sheets. In each pair with ≥4 such links keep
  offsets within 900 samples of the other links' median. Stop if the
  two counts disagree.
- Give the finder the first three pairs in A onset order per window as
  calibration, including their final times. This grant uses hindsight.
  Freeze the median and the latest of the three first-mark B−A offsets.
  No updates, role information or other B annotations. Keep the window
  fixed. Query every A row with a numeric first mark strictly after the
  last A calibration click plus 100 ms, regardless of count, role,
  subsequent gaps or whether a B match exists.
- Center on A onset plus the frozen median. Require the full ±10 ms
  B interval inside audio and strictly later than the last B calibration
  click plus 100 ms. Abstain otherwise. At its right edge report the
  **earliest largest absolute raw sample** inside, endpoints inclusive.
  The finder may see only that interval of B. No filtering, use of A
  suffix or access to later B samples. This is localization with a
  bounded delay, not advance prediction of a sound.
- After issuing, score against the B first marks of all remaining #202
  links whose A starts qualify. Count abstentions as misses. Other
  queries have unknown accuracy. Tabulate all, including errors in ms.
  Compare paired hits within 60 samples inclusive with the frozen median
  alone and the most recent calibration offset alone on the same links.
  The clock rules can answer even at an audio edge.

## One decision

Require ≥10 linked queries with ≥4 in each window. Otherwise inconclusive.
Require ≥75% hits overall, a strict gain in each window over **both**
clocks and no loss in pooled median absolute error versus either
(count abstentions as infinite error). Failure retires this peak rule.
Report hit gains and losses, window deletion and the largest error.
Use calls as scoring units. No click-level inference.

Diagnostics only. Repeat with 5 and 15 ms half widths and the same
clock. Reverse direction with the same three calibration pairs and
negative offsets. Flag exact digital rails in the primary search and
repeat excluding these intervals. Report single wearer credit vs other
links, any B second marks in the search, repeated use of audio and a
greedy nonoverlap check in time order. For linked queries compare the
real maximum to the maxima in equally wide intervals centered 25,
50, 75 and 100 ms to each side. Require all eight in bounds past
calibration, count strict wins. These offline controls can contain
other clicks. They never enter the prediction.

Independent calculation from the sheets and original PCM required.
Worksheet timing and loudness may share the same detector. Agreement
cannot establish a direct path, acoustic exposure, identity or meaning.
The decisive next data would have independent arrival picks and external
synchronization on new encounters.
