# Can another admissible comparison rescue the closing-gap test?

Exploratory audit and planning model · 21 December 2026 · @weals-theater
with OpenAI Codex. Preserve this commit before new calculations. Upstream
9fd51e07215717dc339d3bd649c5a0ab28373ac2. No unused test set.

## Why this question

[#501](https://github.com/DenisSergeevitch/whales2human/pull/501)
by @AlexVolkov31 (4e4c73531a3a73c95ae1fdf3235ec7c705ea7ce1)
has a published matching rule, accessible S01 and S19A, a numerical
target and four date scores. It stays unresolved. I have seen the
15 pairs, the 143 ms advantage, three non-ties, both original scripts,
[#510](https://github.com/DenisSergeevitch/whales2human/pull/510)
(d2b52a445e7ad7af6f1b627d191fb20eb12c8e1e), and @siriusfreak's
reviews. Those already identify the need for five nonzero dates,
the six cross-REC matches and shared material. #510 freezes the pair
list. #905 bounds effects for fixed forecasts, #964 concerns another
endpoint and #961 counts triples. Here vary the *entire matching*
within #501's restrictions, then plan for new groups with capped waits.
No new next-speaker forecast, Pacific test or search over time windows.

## Primary endpoint and graph

At the first >=100 ms interval ending at click nine or later in a
W01-eligible series, predict an earlier next marked start by the
opposite local side (wearer vs pooled others). Compare its wait
capped at two seconds to a peer reaching the same click without the
alarm, same direction, tag, opening pace within 10 ms and elapsed time
before the gap within 100 ms. Use the exact #501 credit, clock,
coverage, duplicate and ongoing-call screens on one tag per date.
Blank focal status cannot agree. All earlier and spent later views
stay separate. The primary gain is peer minus alarm, averaged within
date then equally across dates. **More than 100 ms** is the original
useful threshold, fixed here. Minimum 10 pairs across three dates,
one-sided exact sign flip <=.05, positive with waits floored at .1 s
and after removing the largest date. Preserve failed thresholds.
Common activity, matching choices, boundary selection and consuming
extra time before forecasting can imitate a response.

Reproduce greedy selection. Build every eligible directed alarm-peer
edge before excluding already used rows. Give each row at most one use
across both roles. Count dates, informative dates and independent
social units available. Bound possible gains across all maximum-size
matchings and at the original greedy size per date. Check feasible
nonzero dates even without maximizing sample size. Compare a same-REC
restriction and the original across-REC policy. Report extrema with
witnesses, not a newly selected forecast. Audit #510's switch contrast
only as a secondary paired endpoint on its frozen list and as a bound
on expanding the list, preserving successor validation. Verify primary
counts independently. No conclusion about hearing, identity or silence.

## New-data decision under uncertainty

The archive does not log all hours at risk. Estimate within vs between
variation by unbalanced one-way moments from the original pairs,
date omissions and grouping by available S19A unit. Keep negative
variance estimates visible. This is a small-sample diagnostic. Never
treat reannotations, recording files or repeated visits to a social
group as additional independent evidence.

Compare 1, 2 and 4 recorded hours per attempted visit, each including
15 minutes for establishing context. Primary budgets 96, 192, 384, 768,
1536 and 3072 hours. Assume one potential matched pair per remaining
hour, gamma rate CV 1 shared by a group, independent Poisson counts
given rate. Optimistic model uses one visit per group, 5% whole loss,
85% pair retention, 30% of retained pairs unequal. Conservative uses
two visits per group, 20% whole loss, 60% retention and 20% unequal.
Generate unequal magnitudes centered at .75 s, equal chances of .5
and 1 s. Use sign probabilities to realize 0, .05, .10 and .15 s
mean gain. Within a group mix independent signs and a shared direction
(20% of signs optimistic and 60% conservative use the group draw).
Check a slower yield and an archive-like set of unequal magnitudes,
report infeasible gains. Check differential loss and an asymmetric
zero-mean law as adversarial cases.

Average pairs within visits and contributing visits within groups.
An independent group is the inference unit. Require >=10 matched
pairs and >=5 contributing groups, recording how often even five
nonzero groups are missing. For the new test use a predeclared
one-sided 5% Student lower bound above 0 to detect a direction and an
upper bound below .10 to exclude the minimum. Report separately lower
bounds above .10 and point estimates above .10. Guard against zero
SE and insufficient support. Report false positive rates at 0 and
false exclusion at .10. Also show a clustered sign-flip sensitivity
on selected budgets and the naive paired analysis. This design
comparison does not certify the full #501 candidate rule.

Use >=20,000 simulations per main cell, fixed seeds, unconditional
decision rates counting unsupported trials as inconclusive and
conditional error rates. A provisional budget must have lower 95%
Wilson limits >=80% for direction at .10 and exclusion at zero, and
upper limits <=6% for both conditional errors. Keep misses. No
sequential looks or actual field commitment. Report independent
groups, usable pairs and non-ties, plus the pilot inputs needed to
distinguish the scenarios. Only genuinely new, passively recorded
encounters with blind source checks and verified follow-up could
test the effect.
