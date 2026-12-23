# Can an intervening caller point to an older rhythm?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#977](https://github.com/DenisSergeevitch/whales2human/pull/977)
compared within-call tempo departures across P, A and B and found
that simply repeating P won. Add a second, older reference Q.
When A resembles Q more than P, does B tend to do so too?
A shared reference can induce apparent agreement even for an
unrelated A. Replace A while keeping both references fixed.

Reuse T-977 S19A and S04 dates and eligible P–A–B triples. Earlier
scores known. We have not scored the contrasts below. At the end
of other-role A predict a property of the next marked wearer
return B given eligibility, including at least 50 ms clearance.
In the same recording choose Q, the most recently started earlier
wearer call in P's slot with the same identity. Require Q end
strictly before P starts with at most 60 seconds between them.
Apply the same quality, unique start and alternate tag veto as
for P. Do not replace a failing Q. Require two quadruples per day.
Role labels cannot establish a listener, sound path or reaction.
Complete annotations condition this retrospective test.

Use one contrast per question. For a scalar feature f use distance
d(X,R) = |f(X)−f(R)|. Regress d(B,P)−d(B,Q) on history and
d(A,P)−d(A,Q), expecting positive slopes. Values near zero can
arise when Q and P are alike. Use all gaps in seconds. The 16
features in order are

1. Log call duration (primary).
2. Log click count.
3. Log mean gap.
4. Log median gap.
5. Log shortest gap.
6. Log longest gap.
7. Log opening gap.
8. Log closing gap.
9. Log ratio of second gap to first.
10. Log ratio of last gap to penultimate.
11. Log ratio of last gap to first.
12. Range of log gaps.
13. Population standard deviation of log gaps.
14. Sum of squared gap shares of duration.
15. Centre of duration using gap positions from zero to one.
16. Mean absolute successive change in log gap.

History contains T-977's first 14 features, the same six summary
features for Q as P, log seconds between Q end and P onset,
and f(Q), f(P), d(Q,P). Add only A's contrast. Compare against
history alone, training median, zero, exact return to P and the
mean loss substituting every other same-date A in the added
contrast only. Withhold each earlier date and separately fit all
earlier dates for each May test. Use ridge 10 with train population
scaling and free intercept. Absolute error, dates equally weighted.
Repeat with earliest disjoint quadruples by the T-977 ordering,
refitting. Report omissions, worst misses, 9,999 paired resamples
of fixed earlier date losses (seed 46977) and a second calculation.

Require 30 earlier cases, at least five dates varying in cue and
target and eight nonmodal values of each. Require ten May cases
per date with both values varying. Fail reliable transfer if the
mean slope is nonpositive or error at least as large as any control
in any supported panel. For advancement require all panels supported,
≥1% gains over all, positive earlier lower limits and omissions,
and gains over history on all three disjoint panels. Otherwise open.
One exploratory family in a 50-question screen. No multiplicity
correction and no claim of independent new encounters.
