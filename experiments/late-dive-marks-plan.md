# Does the distribution of feeding marks predict the later wearer's next descent?

Exploratory, @weals-theater. [#577](https://github.com/DenisSergeevitch/whales2human/pull/577)
and [#892](https://github.com/DenisSergeevitch/whales2human/pull/892) already revealed
many Norwegian crossings. We know there were 25 shared returns, six on 241, but
have not scored the distribution comparison below. [#191](https://github.com/DenisSergeevitch/whales2human/pull/191)
tested one-minute departures at repeated ticks. [#553](https://github.com/DenisSergeevitch/whales2human/pull/553)
predicted how many readings would be shallow. Here a single decision predicts the
whole distribution of B's first passage. No condition on A's future or either hit.

## Decision

Use S148M groups 199, 182 and 186 for training only. Score S160W groups 241,
244, 255 and 259 without refitting. Use the exact pins, tags, masks, cutoffs,
complete dives to ≥100 m, ≤10 m returns, history guards and no-reuse rule in
[#577 at 3d73b971](https://github.com/weals-theater/whales2human/blob/3d73b971fe6f353071a0b631e02c9fcc6dbecd5a/experiments/first_down.py).
A is the earlier returner, B the later. Abstain on simultaneous returns.
At B's return t both are sampled shallow and A's latest reading is <60 s old.
A's tag supplies the hypothetical cue. B's wearer is the target. Only 241 has
sustained proximity evidence per [#401](https://github.com/DenisSergeevitch/whales2human/pull/401).
No individual audibility or social signal is verified.

Use the last up to 15 dive bins per wearer ending ≥60 s before its own return.
Each bin records one if nBUZZ or BUZZ_pres is positive, zero for a known zero.
For n bins in time order and m marked, let q be the mean of the marked
positions on the evenly spaced grid from −1 to +1. Set q to zero for no
marks, one bin or all marked. Later concentration on A might predict longer
recovery together and **lower** B's probability of crossing at each horizon.
Dive phase, last mark alone and B's own history could explain any apparent gain.

## Frozen comparisons

Estimate cumulative probabilities at minutes 1 through 15. For each prediction
use complete-outcome training examples. A first hit at minute j fixes all
15 labels even if coverage then ends. Otherwise require all 15 observed.
Use each example once for a given curve. No tuning. Forecast at horizon k
is (0.5 + sum of weights for hits by k) / (1 + sum of weights).

1. Reference curve using unit weights on all eligible individual training
   returns, even unpaired. Require the same finite history within the dive.
2. B alone on these returns. Weight by exp(−2 times mean absolute feature
   difference). Wearer features in fixed units are return depth / 10, depth
   one minute earlier / 100, dive length / 40 min, bin count / 15, marked
   count / 5, minutes from last marked bin start to return / 15 (20 min if
   absent), q, previous return-to-30 interval capped at 15 min / 15 and
   missing flag. Use the immediately preceding completed deep excursion on
   the tag without skipping. Fill missing interval with 15 min. Stop at gaps.
3. Both histories, on paired training returns only. Same weighting over
   B features, A features **excluding A's q**, arrival lead / 5 min, A's
   latest depth / 10, age / 60 s, and the mean position of A's ≥100 m
   bins on the same grid (zero if absent). This includes movement, previous
   behavior, last mark and amount even when the proposed timing cue is hidden.
4. Multiply the odds from (3) by 2 raised to −q_A. Compare with reversing
   the sign and with the mean *loss* over nonzero circular shifts of A's
   marks within its own window, holding all baseline features fixed. One-bin
   windows stay fixed. Also test a stricter control shifting only positions
   before A's last mark with that mark held fixed. Include all nonzero shifts,
   retaining the original if fewer than two earlier bins. If timing cannot
   change under this constraint, record that explicitly. These are diagnostic
   comparisons, with no independence or randomization assumption.

## Score and failure

Use the mean of 15 squared probability errors per spell, then average within
deployment, then equally across contributing 2019 deployments. Lower is better.
Keep a no-hit through 15 as 16. At the first invalid B depth or mask end g
before a hit, ignore later observations. Bound each paired improvement using
the same possible first hit g through 16 for both forecasts, then the worst and
best weighted sums. Show complete cases, omissions of each group and spell,
and a sensitivity retaining A ages ≤30 s. Also remove overlapping 15-minute
forecast windows greedily in decision order within each deployment.

Require at least eight transfer spells across two groups with ≥4 nonzero
A scores including ≥2 on 241. Otherwise the forecast test is inconclusive.
Keep the update only if worst-case improvement over (3) is ≥.002 overall
and positive on 241, it beats (1), (2), reversal and full rotation overall,
and gain against (3) stays positive after each deployment and spell omission.
A failed threshold retires this fixed update at adequate support. Separately
require ≥4 test spells with movable pre-last marks and lower loss than the
last-fixed rotation to argue for information beyond the latest mark.
Report any earlier sign of renewed descent in B's last minute, all misses,
and whether a positive comparison survives the two sensitivity restrictions.
No biological replication or causal interpretation from these reused dates.
