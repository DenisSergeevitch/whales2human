# When is a compromise tempo better than copying either call?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

For prior wearer P, other A and wearer return B, does stable
timing in A predict a gain from splitting the difference between
P and A in B? A caller may simply repeat its own pace. Unlike
[#990](https://github.com/DenisSergeevitch/whales2human/pull/990),
this asks about the size of a gap. It is invariant to shifting
an entire call in time with role order and eligibility fixed.

Reuse T-990 triple selection on S19A and S04, including its
disputed sheets, alternate-tag veto, 10 ms minimum gap and
50 ms end clearance. At A end forecast an aspect of the next
eligible marked B within 30 s of A start. Earlier dates and
both May dates already studied, these scores unseen. Roles are
local, no claim of a physical listener or a time of arrival.

Use four anchors in P and A, the first, last, shortest or longest
gap. In natural log seconds write x and y for their respective
values. For each anchor predict each of four outcomes with z
the first, last, shortest or longest log gap of B. The outcome
is min(|z−x|,|z−y|) − |z−(x+y)/2|. Positive means beating even
the closer endpoint. Report that fraction too. For the added
cue, omit the selected gap from A and take minus the mean
absolute log distance from y to its remaining gaps. Ties can
omit any one equal gap. Expect a positive slope. Primary first
anchor × first gap in a family of 16 related checks.

Compare T-990's first 14 features plus x, y and |x−y| against
also knowing the cue. The known separation controls how much
gain is even possible. Ridge 10 with free intercept and training
population scaling. Clip every prediction to ±|x−y|/2. Compare
absolute error to history alone, zero, training median, always
predicting minus half the separation (repeat either endpoint),
and substitution of every other cue that date averaging loss.

Withhold each earlier date. Train on all earlier days for each
May day. Equal dates. Require 30 cases on five varying dates
earlier with at least eight nonmodal cues and outcomes and ten
cases with cue and outcome varying on each May day. Fail transfer
on nonpositive mean slope or no gain over any comparator on any
supported panel. Support requires ≥1% gains over every control
in all three panels, positive earlier date omission and 95%
paired lower limits (9,999 fixed-loss date draws, seed 4801)
and gains over history after earliest disjoint selection as in
T-990 in all panels. Remaining results stay open. Report
counterexamples and check predictions independently. No claim
of replication or independent discoveries.
