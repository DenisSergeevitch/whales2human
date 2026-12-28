# Does the other role run late, or did we skip its first turn?

2026-12-27 · @dKosarevsky with Codex · exploratory audit.
[#3672](https://github.com/DenisSergeevitch/whales2human/pull/3672)
lost 141 ms on 33 late cues on these same 14 dates, but started
looking for B at A's actual start. [#3679](https://github.com/DenisSergeevitch/whales2human/pull/3679)
had no scored late cue after a steady history on other recordings.
Here freeze B at A's **expected** beat. If B starts while A is
late, looking only after A can select a different event. Measure
that change directly, then test what the late start adds for B
still pending. This can resolve selection on known annotations,
not pass a listener check. Saw both studies and the related
[#1336](../../theories/current/off-beat-join.md),
[#1797](../../theories/failed/off-beat-audit.md) and
[motion control](../../theories/failed/return-clock-profile.md).
No reserve or independent encounters.

## Observations

Use [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
All excerpts, one tag per date in [register](../../tools/encounters.csv)
order. 2014 Apr 16/24/29 = 106a/114b/119b. 2015 Mar 2/19/26/31
= 061b/078a/085a/090b, Apr 1/7/10 = 091b/097a/100b. 2016 Apr
12/24 = 103a/115b and May 12/13 = 133a/134a. Combine Mar 31
and Apr 1, also May 12 and 13 as two adjacent-day groups.
No pooling of other tags, S01 or movement views. No split by
raw date spelling. Avoid the known clock gaps on 091a/078c
and 133b's missing focal flag. Use local Whale numbers only
within Tag, REC and Bout. No Focal, wearer identity, IPI or
cross-tag clock inference. All groups reused, no fitting.

Sort by TsTo in seconds then CSV line (header one). Keep every
mark in sequence. For quality control flag both rows of any
different-role pair in that group with any reconstructed clicks
less than 1 ms apart (TsTo plus cumulative positive ICI1–40).
Also flag ties in onset, [#2524's echo pairs](../../theories/current/second-voice.md)
at zero-based data indices 899–902, 3783–3786, 3798–3799.
Treat zero or missing ICI as padding. The screen uses full marks
retrospectively, never to skip to another onset. Repeat without
the click and echo screen, still dropping ties. Missing clicks,
echoes, resets and contradictory wearer labels remain possible.

These are #3672's screens and history rules. In view of the
[known faults](../../tools/known-faults.md), also omit the
whole of 061b (possible pooled label and incomplete clicks)
and separately omit 119b, 090b and 091b together (conflicting
wearer credits). No waveform, direct path, attachment, clock
error or independent caller guarantee. A and B denote marks
on one recording clock. Do not equate missing marks with silence.

## Two clocks, one target

At each A mark, estimate its period p from the median of up to
five most recent successive A start intervals through this mark,
stopping before a gap >30 s. Require at least two intervals and
median in [1.5,8] s, also for B below. Project d = A mark + p.
Abandon if A starts again strictly before d. Immediately before d
choose the most recent non-A role within 10 s as B, no fallback.
Use only B starts strictly before d. Allow intervening roles.
Exclude if either history including endpoints contains a flag.
Steady subset as in #3679 requires every used A gap within 0.5 s
of p. Show both histories steady separately.

Classify by first subsequent A. Require interval from previous A
<=12 s and unflagged, delay e from d in [0,p/2). Near beat =
0 to 0.5 s inclusive, late = above 0.5 s. Count missing, outside
and flagged separately. Take first B in [d,d+10], even before A.
Abstain on flagged target without seeking another. Count B before
A and its lead, also leads >150 ms (timing stress only). Compare
with taking first B strictly after A through the SAME deadline,
including only unflagged targets. Compare both on common cases,
retaining identical histories. Report missing replacements.

Use #3672's forecast F(m,u,h) for time left after elapsed u,
conditional on a return by u+h. For lognormal interval of
median m and log SD .35 invert the midpoint of the CDFs at
u and u+h, then subtract u. At d take u since last B, h=10,
m=B period. Also use fixed 4.2865875 s (#3670, reused data)
and mean of A and B periods. Count positive residuals (later
than forecast), also >0.5 s late vs raw B period measured from
last B. Primary diagnostic compares absolute error for own
pace vs adding e/2 clipped to [0,h] on late cases before and
after replacing the target. Using e at d is a retrospective
oracle, never a forecast. Compare a uniform +0.5 s and −e/2.
For an actual prediction at A use only original targets strictly
after A, recomputing F with u+e and h=10−e. Repeat with >150 ms
remaining. No claims about reception or response latency.

Control for ordinary variation. For each scored late case match
a scored near-beat case with same block and ordered roles and
different B target, nearest d (tie by smaller A cue line), with
reuse. Compare signed B residuals at d (observed minus own).
Also rotate late delays over all cyclic offsets including zero
within block and ordered roles in d then cue-line order. Average
the losses of half shifts on the original targets. No fitting.

## Decision

Average within date group then equally over nonempty groups.
Give raw counts, group losses and leave-one-group-out range.
Keep delayed following as a timing candidate only with >=5
groups of >=5 late scores each, >=50 ms gain vs own at both
clocks on their respective original samples, beating fixed,
shared, constant, opposite and (at d) rotation, positive gain
after each omission and positive matched difference. Otherwise
report failed contrasts and leave biology open. Repeat at d
keeping earliest d per block then d strictly after the last
retained target (tie by cue line). No iid tests. Check counts
and losses by a second scan and CDF bisection. Run from root
with python3 -I experiments/late-turn/run.py ../metronome19.csv.

## 2026-12-27 · After scoring

Observed 10 B starts before A in 38, eight replacing targets on
the 36 common cases. The half shift lost 243 ms at d and 195 ms
at A. To check whether these losses hinge on choosing one half,
give the best hindsight gain over own for any single fraction
from 0 to 1, clipping at the same deadline. For each panel
evaluate endpoints, target crossings and upper clipping points
(piecewise linear mean absolute loss, as in the
[#3672 review](https://github.com/DenisSergeevitch/whales2human/pull/3672#issuecomment-8106922610)).
Repeat on common and replaced, live >150 ms, steady and ties
only. Count how many earlier B starts are already in the first
0.5 s after d, before a delay above threshold is established.
Give examples and audit each change in residual sign. Show
unweighted losses as a concentration check. These diagnostics
cannot rescue the registered rule.
