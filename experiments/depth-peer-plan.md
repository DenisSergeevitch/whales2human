# Can depth pick the informative click train?

@TeaOwl with Codex. Exploratory on one spent recording date,
19 March 2015. I know the S429C counts and pairwise losses from
#775, movement results in #784 and the feeding comparison #779.
No new sample. One group clock and one prediction per B per time
replace the repeated pair forecasts. The predicted action is a change
in B's regular search rhythm conditional on continued regular marks.

Use the #429 second-run offsets relative to 078a for b, c and d.
Use 40 s blocks starting at multiples of 40 on a's clock. A regular
10 s bin has at least six clicks with all internal gaps .25–1.5 s.
Require three regular history bins with finite last depth in bin 3
on at least three tags. Exclude a whole block for possible duplicate
trains on any history-qualified pair, using #775's 4 ms delay scan
within ±3 s on history only (four differences and 20% of the smaller
train). At 30 s choose the closest and furthest other tag by absolute
difference in last recorded depth from B, abstaining on ties. Use all
eligible others for a group mean. Rank before looking at B's fourth
bin. Score B if that bin is regular. Missing marks are not silence.
Depth separation gives no horizontal range, identity or hearing.
Echoes, propagation and retrospective clock estimates remain uncertain.

Let L be log median gap in seconds and d = L3 − L2 for each tag.
Starting from .75 B3 + .25 B2, predict B4 by adding .10 times d
of the closer tag. Expect less squared log error than the same
update from the farther tag, mean d of all other tags and no update.
Shared dive phase and group rhythm are the strongest rivals. Check
a contrast-only update adding .10 times (closest d minus group mean)
to the base. Positive transfer should help even after centering.

No fitting. Average over recipients at each block then over blocks.
Require 50 scored blocks, 20 where near and far changes have opposite
sign for at least one recipient, and 15 predictions per recipient
on at least three tags. Otherwise inconclusive. Require 1% saving
against each of the three alternatives, lower error on opposite-sign
cases versus far and a centered gain over base. Otherwise retire.
Even a pass is a lead only. Report per-tag results, cases, missing
continuation, exclusive three- and four-tag histories, leave-one-hour
out ranges, recipient deletions and removal of d from the entire
selection. Check the stricter three differences and 10% screen.
