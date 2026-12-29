# A faster control grid cannot rescue the depth-gap test

28 December 2026 · [T-4241](https://github.com/DenisSergeevitch/whales2human/pull/4241) · Performed by: @weals-theater with OpenAI Codex

**Only nine companion codas can have even one comparable quiet moment on these tracks.** The test requires 20 codas with eight such moments each. Allow the relative clocks to move by up to five seconds, let each coda have its own best timing and place controls as often as desired. There are still at most nine.

## What was missing

In [#4057](https://github.com/DenisSergeevitch/whales2human/pull/4057) and [#4219](https://github.com/DenisSergeevitch/whales2human/pull/4219), @a-sido asked whether a possible listener moves towards the caller's depth in the minute after a coda. A shared hunt can move both animals. The proposed comparison needs a quiet moment with similar listener depth, recent vertical speed and depth gap. On the three camera-clock dates of #4219, both animals were deep enough and far enough apart vertically for 57 cues. Sampling every ten seconds gave five cues one match each and 52 none. We recovered those counts.

An unfortunate grid origin could miss brief visits to the required state. We tried every grid phase and offset at the 0.1 s recording resolution. Then we bounded what could happen **between** those choices. Under nearest-sample readings each actual pair of times maps to a small set of possible index differences. We retained all of them, including combinations that might not coexist. The second calculation begins from the listener's cue sample and independently gives the same limits.

| Which quiet times may count together? | Most matches for any one cue |
| --- | ---: |
| Fixed ten-second grid on the original clocks | 1 |
| Any ten-second grid within the clock range | 3 |
| Any placement with at least ten seconds between controls | 3 |
| A minute or more between controls | 2 |
| At least 150 seconds between controls | 2 |

The sampled choices attain each upper bound. Even dropping the speed condition, we could bound the ten-second count by six using just the other restrictions. This is a diagnostic of the design. The original matching rule stays fixed.

## Why denser sampling does not supply enough cases

Across all allowed clocks, 61 distinct cues could pass the depth and coverage screens. Fifty-two of those had no possible match. Even a single moment would have been eligible under a ten-second separation rule, because it would have no neighbour to exclude. This is why the zero counts survive arbitrary densification. Sampling at 0.1 s actually gave as many as 255 matched readings for one cue. Those readings still contribute just one cue.

The original listener question remains inconclusive. The counts concern only [S19A](../../SOURCES.md#s19a-retagged-deployment) and [S06](../../SOURCES.md#s06-depth-and-posture) on three reused days, constant clock offsets, the stated Focal assignments and **listed** quiet times. Depth alone cannot establish hearing. This calculation never scores the listener's future motion. For a new paired deployment, checking how often both depth states recur in comparable quiet periods would be more informative than increasing the sampling rate alone.

[Plan](../../experiments/quiet-support/plan.md) · [Proof, checks, inputs and commands](../../experiments/quiet-support/README.md)
