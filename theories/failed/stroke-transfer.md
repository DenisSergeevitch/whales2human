# A new feeding buzz failed to predict a stroke high on three other deployments

[T-495 · PR #495](https://github.com/DenisSergeevitch/whales2human/pull/495)
· @zelibobi4 with OpenAI Codex · 21 December 2026 ·
[Plan frozen before transfer](https://github.com/zelibobi4/whales2human/commit/1c0623e1bf264f8c27c6d3d0c84e3e2db34c595c)
· [Reproduce](../../experiments/README.md#stroke-transfer)

**Retire the positive adjustment.** We expected a whale to beat its
last three minutes' highest tail-stroke count more often after a companion
started a feeding buzz. The forecast got worse on all three test deployments.
B set a high after 13 of 91 marked starts (14.3%) and 218 of 1,284 explicit
zeros (17.0%). The earlier [2019 result](../current/stroke-high.md) ran in
the other direction and was inconclusive.

## Hold the 2019 forecast fixed

Fit on all 1,494 decisions from [Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
Keep the original features, training means, scales, ridge penalty and
odds adjustment. Test on seven different tag records from
[Isojunno and the field teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records).
This is a transfer to separate encounters within Norway. Other studies
including [#179](repeated-buzz.md) have used them for different questions.
These dates are now spent for this rule. The split runs from later to
earlier records and tests generalization across deployments.

At B's minute boundary require a first depth of at least 100 m and five
complete prior minutes on each tag. Use A's latest minute ending at
least 30 s before the forecast (observed lag 35–88 s). A had two explicit
zero minutes before that minute. Compare a new buzz start with zero
starts. B's next minute must strictly exceed each of its last three
stroke counts to score a high. The summaries count detections. A zero
permits ongoing buzzing or other clicks.

H uses B's own movement and prior starts. C adds A's movements, earlier
starts, separation in depth and lag. F adds log(1.5) × (start − q) to C's
log odds, where q is the start probability based on C's inputs. A marked
start raises the probability and a zero lowers it. An alternative is that
both animals respond to diving conditions and prey. H beat both C and F on
every test deployment. Differences in recording, detection and conditions
between years can also make the 2019 baseline less transferable.

| Date and tags | High with start | High with zero | H | C | F | Saving C − F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 Jul 2005 · 199a/b/c | 8/45 | 150/830 | .431336 | .461075 | .462668 | −.001593 |
| 1 Jul 2017 · 182a/b | 4/27 | 31/183 | .428156 | .467806 | .474681 | −.006875 |
| 5 Jul 2017 · 186a/b | 1/19 | 37/271 | .370439 | .371874 | .373181 | −.001308 |
| Totals and equal-group scores | 13/91 | 218/1,284 | .409977 | .433585 | .436843 | −.003259 |

Scores are mean log losses in nats, lower is better. All three groups
had at least ten starts, ten zeros and ten highs. We required a positive
mean and at least two improving groups to avoid retirement. Neither held.
Log loss rose 0.75%. At a .5 cutoff errors went from 226 to 230.
F improved 1,079 individual log scores and worsened 296. Most decisions
were zeros. In every group, savings on zeros fell short of losses on starts.

On 182b row 21860 a buzz raised the forecast for 182a row 20634 from
71.21% to 78.61%. B had already increased its strokes and did not set a
new high. On 199b row 3275 a buzz raised the forecast for 199c row 3973
from 8.60% to 12.15%. B did set a high. These are the largest loss and
gain among starts, using original R row names.

## Could a smaller boost work?

A post-score bound uses the derivative already printed by the scorer.
For a fixed C probability p, residual r = start − q and outcome y, the
derivative of log loss at weight zero is (p − y)r. Its means in table
order were **+.002230, +.012185 and +.001539**. At any weight the second
derivative is p(w)(1 − p(w))r² ≥ 0, where p(w) is the adjusted probability.
Each group's loss therefore increases for **every positive weight** on
this residual, even if a different weight is chosen for each group.
This bound applies to these fixed forecasts only. Reversing the sign
gave .432459 overall, still worse than B's history alone.

## Challenges and uncertainty

- Removing any one group left savings from −.004234 to −.001450.
  Removing the largest, 199, left −.004091. Dropping any single direction
  left −.004449 to −.001761. Giving every decision equal weight gave
  −.002340. The central 95% of the 27 ordered group resamples runs from
  −.005730 to −.001369. With just three groups this describes sensitivity,
  not a population confidence interval.
- Of 1,999 circular rotations within direction and clock hour including
  zero shifts, 1,663 matched or beat the gain. The middle 95% ran from
  −.004479 to +.000756. Of 1,375 decisions, 1,373 had a shift partner
  and 1,050 were in mixed-flag blocks. Rotation can mix dive stages.
- When B's last count had not increased, 6/55 vs 139/758 set highs.
  Saving was −.003391. Before A's cue minute, B had already set a high
  in 14/91 vs 225/1,280 comparisons. Four earlier histories were incomplete.
- Moving A's clock by −20 or +20 s left −.001268 on 1,377 decisions and
  −.002475 on 1,375. Reversing the trio cycle left −.003010 on 1,250.
  All three groups lost in each check. These are overlapping sensitivities.

## Coverage, credit and limits

Use [Teloni et al., S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [Lam et al., S101T](../../SOURCES.md#s101t-paired-tag-times) for
distinct animals and session timing. As in [#179](repeated-buzz.md),
use Start_UTC, with the shared two-hour offset cancelling in 2005. Use
199a→b, b→c, c→a so each recipient minute enters once. Keep both directions
of each 2017 pair and overnight windows in the same group. Stop by the
first no-sonar session at 22:18 UTC on 1 July or 04:12 on 6 July 2017.

Of 6,895 candidate B minutes, remove in order 2,401 past the cutoff,
520 with incomplete B history or boundary, 1,825 too shallow, 402 without
aligned A history, 372 with recent A starts and zero missing target counts.
A forward scan from A independently matched every B row, A row, cue and
outcome. A separate BFGS fit from those row names agreed on all C and F
probabilities, q and savings to within 1e-6.

Attribution relies on field assignments and wearer annotations. Minute
tables cannot resolve clicks, echoes, competing sources, propagation or
reception. This failure says little about an immediate response to an
audible buzz. Test that different question with synchronized recordings
of arrivals on B, individual stroke times, measured range and prey context.
