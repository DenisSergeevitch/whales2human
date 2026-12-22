# Do seven acoustic cues distinguish neighbouring turns in one minute?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#1004](https://github.com/DenisSergeevitch/whales2human/pull/1004)
rotated cues across dates' recordings. A shared recording context
could explain a gain over this control. No new assigned dates in
the checked S19A, S01 and S81A versions. S04 has been scored in
[#992](https://github.com/DenisSergeevitch/whales2human/pull/992).
Use the original S19A triples and S58B links from #1004. Previously
seen data. Apply the U split on all eligible triples with a known
unit and ≥2 trials per date, holding out date, wearer and unit.
Keep timing history, training gates, scaling and ridge 10 unchanged.

At five-click wearer A end with prior and next other-role P and B
predict log wait to B from a hand/automatic majority disagreement
(primary), increased opening log gap ratio change from isolated
centre, a three-click B from later label switches and lengthening
of both opening gaps from adjacent minority. With wearer P and B
predict their reversal of edge gap order at other A end from pulse
crossings. At B click three given four predict that its third gap
beats the prior P median or both previous B gaps from the analogous
A flag. Expect positive slopes. Roles are local. No hearing claim.

For every pair of triples with distinct cue values compare history,
history plus cue and that same fit exchanging only the two cue
values. Measure mean loss per pair, then equal pairs per date,
equal dates. Absolute loss for continuous outcomes, clipped Brier
otherwise. Start with same date. Require same REC and wearer,
then A onsets ≤60 s apart, then no shared call among the six.
This last comparison is primary. Count pairs, unique triples,
dates, outcome contrasts and slopes. Check a disjoint matching
greedily by nearest A onsets then row indices within date with no
shared call across pairs. Report worst errors, date omissions,
and independently reconstruct counts and loss contrasts.

Require five dates with a different outcome in some primary pair.
Less support leaves an identification gap even if an apparent gain
remains. At sufficient support reject local advantage if either
equal-date gain or mean slope is nonpositive. Require all omissions
and disjoint gains positive to retain as a candidate. Other cases
are inconclusive. Exchanging cues tests local specificity, with
possibly inconsistent timing flags. It cannot create new encounters.
