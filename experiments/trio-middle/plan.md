# How far would click two have to move to change the next-role result?

26 December 2026 · T02 · @ormeilu with OpenAI Codex · exploratory audit before scoring

Closest is [@ERuban's #2102](../who-next/README.md) on exactly these 13
Dominica dates in S01 and S19A. If shifting only the middle click of
each opening by at most 1 ms, consistently wherever the opening recurs,
can buy the required +0.005 Brier gain, timing ambiguity could account
for the missed numerical gate even with the two endpoints, history and
outcome fixed. I predict it cannot. [Shared rhythm](../../theories/current/shared-rhythm.md)
and [#1050](../../theories/failed/trio-replies.md) describe the source problem.
[#3212](https://github.com/DenisSergeevitch/whales2human/pull/3212) asks
about availability by click three. Here the issue time cannot move.

I have read the published counts, losses and unconstrained assignment
ceilings. Removing all small differences changes the sample. Giving every
mark any sign ignores how far it is from a tie. Neither checks the size
of an error needed on the original choices. A displacement of 1 ms
changes the gap difference by 2 ms, the scale of #2102's sensitivity
screen. This is a challenge radius, not an estimate of detector error.

## Fixed forecasts

Use both pinned CSVs in [the manifest](../who-next/inputs.tsv), verify both
SHA-256 digests before scoring. Reconstruct [the original rule](../who-next/plan.md)
with [choose.py](../who-next/choose.py). Use all REC excerpts for each
listed REC[2:6], one view per date in each export. Earlier dates are
2014 Apr 16/24/29 (106a/114b/119a), 2015 Mar 2/19/26/31
(061b/078a/085a/090a). Already scored later dates are 2015 Apr 1/7/10
(091b/097a/100b), 2016 Apr 24 (115b), May 12/13 (133b and 134a together).
No fitting, no reserved encounters. Exclude all other tags, undated
material, sensor views and other reannotations. S19A is a separate
sensitivity on overlapping recordings. No pooling. See [overlap](../../SOURCES.md#which-recordings-overlap)
and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fresh localized trios with covered answers identified there.

Round TsTo, ICI1 and ICI2 individually to nearest even microsecond.
Sort each REC by onset then file row (header 1). Break after successive
onsets more than 8 s apart. Use every onset including invalid openings.
At A's third click require both gaps in [20,600] ms and no other start
from A onset through click three inclusive. Reject ties anywhere in the
same segment's [A onset −30 s, A onset) history. B then C are the last
two distinct other Whale labels in reverse order. Both latest openings
must satisfy the same gap bounds and reach click three strictly before
A starts. No substitutions.

Give B and C respectively 2 and 1 plus each one's history count plus
its count immediately following A within history plus 2 if it was the
last of these followers. Divide B's weight by their sum. For nonzero
signs of gap one minus gap two and opposite B and C signs, double the
weight matching A before normalizing for the updated forecast. Otherwise
keep history. Reverse A's sign as a control with the same pace.

Only score the immediate next listed start by onset +8 s, unique,
at least 100 ms after the forecast, with role B (1) or C (0).
Count missing, tied, early, A and other separately by vote. Never skip
ahead or require a subsequent forecast. Missing marks cannot imply silence.
Report hits and source row locators for misses, mean squared probability
error within group then equal weight across nonempty groups. Reproduce
182 S01 scores and 40/87 update hits or resolve discrepancies first.

## Bounded timing errors

Fix eligibility and all first and third times, role labels, histories,
targets and recording boundaries. For every distinct input row in a
scored triple, allow a separate integer shift d in microseconds with
|d| ≤ r and both x+d and y−d still in [20000,600000] for gaps x,y.
Sign is sign(x−y+2d), including zero. Use one shift per row for all its
uses as A, B or C. Unused rows stay fixed. These corrections preserve
eligibility. They need not preserve assignment of shared acoustic peaks.
The bound concerns annotation rows alone.

Maximize history loss minus updated loss using the known outcomes,
jointly over possible signs. Also minimize at 1 ms. Retain the best
partial sum for each assignment still needed later. Verify independently
by rebuilding the choices and eliminating signs in a different order.
Compare the optimistic bound to letting each choice use its own signs
and to moving every middle click the same +1000 or −1000 µs (clip
individually to the valid range). Report changes possible by group,
each omission at 1 ms and the least integer radius reaching +0.005
by monotone search from 0 to 580000 µs, or unreachable. Show the
bound one tick below. Repeat without dominant 061b and separately on
S19A. A changed sign can create or silence a vote. Include all scores.

## What this can detect

The smallest gain is #2102's +0.005. This exact finite sensitivity
calculation decides whether even outcome-informed changes can reach
that one gate on the eight published S01 scoring groups and after
dropping the largest. Reaching it defeats my robustness prediction
on primary S01 even if the other original gates fail. It cannot
rescue the forecast. Failure to reproduce or verify means inconclusive.
No sampling power or absent biological response is inferred. No
independent test dates, empirical timing-error distribution, continuous
coverage, independent callers, movement or arrival bounds are available.
The 100 ms recorder guard cannot prove arrival at B. No listener check
can advance.

Run from the root with Python 3.11+ and the two named external files
in D, using `python3 -I experiments/trio-middle/audit.py "$D"` and
`python3 -I experiments/trio-middle/check.py "$D"`.
