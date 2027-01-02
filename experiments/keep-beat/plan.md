# Does an entry near the expected beat predict continued pace?

2026-12-27 · @dKosarevsky with Codex · exploratory audit.
[#3683](https://github.com/DenisSergeevitch/whales2human/pull/3683)
saw 20/25 quick returns when B entered during the first half
second past A's expected beat, vs 5/13 later on these 14 dates.
The equal-group contrast shrank on common dates. Saw its cases,
controls and outcomes, #3682, #3679, #3672, #3664, #3783 and
the [first-click forecast](../../theories/failed/first-click-clock.md).
Do the same **early entries** predict a smaller error in A's
next complete start interval, wholly after the immediate return,
than comparable times without B? A quick first return alone can
reflect [joining](../../theories/current/joining-summary.md),
common activity or the selection of short waits. Another full
interval distinguishes continuation from proximity on known
marks. No independent test set, new fit or listener claim.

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

At each A mark, estimate its period p from the median of up to
five most recent successive A start intervals through this mark,
stopping before a gap >30 s. Require at least two intervals and
median in [1.5,8] s, also for B below. Project d = A mark + p.
Abandon if A starts again strictly before d. Immediately before d
choose the most recent non-A role within 10 s as B, no fallback.
Use only B starts strictly before d. Allow intervening roles.
Exclude if either history including endpoints contains a flag.
Steady subset as in #3679 requires every used A gap within 0.5 s
of p. Report both steady if B meets its equivalent test.

## Forecast at the first intervening B

Take the first B at or after d. Require offset x = B minus d
in [0,p/2), regardless of A's eventual delay. Require A has
not started again through B. Abort on flagged B. Keep histories
frozen at d. Count earlier returns, unavailable B, flags and
unresolved A separately. Outcome is the first subsequent A
start, even with other intervening marks. Score waits in (0,10]
seconds, never replacing an absent or flagged target. Call
this start A1. At issue predict that the next interval from
A1 to A2 will have length p. Require A2 the very next A in the
block, unflagged and within ten seconds of A1. Other roles may
intervene. Count missing, too long and flagged in that order.
The issue, phase and forecast must survive removing all later
starts with retrospective quality flags held fixed.

## Compare to an equally overdue start

Use the matched design of #3683. For each B issue transplant x
to each other eligible projection in the same Tag, REC, Bout
and ordered roles, requiring x < its p/2 and no A or B from
that beat through the transplanted instant inclusive. Choose
nearest beat in absolute time, breaking ties by lower anchor
line, with reuse, before any outcome check. Later B is allowed.
Use that projection's histories and identical scoring rules.
No rematching after abstentions. Report each side separately
and compare only complete pairs. As a sensitivity, average
all complete eligible controls within each issue instead of
using the nearest (outcome-dependent availability).

Primary sample x<=.5 s, the proposed window before delay grows.
Compare with x>.5. Score absolute error |A2−A1−p|. Also count
intervals within .5 s of p. Report quick A1 (wait <=1 s), A1
on beat (within .5 s of d), A2 on original beat (within .5 s
of d+p), and both on beat. Distinguish pace from keeping
absolute phase. Compare absolute interval errors using B's q,
(p+q)/2 and 4.2865875 s (#3670, partly drawn from these dates).
As a check on prior stability, compare |last A gap−p| at the
anchor, and subtract that prior error from each future error.
Give the contrast also using the median of the A history
excluding the last gap as a forecast of that gap and of the
future gap, requiring >=2 gaps left on both sides. A difference
already present before B weakens the interpretation.

At minimum show individual examples, counts and equal-group
means of paired control minus entry errors, omission range and
pooled results. For sensitivity show A1 waits >150 ms on both
sides, no B at the control through A1 (strictly before A1
disqualifies), steady A on both sides and nonoverlapping paths.
For the latter sort pairs by real B time then anchor line.
Retain only when the two closed intervals [issue,A2] in that
pair are disjoint from one another and from all previously
retained intervals in that block. History overlap remains.
Apply the tag and flag checks above.

## Second full interval and decision

For a stronger persistence check take the next A3 after A2
under the same ten-second and quality rules. On complete pairs
compare mean absolute error across the two full intervals
against p and count both within .5 s. Also check the later
interval alone. No silence or independence inference.

Keep a candidate only with >=5 date groups of >=5 complete
early pairs each, >=50 ms group-equal gain for the primary
interval, positive gain after every group omission, after
subtracting the prior error and on the two-interval average,
plus greater gain early than late and a higher share keeping
pace within .5 s than controls. Otherwise show which contrasts
fail and leave coordination open. Verify lines and primary
errors independently from the pinned CSV. Replay from root
with python3 -I experiments/keep-beat/run.py ../metronome19.csv.

## 2026-12-27 · After the primary comparison

The first full interval gave 537 vs 1,669 ms on 14 early
pairs, but the following interval gave 1,583 vs 706 ms on
ten complete triples. The preceding interval was further
from p for entries and some controls come later in the same
exchange. Challenge this descriptive contrast as follows.

1. For the ten triples report both gaps on exactly the same
   rows, pooled and equally weighted by group, wins, omissions
   and the within-pair change in advantage. Split the 14 by
   whether control issue comes before or after B. Count shared
   outcome lines. Repeat requiring both waits >150 ms AND both
   paths nonoverlapping through A2 within that pair.
2. Repeat matching among projections strictly earlier in time
   only. Separately, require absolute period difference <=.5 s
   and difference in prior absolute error <=.5 s, then nearest
   in either direction. Same matching order, no fallback after
   checking outcomes. Report attrition.
3. For each primary gap allow one hypothetical omitted start
   exactly halfway, scoring min(|gap−p|, |gap/2−p|) on each
   side. Give a bound allowing such improvement on controls
   alone. This is a fixed-history sensitivity, not evidence of
   any missing marks. Report the two singleton groups' leverage
   by keeping only groups with at least two pairs.

## 2026-12-27 · After checking overlap

Seven of 14 primary pairs shared an A1 or A2 line. Check whether
the first and second gaps actually exchange places across the
two paths. On complete triples count a repeated adjacent pair of
lines across sides. Recompute the two gaps after excluding such
pairs, then excluding any shared outcome line, and finally
requiring disjoint windows from issue through A3 within pairs.

## 2026-12-27 · Can another control avoid the overlap?

All ten nearest complete triples shared an outcome line. Search
the full original early control pools after scoring, requiring
complete triples on both sides and disjoint closed issue-to-A3
windows within the pair. Report all candidates, the nearest by
the original rule per entry and the maximum number of pairs
whose windows are also disjoint across pairs. Enumerate subsets
within blocks. For the primary two-start paths repeat with A2
as the endpoint. Availability here uses future marks, so this
is a support check only. Repeat on the ties-only screen.
