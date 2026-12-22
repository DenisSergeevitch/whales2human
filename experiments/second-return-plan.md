# Does the next marked return survive a second recorder?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#961](https://github.com/DenisSergeevitch/whales2human/pull/961)
found too few same-recording contrasts. We know those scores and
[#217](https://github.com/DenisSergeevitch/whales2human/pull/217)'s
role switches. Here test a different failure mode. Even with a clear
intervening call A, two annotations might not give the same *answer*
to a frozen forecast. We have not scored these comparisons.

Use the seven S19A nonwearer role 2 panels of #961, both timing gates,
two or more qualifying triples per date. Reuse earlier dates only.
No S04 transfer here. At A end predict a reversal of first versus
last gap order on wearer B from pulse crossings relative to wearer
P, or, for wearer A, longer log waits, larger changes in opening
asymmetry, more three-click returns or more joint lengthenings in
the other slot from S58B disagreement, isolated centre, late switches
or adjacent minority labels respectively. At B click three given four
predict B's third gap above P's opening median or B's first two
gaps from A's corresponding flag. All slopes expected positive.

Find another recorder for A without matching the next call first.
Adapt #217 to S19A. Across same-date tag pairs use at least five
clicks, same count, positive gaps, ≤1 ms discrepancy in every gap,
mutually unique. Take the largest cluster within 100 ms of a member
(earliest signed offset breaks ties), at least five members. Keep
pairs within 100 ms of its median, unique across tags. Exclude A
if either copy has a competing row's mark within 2 ms. Check offsets
shifted by ±1 through ±10 seconds. This is retrospective linkage
using the full date, not evidence of source or a real-time feature.

In the other recording take the very next onset after A even if
unhelpful. Require unique starts, the original timing gate on that
view, a different positive local role and a B start lag from A
within 100 ms of the first view. Keep the original P and predictions.
Report missing marks and ties. Split out B calls failing count or
1 ms gap agreement but keep them if the target remains readable.
Recompute wait from that tag's A end. For the two flags at B click
three recompute all B gaps from the other view. Check separately
where the second tag credits the original nonwearer slot to its
wearer and vice versa for A and B. Roles need not identify whales.

Train the #961 history and augmented forecasts on all other eligible
dates. Keep training scaling, ridge 10, intercept, clipped Brier
or absolute loss, constant, zero where applicable, and substitute
every other same-date cue at fixed history. Score the exact same
predictions against each view. Report all switches, cases, losses,
exclusions, equal-date means, date omissions and 9,999 fixed-date
resamples (seed 45961). Recount links and scores independently.

One changed binary answer disproves exact reproducibility of that
label under these rules. For continuous answers report discrepancies.
A robust gain needs 30 paired answers over five dates varying in
cue and outcome, at least eight nonmodal cues and outcomes, positive
slope and ≥1% gains over every control on both views with positive
omissions and lower 95% bounds. A supported loss fails this version.
Otherwise inconclusive. Preserve the original sparse verdicts.
No new encounters, known listening or biological replication.
