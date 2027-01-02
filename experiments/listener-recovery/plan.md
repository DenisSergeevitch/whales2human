# Can averages hide short interruptions or rare changes?

2027-01-02 · @eugeneasib with OpenAI Codex. Exploratory methods audit
on already scored public tables. I have seen published results, source
code and schemas. No fresh encounters, no new recordings, no external
requests. [#5598](../../theories/current/own-minute.md) found that
adjusting for recent movement can hide a sustained planted response.
We ask a different question. Does a near-zero average hide an excess
of isolated gaps or unusually strong changes around actual calls?
Retain the previous findings. A positive statistic is a lead about
recorded activity. No listener stage check is at stake.

## A. Is activity briefly interrupted and then resumed?

Reuse [#5591](../listener-horizons/README.md) and its two panels.
[Source S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) by UNH and
JASCO via NOAA. Use only published five-second direction histories by
@abarsegov [#2038](../../discoveries/slow-click-listeners.md) and
@sergekzhr [#5253](../slow-listeners-gulf/README.md).
See [guide](../../theories/current/slow-click-summary.md) and
[#5134](../../tools/onset-level.md). The latter adjusts totals for
starting levels. Our event must be in order, active, quiet, active again.

Use one listener direction per bout start as supplied. Entrance seasons
2022 and 2024 including early 2025, all listed starts at least 60 s
from each edge and strictly more than 90 s after the previous listed
start in that file. Interior 2021–25 use published listener rows
at least 60 s from both ends. These are the original 1047 and 386 cases.
First reproduce the change in active fraction on the nearest 12 bins on
each side (round start/5 to nearest, halves to even). Then require the
whole file to end before 12 April 2025 04:21 UTC for AMAR370, and start
time of the bout ≥70 s to cover both earlier anchors. Drop partial bins.
For each cue, and 30 and 60 s earlier, take two complete 5 s bins just
before the anchor (end at floor to grid), skip any straddling bin, begin
the after window at the first grid boundary at least 0.5 s later.
An active bin has ≥2 clicks, base 36. Require both preceding bins active,
both first post bins inactive, and at least one active in the next two.
Count among ALL retained cases including those inactive beforehand.
Compare the event at the cue minus that 30 s earlier. For a placebo
compare −30 against −60. Also show the raw active opportunities.
Require an increase in both regions, tested separately. As diagnostics
delay the post window one bin, count a gap regardless of return, and
count ≥2-fold increases in detected counts (both preceding bins active,
first two post bins together at least twice the preceding total).
These do not adjudicate acceleration or replies by identified animals.

Keep both regions separate. Group by seven-day intervals from Unix
epoch using UTC file start, joining adjacent weeks when a file touches
both. Repeat interior estimates excluding files on any retained entrance
UTC date. [Known faults](../../tools/known-faults.csv) include mirrored
and tilted axes, possible ship tracks, weaker signals lost, timing of
recovery and masking after each slow click. No direction angles are
used here. The tables do not support correction of track membership,
propeller screening by waveform or individual subsecond masks. An onset
may be recognized only later and tracks use the whole recording. Any
drop might reflect masking or selection. The other direction need not
be a distinct animal and a missed click need not mean silence.

## B. Do rare strong changes cluster at coda beginnings?

Separate test in [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
BOEM, Cornell and WHOI via NOAA. Reuse @Tenischev's
[#2886](../after-a-call/plan.md), [corrected #3248](../gulf-mended/README.md)
and @ivan-magda's [#5058 inventory and grouping](../echo-pair-selection/plan.md).
All 119 table encounters are spent. Group transitively by shared UTC
dates including ±1200 s around first and last table moments. Stop if
S9 from 2 April 2020 appears. Use no location or heading. One recorder
per encounter, 197368 Hz, no offset, five-second bin containing onset.
Caller candidate is the listed bout. A prospective listener is a preceding
hunting echo line following the parent's three-minute rule. Exclude
holes, eye=not calls, empty delay and nonempty own_ms. The last screen
uses later sound and can miss a caller. The sound path and travel time
to an animal are unknown. Quiet moments are at least 900 s from calls.

Use the [original residuals](../after-a-call/listeners.py) with fixed
weights, age in minutes. Set X=(1,strength,last,ln(age),abs(before)).
Compute three scores, larger meaning more extreme.
1. Weakening over 30 s = X·(−.407,.350,.441,.050,−.335) − next.
2. Turn proxy over 120 s = abs(way−before) − X·(.194,−.042,.006,.004,.377).
3. Faster sinking proxy = way−before − X·(−.072,.050,.002,−.015,−.094).

Freeze each threshold at sorted rank ceil(.90 n) of all eligible
training=1 quiet lines. Use strictly greater. A line's change of
echo slope is no direct measurement of depth or heading. On training=0
average indicators by moment, compare each encounter's bout mean with
its own mean over ≥5 quiet moments, without fallback. Use the same
encounters with ≥1 scored 120 s earlier moment for a placebo, using all
available moments of each kind, no pairing of individual tracks. Report
mean residual contrasts too. Flag same-date train/test overlap and
repeat dropping any shared date group. No comparison is independent
replication. Earlier paths may see later sound.

## What could this study detect?

Five one-sided contrasts, two in A and three in B. For each use the
mean of equally weighted group differences, averaging cases within
week or encounters within joined dates. Test against zero with the
one-sample t statistic on groups. Report two-sided 95% intervals and
one-sided p, Bonferroni cutoff .01. Require ≥15 groups, positive after
every single group deletion and a larger estimate than the signed
placebo. Degenerate variance or insufficient groups means unresolved.
A is a common-region lead only if both panels pass. B tests stand alone.
Never infer absence of behaviour. A shared trend or detection changes
can imitate a response even when the statistical rule passes.

Sensitivity is conditional on retained tracks. Simulate 4000 studies
per setting with PCG64 seed 587901 restarted for each panel, endpoint
and omission. Under a symmetric working null flip each whole group's
observed difference and placebo by one shared fair sign. For a planted
response select 0%, 10%, 20% or 40% independently per listed case
or line (20% primary, following the [parent benchmark](../after-a-call/power.txt)).
A: for selected continuously active pre-cue cases clear the first two
post bins and retain actual later bins. Add only the event increment.
B: for each selected bout line sample a paired score-indicator change
uniformly with replacement from the parent's training injections
(planted.csv, 15 s silence, turn by .4 ms/s, or ascent by .4 ms/s
as a sign-reversed calibration for sinking, respectively). For ascent
calibrate the negative of the third score using its own quiet 90th
percentile. This is a proxy for instrument sensitivity in the opposite
direction, not calibrated power for sinking. Preserve moment and group
weights. Add group increments to signed null contrasts. Rerun the
whole statistical rule, including placebo and omissions. Repeat
without the group with the most input cases or bout lines (earliest
on tie). Report counts, uncertainty and failures. Below 80% recovery
at 20%, or false leads above 2%, treat a miss as poorly informative.
No refitting, raw detection, field power or claims about unrecorded
whales. Check all primary counts and contrasts by independent arithmetic.
