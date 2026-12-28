# Does an off-beat start move the next turn after a steady run?

2026-12-27 · @dKosarevsky with Codex · exploratory transfer.
[#3672](https://github.com/DenisSergeevitch/whales2human/pull/3672)
found only eight steady paired cases on 2014–16 tags. Its
[review](https://github.com/DenisSergeevitch/whales2human/pull/3672#issuecomment-8106922610)
bounds gains on the original histories. Here neither collection
shares a recording with those 14 dates. Does the partner follow
a signed timing deviation after a steady history, and could one
omitted annotation create the opportunity itself? Saw #3672,
#3670, #69, #493, #1647, #1056, #1058, #1068 and the S04 headers,
no scores for this rule on either collection. The dates have been
used by others. No reserve, tuning or claim of a new population.

## Two separately reported sources

[S04](../../SOURCES.md#s04-may-recordings). Verify the 27 May 2018
sheets in [inputs](../inputs.sha256), plus sw140b 19, 21, 26 in
[sensor-shape](../sensor-shape.sha256) for duplicate screening
only. Read first sheet, skip header, size in column 1, Focal in
column 2 and nonblank click times in seconds from column 5 onward
(sorted). Use worksheet row numbers starting at one. Days 140 and
143 are May 20 and 23, same date across tags. Keep clips separate,
two date summaries, possibly one encounter. Exclude entire sheets
with nonbinary or blank Focal, also uncertain 140b 27 and 143a 8
per [#33](../../SOURCES.md#s04-may-recordings). Include those two
in sensitivity only. Flag size mismatches and fewer than two times.
As in [#493](../may-join-plan.md), flag any focal 1 mark matching a
focal 1 on another tag that day, comparing all 30 sheets with
valid sizes, same click count and every successive gap within
2 ms inclusive. Use both directions of Focal 0/1 as labels,
never interpreting a blank as 0. Focal may reflect loudness,
0 pools callers, clips can miss codas. No IPI or level assignment.

[S62R](../../SOURCES.md#s62r-remote-codas). All 33 Haifa sheets and
33 WAVs in [paired-opening](../paired-opening.sha256). CETI22-027
and the 32 CETI23 files are two year groups at most. Keep files
separate. No joining timing with S120, no date inferred from
neighbours. Use first-sheet numeric rows, all nonblank cells as
increasing click seconds. Follow [#1058](../w04_remote.py) by
filename then worksheet row. Drop invalid order and rows repeating
a kept row anywhere, equal count and all corresponding successive
gaps rounded to microseconds differing by strictly less than 2 ms.

Apply [#1056](../remote_shortage.py) to the remaining rows.
Channel mean, zero-phase Butterworth 4th order 2–24 kHz. Around
the strongest absolute sample −2 to +4 ms from each click take
Hilbert envelope −0.5 to +8 ms, subtract median and autocorrelate,
normalize by lag zero. Skip incomplete windows and zero energy.
Take the highest local peak from 1.8 to 5 ms of the mean across
clicks, with parabolic refinement. Require >=4 listed clicks
and >=60% of usable individual peaks within 0.05 ms. Group these
pulse intervals in sorted order, splitting at gaps >0.04 ms.
Keep groups of >=8, take their medians. A centre qualifies if
median absolute deviation <=0.035 ms, >=0.10 ms from every other
kept centre and >=8 reliable values within 0.05 ms. Assign a
reliable row only if within 0.05 ms of exactly one qualifying
centre. Unlike #1056, require two such centres for a pair. Split
sequences at unknown rows. No pairing by onset rhythm. This uses
full clips to label sounds retrospectively. Pulse similarity can
pool animals. Independent microphones and direct paths unverified.

## Frozen comparison for both

Within file sort starts by time then row. Flag onset ties, both
members of any different-label pair sharing clicks <1 ms apart
or matching all gaps within 2 ms inclusive at equal count and
starts <=1 s apart. Quality flags use whole rows. Never skip
a flagged start to find a replacement. Also report ties-only
sensitivity keeping all other file and identity rules intact.

Copy [#3672's rules](https://github.com/dKosarevsky/whales2human/blob/90828940c/experiments/offbeat-reply/plan.md).
At consecutive unlike B then A starts <=10 s apart use each
role's last up to five consecutive onset intervals strictly
before A, scanning backwards until an interval >30 s. Need
>=2 each with both medians in [1.5,8] s. Require A's prior
intervals all within 0.5 s inclusive of A's median p. Let e
be A's new interval minus p. New interval <=12 s and
0.5 s < |e| < p/2. No flag on cue or history marks. Separately
count steady B too, and >=3 earlier A intervals. No eligibility
from future pace. Show all-history results without steadiness
as a diagnostic, never as steady evidence.

Predict delay to first later B in (0,10] s. Given u seconds
since B last started, use the median of a lognormal interval
with median B's prior median, log SD .35 conditional on (u,u+10],
minus u. Follow adds e/2, mirror subtracts e/2, clip to [0,10].
Also use mean of prior medians, or fixed 4.2865875 s (#3670),
as unchanged lognormal medians. Score only the first B if
unflagged. On scored cases also compare the next full B interval
and A's own next interval, using u=0, their own pre-cue periods,
first unskipped endpoint <=10 s after its preceding start and
unflagged. A separate own-only audit uses all A starts meeting
A history, steadiness and departure rules without any B requirement.
For own-only, apply the same rules even if a file has just one
assigned role. No missing return interpreted as silence.

Report absolute errors, signed gains (own minus follow), wins,
case locators and missing outcomes. Give equal weight to dates
(years for S62R) within source. Report early/late, drop B waits
<=150 ms, omit each group. Compare average over all circular
shifts of e within file and ordered labels among scored B cases,
including zero. Keep #3672's support floor (50 scores, 20 per
sign, five groups with five each). Neither source can meet it,
so audit feasibility and individual counterexamples only. A
descriptive lead needs >=50 ms gain vs own, beating mirror,
shared, fixed and shifts and positive for each sign and on each
date. No claim of replication or causal direction.

## Challenge to the opportunity itself

For each primary retained sequence delete each assigned row once,
keeping labels, flags and segment boundaries fixed. Recompute
all histories and steady B forecasts. Count deletion trials
creating or destroying valid scores by A cue row, and changes of
B target for surviving cues. List distinct manufactured cues.
No assertion a particular row went missing. Verify decisive
counts separately from source rows. Run
python3 -I experiments/steady-jazz/run.py DATA
where DATA contains S04 and Remote. Only aggregate findings and
row locators may be shared.

## 2026-12-27 · May checks after seeing five wins

All five scored steady cues were early. Follow beat own in five
of five but lost to the fixed clock in the date average. The
only late cue lacked a timely B. Two windows overlap. No changes
to selection. Make three descriptive challenges.

1. Does the size matter? Compare the observed loss to all 5!
   permutations of the signed e values across these five cases,
   weighting dates equally. Include identity and ties. No claim
   of exchangeability. Also try subtracting the same half-second
   from every own forecast (floor 0), using B's last interval
   alone as the lognormal median, and applying e/2 to the fixed
   forecast. Count wins, show pooled and equal-date errors. Drop
   each file, then take disjoint cues per clip in time order
   (next A strictly after prior retained B target).
2. If the single missing B were known somewhere in (0,10] s,
   bound follow gain vs own and fixed by evaluating the date
   averages at 0, 10 and all predictions for that cue. This is
   an envelope over one hypothetical annotation, no imputation.
3. For the four contributing S04 FLACs in [may-audio](../may-audio.sha256)
   use #1056's same pulse estimator and reliability threshold.
   For each case take all A and B history rows, cue A and target
   B. Check whether each role has >=3 reliable estimates including
   its endpoint, all within 0.05 ms of its own median and medians
   >=0.10 ms apart. This stress test is not a validated identity
   screen ([#748](../../theories/current/audio-ipi.md)). Report
   failures without removing them. No change to decision.
