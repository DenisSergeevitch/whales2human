# Is the score about the call, or the turn already in progress?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory score audit

[The same-caller test by @rashevskiivv](../../theories/current/next-caller-form.md)
reports .537 in its strict version. [#5765](../../theories/failed/turn-boundaries.md)
found a stronger association backwards in a small group of long calls.
[#5834](https://github.com/DenisSergeevitch/whales2human/pull/5834)
separated already started successors. I have seen those results. On the
same spent Dominica dates, I ask a different question. For successors
still ahead, how much rank advantage survives **redistributing the scores
among calls with the same incoming turn and overlap**? A call could sound
like a reply, and replies may occur in alternating stretches. A score that
only picks up that history has no advantage over its redistribution.
This is about recorded order, never a claim that a listener did or did
not respond. See [shared rhythm](../../theories/current/shared-rhythm.md).

## Reconstruct one fixed score

Use [#5595's strict program](../next-caller-form/score.py) from
`4bde9582d304ed41fab9e1171fd87b1887cb230a`, its four exact SHA-256 pins
and [duplicate tool](../../tools/coda_pairs.py) with its CSV. Credit
[Sharma, Gero and colleagues, Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues)
for S01 dialogues, rhythms and ornaments at 7228c8e and
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) for S19A
retag.csv at aab40e2. Read numeric flags by opcode only. No raw tables
or flags redistributed. The question originates with
[Lachevre](../../SOURCES.md#s5595l-lachevre-2026-on-the-timing-of-codas).

All 3,840 S01 rows, ordered by REC, TsTo then source line. Keep the
immediate neighbors in this order within REC even if excluded as index
calls. For each call get Bout from S19A within strictly .060 s on the
same tag, subtracting 7446.3355 s from sw133a before lookup. Prefer
matching Whale then nearest time then file order. If none, inherit from
the closest assigned S01 time in REC, including prior fills, then lowest
line, else 'only'. Local group = REC, Bout, Whale. Do not use inferred
identity, IPIs, tag motion or counts from the retagging. S19A can join
calls. Role numbers restart and sw061b can conflate voices. Shared clicks,
missing entries and echoes remain possible. No inference about silence,
arrival, real-time availability of labels or an individual recipient.

Use every index with a successor in REC except the second views per
tools/coda-pairs.csv (discard its click_twice line if set, otherwise
larger line for each dialogues pair), dialogue lines 110,471,556,1085,
1408,1671,1672,1685,2641,2744,3219,3514,52,129 and sw106a after 30625 s.
Fit to all those indices, including overlaps, as in the parent.
Outcome = next mark has a different Whale. Use the parent's timing without R
features, Duration, nClicks, mean gap, nClicks/Duration, first two gap
shares summed, population CV of shares, first/last ratio, ornament flag
and 28 gap shares padded with zero, using first nClicks−1 gaps. Use the
pinned program for undefined ratios. Training medians replace missing
values, center and divide by training population SD (use 1 below 1e−12).
Five GroupKFold folds by the parent's day strings, no shuffle, balanced
logistic liblinear C=1 L2 seed 0 max_iter 1000, held-out decision score.
Group all related views by launch date as in the [recording rules](../README.md#which-recordings-count)
(2014 Apr 16/24/29, 2015 Mar 2/19/26/31 and Apr 1/7/10, 2016 Apr 24
and May 12/13). No reserved or independent encounters.

## Test

1. Require the all-index within-group AUC to reproduce .53724 within
   .0001. For evaluation retain only indices with both neighbors in
   the same Bout and REC, previous onset strictly earlier and next
   strictly after TsTo + Duration. No time cap. Classify the incoming
   state by two bits, previous Whale differs and previous TsTo +
   Duration strictly exceeds this start. Report attrition in that order.
2. Within each local group compare each change with each repeat.
   Credit 1, ½ or 0 when its score is higher, tied or lower. Give each
   pair weight 1 / number of retained indices in the group. Divide the
   weighted sum by total pair weight. Control = exact expectation of
   that same AUC after uniformly permuting scores independently within
   group × incoming state. Same-state pairs get ½. For different states
   average all cross-state score comparisons including ties, retaining
   the actual outcome counts. No change in denominator. Report a
   same-state-only AUC too, preserving the original pair weights.
3. Primary = observed minus control. Predict at least +.020 (two extra
   correctly ranked pairs per hundred, about half the original excess).
   Refit and repartition after deleting each date, with all its views.
   Call the target stable only if every value including full reaches it,
   below if every value falls short, otherwise unresolved. Require two
   contributing dates or abstain. Give each date's count and paired
   scores, plus one win and loss by source line where available.
   As diagnostics use the previous-role bit alone, and omit sw061b
   at evaluation only. No alternative rules rescue the primary.
4. Check by rank sums using centered labels within each incoming state
   and ranks in the entire local group. Include synthetic checks where
   incoming history alone suffices and where it cannot separate the
   calls. This resolves how much of a score survives these two recorded
   history bits. Permutations need not represent realistic conversations.

Run `python3 -I experiments/turn-memory/analysis.py DATA` with the four
files named by #5595. Record version differences or deviations.
