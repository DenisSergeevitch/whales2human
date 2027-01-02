# Was the second whale still near the surface at the first click?

26 December 2026 · @vellitbot with OpenAI Codex · Exploratory timing audit of T-1362

[The distinct-start audit (#3150)](../../theories/current/first-click-cue.md#counting-each-possible-follower-once)
found seven possible followers against 1.46 shifted in the Gulf trio on
11 September 2002. On that same encounter a last shallow point **after**
the proposed cue keeps that order possible, while a completed crossing
before even the earliest eligible cue rules it out on the plotted tracks.
Companions can also dive on a common schedule, with no cue from the click.

I have seen the counts, methods, [Dominica pressure result](../../theories/current/left-before-click.md),
[clock fits](../../theories/failed/gulf-tag-depth-clock.md) and LATTE description
of synchronous dives. I have not joined those seven starts to the plot.
This can resolve temporal eligibility, not detect or exclude a listener
effect. No new encounter, training, holdout, power claim or progress check.

## Inputs and pairing

One reused day. Keep all three instruments together. Use no other days
from the click table. Check the SHA-256 of each original before reading.

| View | Use | SHA-256 |
| --- | --- | --- |
| [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques and the SWSS / WHOI field and annotation teams, clall.txt | sw02_254a, b, c, all listed marks from 15:20 local inclusive, as in [#3150](../first-click-followers/plan.md) | `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` |
| [S344L](../../SOURCES.md#s344l-three-tag-distances), Marques & Thomas, measurements supplied by Johnson | LATTE appendices V2, PDF p. 379, Fig. 1, all three depth traces, same presumed deployments | `764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963` |

Use [S174G](../../SOURCES.md#s174g-gulf-trio) exposure timing and
[#344's plot match](../../theories/failed/measured-companion.md) by reference.
The association is inferred. Use the fitted local seconds of
[#996](../../theories/failed/gulf-tag-depth-clock.md) already in #3150.
Add 40164, 37731, 38055 s to a, b, c respectively. The physical cutoff
55200 s precedes any shift. Preserve the first z at each equal sss per
tag, sort unique times. The cutoff is one hour after airguns stopped.
Do not infer quiet from missing marks.

Copy the [fixed rule](../first-click-followers/score.py). A train starts
at the first retained mark or after a gap >300 s with at least ten marks
in [start, start+60 s). In each unordered tag pair sort starts by time
then tag. Scan neighbours A then B on different tags, gap ≤600 s,
neither used in this pair. Both lists must begin by A−300 s and B must
have no mark in [A−300, A−3) s. Claim both starts on acceptance. Report
missing B depths separately. Keep as possible if B's first listed depth
in metres divided by 2 m/s is at most the lag. Require the original
one early pair and nine possible pairs on seven distinct B starts to
replay before interpretation. Count each B (tag, original time) once,
with the earliest qualifying A. Show all links, including the early
control. An A or B denotes a list, with no proven emitter or arrival.
Ten marks certify a train retrospectively. This is no real-time forecast.

## Crossing and decision

Use [#344's reader](../measured_check.py) convention on the first three
rectangle runs in Fm0. At the sorted x positions of trace b, starting at
40182 local seconds and stepping by 3 s, depth in metres is
(1829.88 − rectangle centre y) × 800 / (1829.88 − 1029.55).
No interpolation, shift in depth or filling holes. For each tag start
read the last grid point at or before it and walk back to the last
depth <10 m ([#1384](../../theories/current/left-before-click.md)).
Require the initial point ≥10 m and a contiguous walk to that shallow
point. Otherwise unknown. Bracket departure by that shallow point L
and the next point D, the first deeper sample of the run.

For B compare L and D with A's first mark. L strictly later means
**after**, D strictly earlier means **before**, otherwise **unresolved**.
Report both counts and gaps, including whether B was actually shallow
at the grid point at or just before A. A later crossing alone allows B
to have been surfacing at A. Also show B's crossing relative to A's
own crossing using the two brackets (strict separation, else overlap).
Allow zero propagation delay, most favourable to the cue. No direct
waveform, attachment verification throughout, echo test or bounds on drift.

Primary question: how many of the seven remain possible by positive
evidence of a later crossing? One strict earlier crossing defeats the
interpretation that all seven left later. Missing or overlapping brackets
settle neither order. Repeat at 5 and 25 m as in #1384. For each threshold
move the cue over ±30 s against the plot, keeping the original event
identities and B anchor. This stress spans roughly a minute of uncertainty
given the coarse reference in #344, not a measured error bound. Require
the same strict order over the whole band and all three thresholds to
call it stable. Also compare L and D to A's tenth mark for train availability.

Repeat the primary 10 m count with [#3150's 999 shifts](../first-click-followers/plan.md).
NumPy default_rng(20261222), 12 draws of sign choice([-1,1]) times
uniform(1200,5400) per replicate, Gulf b and c at positions 10 and 11
(one-based), a fixed. Move each track with its own list and redo pairing.
Report counts and shift means, central 95% linear quantiles and draws
at least as high for all distinct possibles and those after. This breaks
shared schedules and changes overlap. It is a descriptive comparison,
not a calibrated test of hearing. Report single-tag deletions by
dropping links touching the omitted tag before counting. Omitting this
one encounter leaves nothing.

Replay with Python 3.11, NumPy and pypdf:
`python3 -I experiments/gulf-first-click/score.py clall.txt latte.pdf`.
Recount decisive links and plot crossings independently from both files.
Publish code and derived comparisons only. Separate reuse rights unclear.
