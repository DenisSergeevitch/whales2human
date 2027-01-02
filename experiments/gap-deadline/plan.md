# Can the last click be recognized in time for the reply-gap comparison?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit.
[Pause guide](../../theories/current/pause-summary.md) · [shared rhythm](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question)

Closest is [T-138](../../theories/current/reply-gap-anchor.md) on the same
13 S01 dates below. If a single fixed wait for no further click cannot both
keep each A intact and expire before every B start exclusive to one clock,
the published retrospective contrast needs more than that timer to be
available online. A late start-only observation is just as relevant here,
since the comparison cuts **both** windows at the actual end plus 250 ms.

I have read the pooled and split results (74 end-only and 46 start-only
marks), the [plan](../reply-gap-anchor-plan.md), [implementation](../reply_gap_anchor.py),
the correction for the separate delayed peak, [role audit](../../theories/current/number-two.md),
[recipient clock](../../theories/failed/recipient-clock.md), [missing clicks](../../theories/current/ending-sound.md)
and [duplicate list method](../../tools/coda-pairs.md). I have not examined
the individual disagreements. No S04 or S19A pause retest, new sample,
training or biological inference. The alternative is that all relevant
starts come late enough, even if a timer cannot cover the full windows.
A prefix-dependent rule might do better. This audit resolves a feasibility
question exactly. It cannot test the absence of a response or advance a stage.

## Records and clocks

Use only Sharma et al., CETI and DSWP [S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues at 7228c8e, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Link only, no separate table terms. One tag per date in T-138 order below.
All dates spent, including every other view, excerpt and reannotation.
No files with uncertain dates enter. The paired views enter only as
alternative duration readings of the same event.

| Dates in order | Primary tag suffixes | Paired dates to keep together |
| --- | --- | --- |
| 2014 Apr 16, 24, 29 | 106a 114b 119b | 106, 114, 119 |
| 2015 Mar 2, 19, 26, 31 | 061b 078a 085a 090b | 078, 090 |
| 2015 Apr 1, 7, 10 | 091b 097a 100b | 091, 100 |
| 2016 Apr 24, May 12, 13 | 115b 133b 134a | 133 |

As in T-138, take REC characters 3–6 as tag, TsTo in seconds as first
click s and add ICI1 through ICI(nClicks−1) for end e. Ignore blank or
NaN gaps, strip trailing zeros, skip empty trains. Use decimal seconds,
check disagreements against original binary floats. Retain REC with two
or more Whale numbers and max e minus min s plus 2 s at least 30 s.
Freeze m at the pooled median duration on retained calls for the replay
and all perturbations. This is the published retrospective reference.
Use all ordered pairs of rows A and B in the same REC with different
numbers, including repeated B starts for different A. These are row
labels only. No claims about paths, hearing, attachment, or identity.
No conversion across clocks. Echoes and missing calls are unresolved.
Keep every marked start for replay, including near doubles. No silent
or negative outcome is inferred from missing rows or incomplete coverage.

## Decision and challenges

For t = B start minus A start and d = e − s, count E if
d + .25 < t ≤ d + 2, S if max(d,m) + .25 < t ≤ m + 2.
Use only E xor S. Distinguish E early (t ≤ m + .25), E late and S only.
List row locators (header line 1), time available h = t − d and
absolute clock separation |d − m|. Use all observations and count distinct
B rows separately. Stop and diagnose a mismatch with T-138.

Grant perfect separation of the clicks of each row. After **each** click
start the same timer w ≥ 0, reset by another click of A at or before
expiry. No lookahead. Premature if any internal gap exceeds w, too late
if w ≥ h (must precede B). Ignore all processing and propagation time.
For the rows contributing exclusive starts let G be the maximum internal
gap and H the minimum h. A feasible timer exists iff G < H. Report
the limiting rows, premature calls at .25 (the window opening) and
late cases at G. As a stronger challenge allow a separate optimal wait
per A and count cases with max gap of A ≥ h. This is a hindsight bound,
never a fitted forecasting rule. Check by date and deleting each date
with m fixed. Repeat excluding pairs touching lines 52 or 129, any gap
under .015 s or a multi-conversation REC (sw061b002/003/004, sw100b003,
per [faults](../../tools/known-faults.md)). Also count the timer failures
on all retained calls at .25. Check alarm timing by truncating a train
at a deadline, including an exact click tie. As a negative control rotate
all B starts together by half the original padded REC span modulo that
span from min s − 1. Recompute the same feasibility measures. This keeps
B's cycle circularly but breaks local alignment. A similar conflict there
would argue for a property of the score, not a reaction.

Check endpoint sensitivity on [T-3074](../../tools/coda-pairs.md)
`tools/coda-pairs.csv` SHA-256
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`,
table dialogues, either direction. Keep exactly one other line per primary
A, part 0, both rows with at least three clicks and all gaps ≥ .015 s.
Require clicks 2 and 3 relative to click 1 each within .005 s of the other
view (T-3074 tolerance). No shift of B or s, no absolute clock matching.
Replace only d by the other duration for **all** such A. Compare |Δd|
to |d − m|, count changes into or out of each exclusive class, report
unchanged cases and largest discrepancy (lowest line on ties). An
identical-duration substitution must change none. This is observed
disagreement, not a bound on true errors. Compare separately with the
documented 172 ms extension of line 129 where eligible. Neither test
selects a preferred annotation. B's history and shared recording remain
identical in these swaps. Shared activity and B's own tempo could explain
any shortage regardless of feasibility.

Run `python3 -I experiments/gap-deadline/audit.py FILE` with the external
dialogue CSV. Independently recount exclusive marks and timer conflicts
by a second parser and event loop. Keep failed checks and ambiguities.
