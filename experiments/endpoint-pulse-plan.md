# Can two normalized pulses identify the start of a marked coda?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

[#607](https://github.com/DenisSergeevitch/whales2human/pull/607)
and [#635](https://github.com/DenisSergeevitch/whales2human/pull/635)
used gaps to recover order. [#589](https://github.com/DenisSergeevitch/whales2human/pull/589)
compared onset roles and [#603](https://github.com/DenisSergeevitch/whales2human/pull/603)
matched clicks between tags. We know those results and have used the
May recordings, but have not scored the two endpoints. Here the
choice is which pulse came first, **within one completed row**.
Pulse shape may change towards the end. Simple level, gradual drift,
clipping and transmission are rivals. No future behavior, hearing,
individual or independent caller claim.

Use the 27 launch [S04](../SOURCES.md#s04-may-recordings) sheets and
FLACs. Take rows with ≥5 marks. Remove both copies of cross-file
same-day matches of equal length with every gap within 2 ms. For
first, second, penultimate and last require every other mark in the
file >6 ms away, complete windows from −20 to +3 ms and nonzero
pulses. Same selection for all methods. Score one row at a time,
when the supplied final mark plus 3 ms is available. Neither the
boundary nor the timestamp is inferred.

At 60 kHz, center at maximum absolute deviation from the local
mean within ±2 ms, earliest on ties. Demean the ±1 ms waveform.
Compare sum of squared first differences divided by sum of squared
samples, a scale-free measure of rapid variation. The direction
(more or less variation at the start) is the majority sign among
eligible 20 May endpoint pairs. Freeze that sign before evaluating
23 May once. Compare peak level by the same protocol. Tied training
votes favor larger first, tied pulses within 1e−9 score half. Apply
the shape sign unchanged to second vs penultimate as a local check
for gradual drift. The choice sees no gaps, absolute time or role.

Require ≥50 test rows across ≥3 files, else inconclusive. Seek ≥60%
on 23 May, strictly above level and the interior check on that day
and upon each single test-file omission. Retire this preference if
any score gate fails. Show file and recorder breakdown, errors, five
clicks only, nonoverlapping rows, endpoints within 3 dB, and quality
screen (all four raw ±3 ms peaks below .999 full scale, deviations
≥5 times the −20 to −5 ms SD).

Separately, on the seven S04 files in the T-202 manifest, match
across tags by the same full-gap rule, mutually unique among rows
with ≥5 clicks before signal screening. Count endpoint choices that
flip across recorders when both pass, reporting each pair only once.
This is a reused 20 May sensitivity check, excluded from the test.
Recompute key scores independently. Recording paths or annotations
can reproduce a direction without establishing a physical boundary.
