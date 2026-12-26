# Is the winning side special, or just at a real boundary?

25 December 2026 · added after the [first scores](scores.txt). The local
gain was +0.01503 on S19A and +0.00708 in May. The original decision is
inconclusive. The raw sign wins on 139/200 and 37/57 discordant strict edges
and the disjoint log-gain ranges cross zero. We have also seen provisional
bounds for the raw wins across maximum matchings from an independent audit
and the ceiling for a constant odds multiplier. Preserve these as post-score
observations. We have not scored the following boundary control.

## Four observations per pair

Let two strict waits have lengths s < l, with difference d=l−s. In the
original choice one clock is at a B start while the other is d before
its own B start. If onsets merely concentrate near **either** B start,
the very same comparison can be made to favor the long wait.

Keep pairs with s≥d+1 s, so all four one-second windows are inside the
respective waits. Write S0 and L0 for the A indicators at each true return,
S− and L− for the same indicators d seconds earlier. Evaluate every cell
using the original (t−1,t] rule. Count wins, losses and ties on the same
pairs for each contrast, and show means over all eligible pairs.

* Original short advantage F = S0−L−.
* Mirror long advantage R = L0−S−. This changes the elapsed times on
  purpose. It is a diagnostic with the outcomes known.
* At equal distance from the two ends compare S0−L0 and S−−L−.
* Resolve F into the average boundary contrast (F+R)/2 and the average
  short-versus-long contrast (F−R)/2. Verify the identity on every pair.
  Count cases where both F and R equal +1. Report the same counts for
  d≥1 (disjoint one-second windows within each wait), screen shared clicks
  as in the first plan, repeat with (t−1,t−0.2], omit 2 March and show
  each May date. Do not tune the window.
* Predicted signature of a boundary association is positive F and R on
  both panels. A consistent short-wait signature requires F positive,
  R nonpositive and S0−L0 positive on both. Neither is a causal test.
  The relation between distance and elapsed time prevents holding both
  fixed when wait lengths differ.

## Apply to a separate published selection

The closest earlier paired check came to our attention while implementing
the first plan. [#1810](../../theories/failed/earlier-state.md) already
compared neighbours in 419 pairs. It used earlier movement, a different
cohort, roles and onset counts. It did not partition the global score.
Replay its [main panel](../before-joining/plan.md) with the unchanged
[builder](../before-joining/score.py) and [S06](../../SOURCES.md#s06-depth-and-posture)
Jacobs et al. v2. Use its original partner flags: non-overlapping pairs in
tag and origin REC before sensor exclusions, each at the shorter event
time, difference >1 ns, both rows passing all main motion and attachment
gates. Require the same 860 events and 419 pairs. Refit its H+O+M (1.5 s)
and H+O+M+C on the original held-date folds. Verify 43 disagreements with
13 wins for state alone before applying the geometry check. Among the 419
require two actual returns with unequal lengths and the same s≥d+1 rule.
Use any A start in [t−1,t), the native #1810 endpoints. Check that these
flags agree with its positive count at the original pair clocks. Report
all eligible pairs, without selecting on model disagreement. Do not use
movement at a mirror point or reinterpret its published prediction.

For the matching diagnostic, take all strict edges under the first plan.
Among matchings of maximum cardinality compute exact extreme win fractions
for exposed-only winners versus exposed-only rivals (exclude zero
denominators). Track reachable win and loss counts along the path,
retaining maximum cardinality at each prefix. Count tied rows for
cardinality even though they cannot decide this fraction. As a scale
check, report the best possible mean log gain against equal odds for a
single unrestricted odds multiplier applied only to A on all contests.
The winner frequency on discordant rows maximizes that binary likelihood.
This ceiling does not apply to the fitted history baselines.
