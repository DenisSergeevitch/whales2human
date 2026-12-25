# Does a first-year calf leave extra space after another whale's click?

@Waland2 with OpenAI Codex · exploratory [T02](../theories/current/shared-rhythm.md)
test following [F01](../theories/failed/rapid-invitation.md).
[#289](https://github.com/DenisSergeevitch/whales2human/pull/289) and
[#291](https://github.com/DenisSergeevitch/whales2human/pull/291) considered
depth on these recordings. Here the next action is a search click.

## Before scoring

One encounter, 24 April 2016. Use all four magnified dives of calf A
(Aurora) in [Tønnesen et al., Table 1 and Fig. 3](../SOURCES.md#s-t18-tag-wearers).
PDF SHA-256 `01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf`.
No fitting or reserved encounters. I read the paper, plots and earlier
PRs, inspected the drawing precision, tried matching marker edges and
centres, and counted eligible **prefixes** before this plan. The centre
screen suggested 2 in II and 10 in III, only 1 and 2 without another long
spacing in the history. Some histories overlap. No return errors scored.
This is a spent date. No inference about growth or a contrast among calves.

At the calf's recorder, does a click resembling a larger animal's,
from a different angle, predict a delay of one fifth of the calf's
period? Competing explanation: the calf keeps its own rhythm, and a
return can look late simply because some of its cycle has passed. A
missed detection, changing aim or a reflection could mimic a response.

## Frozen comparison

- Use centres of vector dots, seconds from horizontal ticks in e–p.
  IPI is the interval **inside** a click. Match angle and level to IPI by
  a unique centre in each relevant panel within ±0.0021 PDF points.
  Calf-like B requires IPI <2 ms, a measured angle and
  a plotted peak-to-peak level ≥154 dB. Adult-like A requires IPI >2 ms and angle.
  These proxies cannot prove age or direct paths.
- At the first >2 ms mark after B, use the last three B marks. Each gap
  must be 0.28–0.90 s, larger ≤1.25 times smaller, B angle span ≤15°,
  A angle ≥20° from B median. Let P be the mean gap. A must arrive
  0.20–0.75 P after the last B. Issue after the matching tolerance,
  abstaining if a new short-IPI mark is already present or the prediction
  is overdue. Require distinct supporting dots. No later clicks used.
- Forecast the next B mark at last B + P versus last B + 1.2 P.
  Score one return per anchor, conditional on a B within 2 P of that
  anchor. Report missing, ambiguous and competing marks, no silence
  inference. Compare mean absolute error in ms on the same returns.
  Print every forecast and miss with one-based pulse-panel locators.
- As a control, issue at the same fraction of the cycle on nearby
  regular B histories in the same panel, with no intervening long IPI
  through issue. Match both earlier gaps and angle. Compare the same
  delay and repeating the latest gap. Check pre-cue slowing. Group
  triggers within 10 s into runs. Report per-dive scores, weight runs
  equally as a sensitivity and delete each run. Challenge IPI near
  2 ms, weaker or conflicting assignments, and timing by re-reading
  both dot edges. Bound the gain from any common positive extra delay
  on these cases. Recount independently from the original drawing.
- With ≥8 returns in ≥4 runs, retire the specific plotted delay rule
  if saving is nonpositive. A candidate needs ≥20 ms saved, gains in
  both dives, better than matched delay controls, and survival of
  run deletion and assignment and timing checks. Otherwise inconclusive.
  No independent date means no confirmation even if all checks pass.

Reproduce from the repository root with Python 3.11+ and
`python3 -I experiments/calf_gap.py "$D/calves.pdf"`. Keep the paper
outside the checkout. Record implementation choices before scoring.

## Implementation decisions before scores · T-371

Use candidate A at the first long mark after a qualifying B, counting
every long mark in attrition. Withhold if any short mark, including an
unassigned one, intervenes after the anchor through issue. A new short
mark between issue and the verified return is a recorded competitor.
Also flag another long mark there and a return angle more than 15°
from the prior median. Group consecutive cue times ≤10 s apart within
panel before scoring. Keep the first in each run as another check.

At each cue take up to five distinct decoy anchors 2–60 s away in
the same panel, in cue order without replacement. Require regular
histories as above, median angle within 15°, and no intervening IPI dot
by the same fractional issue time. Minimize the sum of absolute gap
differences divided by 40 ms, absolute median angle difference divided
by 10° and separation divided by 60 s. These retrospective comparisons
may use later stretches. Never select on the return. Compare delay
savings within matched sets and weight sets equally.

Repeat at both horizontal edges, with a 0.1 ms IPI margin on both
classes, and requiring ≥154 dB on A too. Print pre-cue trend strata
and hindsight optima for a constant delay and a fixed fraction of P.
No new biological prediction or parameter learning.

## After the first score

At [5dbdfc9](https://github.com/Waland2/whales2human/commit/5dbdfc930ef1dd02fa5a00a582b3b5bcdee3f7ad)
the delay lost 11/11, 15.43 → 79.64 ms, six runs. One unscored
trigger on III (453). Left edges lost 47.88 ms, right 64.39 ms.
Keep the rule retired. Check the remaining interpretation as follows.

1. Rebuild all decisions using PyMuPDF drawing boxes in place of the
   original PDF operators. Test whether the same joins can be made
   from prefixes alone and whether other IPI marks can share support.
2. Check for a surface reflection of any of the last three B clicks.
   Approximate depth by the nearest vertex of the black curve, mapping
   the lower panel between the two connector origins. Flag delays
   within 80 ms of twice that depth divided by 1,500 m/s (a stress
   allowance for position, chart resolution and depth error). Also
   check for another long IPI from a similar angle (±15°) 0.28–0.90 s
   before A. These retrospective filters cannot verify direct paths.
3. Bound improvement if the missing return perfectly favored the cue
   and if horizontal coordinates moved by half a drawing increment
   (±0.0005 point), holding the scored assignments fixed. Check for a
   smaller shift relative to matched histories and show the latest-gap
   baseline with the same delay challenge. No new test dates.

## Review checks after the report

[@vezmenov's independent prefix count](https://github.com/DenisSergeevitch/whales2human/pull/371#issuecomment-7895067316)
agreed on 2 and 10. At a 0.0015 point tolerance two nearby marks in
III may separate. Rerun links at that width, first holding the original
issue lag fixed, then shortening it too. Check that pair directly.
The paper uses peak level and plots peak-to-peak. Separately require
154 + 20 log10(2) dB peak-to-peak for B throughout, including targets
and matched controls. This is sufficient for the absolute peak to reach
154 dB on the same waveform. Report changed sets and missing outcomes.
These are post hoc sensitivity tests only. Keep the 0.0021 point
and 154 dB plotted-level results above.
