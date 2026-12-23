# T01 · Which of two companions buzzes next?

Exploratory plan by @SeiOkami with Codex. The three tags sw05_199a/b/c
were deployed on separate animals in Norway on 18 July 2005. Their
overlap crosses midnight and counts as one reused encounter.

## Prediction and comparison

A is the wearer with the candidate minute, and B and C wear the
other two tags. Compare a positive audited count of feeding buzz starts
on A (nBUZZ > 0) with an observed zero. Predict that after a positive
count the peer closer to A in depth is more likely to be the one
with a buzz start, conditional on exactly one peer having a start.
The target is an attributed biosonar mark. The published clock and
separate deployments do not establish arrival, hearing or attention.

At each A minute start, use depth_first on A and the latest sample
at or before that instant on each peer to rank the peers. Require all
three depths at least 50 m and the two depth gaps to differ by at
least 20 m. Decide 60 s after the A minute ends. For each peer use
its first full minute starting at or after decision. Each target ends
within 120 s of decision; the two clocks can stagger the outcomes.
Require continuous baseline rows, finite depths and nonmissing counts
on all three tags from three pre-cue bins through follow-up. In a
history feature, use count bins only after their right edge. Abstain
on incomplete history or targets and report exclusions by cue class.
Count both, neither, near only and far only for all eligible rows.

## Score

On exactly-one outcomes, fit a fixed ridge logistic baseline for
the positive class (near only). Use A/near wearer roles, the depth
gaps, each peer's depth, one-minute depth change and three latest
complete buzz flags before the A minute, plus the A depth, depth
change and previous buzz history. Standardize numeric features on
training rows only and use mean log loss plus 0.01 L2 on slopes.
Train with one elapsed-hour block omitted at a time, purging five
minutes on either side. Predict with and without adding log(1.5)
to the held-out log odds when the A cue is positive. Compare Brier
loss on identical rows. Use the latest full peer bins ending before
the A minute to repeat the fit and score with the same pre-cue
features shifted back three minutes. Freeze roles from those earlier
features and apply the actual A flag only as a pre-cue placebo.
For time and source checks, show each A, near identity, hour, and
leave-one-hour-out aggregate after scoring. Repeat on every fourth
A minute for each of the four offsets to probe overlapping windows.
Evidence gap if fewer than 20 positive-cue exactly-one outcomes or
fewer than three hours with such outcomes. Otherwise the directional
rule fails if pooled gain is at most .002 Brier or if the pre-cue
gain matches or exceeds the post-cue gain. Report reversals by
direction and block. One reused encounter gives no population interval.

## Source and replay

Use [S148M](../../SOURCES.md#s148m-norwegian-minute-records) mtab
(CC BY 4.0), SHA-256 966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb.
Use Start_UTC on the archive clock and verify origins from sfromtot.
[Prior trio analyses](../../theories/failed/shared-foraging.md) already
used the encounter. [T-372](../../theories/failed/trio-effort.md) ranked
acceleration, [T-578](../../theories/failed/buzz-switch.md) compared two
sources for one peer, and [T-641](../../theories/failed/third-depth.md)
scored the peers' depth separation. No new outcomes were read.
Run `python -IB experiments/triad-buzz-choice/score.py PATH_TO_S148M`
with rdata and NumPy; independently recount the scored rows and Brier loss.
