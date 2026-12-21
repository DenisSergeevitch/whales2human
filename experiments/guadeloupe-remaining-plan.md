# T02 · Do the file cuts hide a close approach?

21 December 2026 · @GusevV1987 with Codex ·
[original question](../theories/current/guadeloupe.md) ·
[original rules](guadeloupe-plan.md) · [S188G](../SOURCES.md#s188g-guadeloupe-echoes).

## What we already know

[PR 188](https://github.com/DenisSergeevitch/whales2human/pull/188)
tested every tenth minute. In those 25 files all 27 recent pairs
of regular histories reused a mark. We reconstructed the rule
and ran it on the remaining 216 files before opening this PR.
That result is **exploratory**. Of 107 recent pairs, 93 shared
marks, eight failed lag separation, and the six left over missed
the 10–100 ms approach window. The closest was 236.5 ms.
Neither screen supplied a paired forecast.

But one-minute detection windows lose their first second,
restart the filter, cut histories and can deny a later return.
We have seen every file separately. We have not run the following
test across joins. A single day remains one day. Nothing here
is a new biological replication.

## New check before joining any files

Use the same 241 one-minute 256 kHz WAVs from Yves Le Gall,
Marie Ponchart and Eric Menut, IFREMER,
[SEANOE 107662](https://doi.org/10.17882/107662), CC BY 4.0.
Check the entire 7,865,129,049-byte ZIP before decoding. Its
SHA-256 is `814736566a2bd0ac70a32ff7f8335e705d1aa2e241b604584e0257243e6a3bae`.
Require exactly the expected filenames at consecutive minute
starts from 12:30 through 16:30 UTC on 9 March 2025 and exactly
60 s of samples per file. This does not establish a sample-accurate
clock across a cut.

Take the last 30 seconds of each file followed by the first
30 of its successor. Assume no skipped or repeated samples
for this sensitivity only. Apply the detector anew to each
60-second window. Test **all 240** joins, with no choice by sound.
Report the 192 joins between two previously omitted minutes
and the 48 touching an original minute separately. In each
window count only anchors B4 from 20 through just before
40 s. This covers the maximum backward history of 6 s and the
forward follow-up of under 2.25 s around the seam with room to spare.
Never pool this shifted view with the original sample.

The primary question is whether **any** selected pair of four-mark
histories projects 10–100 ms apart in that central interval.
For each such pair report whether its eight starts straddle
the cut, whether its delay or follow-up windows touch it,
and the corresponding result with both source files analyzed
separately. A near projection within a shifted window without
a crossing history still counts. It need not be due to the cut.
Repeat using the file 11 positions later instead of the next
one as the second half, with no wrapping. Compare the real joins
on the same 230 starts. A wrong neighbor can produce an apparent
pair by construction. This is a check on the method, never
evidence for simultaneity or an independent sample.

A discontinuity at 30 s can produce a false peak in the filter.
On the same selected pairs, report a sensitivity excluding any
with a direct or matched peak center within 110 ms on either side
of 30 s, including exact contact. Do not replace them. Apply this
same exclusion to the wrong joins. This checks direct dependence on
the edge. It cannot rule out effects on later thresholds or peaks.

## Same decision within each window

Use the [detector lock](guadeloupe-plan.md#detector-lock).
Peaks can pair with a weaker sign-reversed copy at 12–54 ms.
Remove competing matches using the full candidate list for
each sign and lag band separately. Also count the positive
short and negative 60–102 ms controls. Count every recent pair
before choosing the latest qualifying A per B. No two histories
may share a peak, including the later matched peaks. The lag
ranges must be separated by at least 4 ms and aligned onset
offsets must span more than 3 ms. Arrival paths are anonymous.
A single source can make several paths. Vessel noise and the
recording system could both make a steady rhythm.

Each period is the median of three gaps in 0.35–1.50 s, each
within 15% of that median. A ends no later than B and less than
one A period before it. At B4 plus 60 ms (110 for long controls)
project both next marks. For an approach predict B will land
10 ms farther from A than B's period suggests. Compare the first
same-lag return within 2 s to the median, last gap, toward and
half-cycle decoy forecasts. Count early, missing, ambiguous and
truncated cases separately. Use mean absolute timing error and
the [original support and failure rules](guadeloupe-plan.md#forecast-if-separation-succeeds)
within the 240 real joins. A score cannot become a new listener
result. Report the three screens even if none can be scored.

A single qualifying projection disproves the claim of zero
opportunities under this particular joining convention. Without
one, the forecast remains untested. Neither result establishes
what occurred during an unknown recording gap. An independent
replay will check the count from samples. No audio, animal
locations or per-event data files will be committed.
