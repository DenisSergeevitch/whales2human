# Decision record

1. [Plan](https://github.com/maximlafe/whales2human/commit/065eec845035db2ad2eccebc721657382fce377d)
   recorded locally at `5e9d669` on `13862c7`, after reviewing prior
   work and verifying both inputs, before scoring. No unexamined encounters.
   [PR #1295](https://github.com/DenisSergeevitch/whales2human/pull/1295)
   was opened after the analysis, when the fork became available. GitHub
   assigned new commit IDs. The first five published trees match the local
   versions, including the complete plan tree `4dfb56bdad3ee09fa694ee0e3040bfbfe27e4db8`.
2. [First scorer](https://github.com/maximlafe/whales2human/commit/cff88ab7e573a52ad50bd25df13ad73ef3a3fd51)
   (local `45a79e1`). No changes to the rule. Of 2,871 common
   minutes, 2,332 had a stable flag. C loss .460379 fell to .459561.
   Saving .000817 fell short of .001 and was −.000040 without 259.
   All 81 clock settings improved on C, none met the minimum.
   [Independent check](check.py) agreed on all 8,613 rows. Retire this
   rule. No further tuning on these outcomes.
3. **Descriptive check planned after seeing the results.** The earlier
   comparison used B's last complete minute before the nominal A minute.
   A second candidate can start earlier. For each B target, go back to
   the last complete B minute ending by the earliest possible start of
   *either* candidate under any offset in the range. Use the earlier
   candidate's nominal start minus 15 s as a conservative bound, even if
   that combination would never be selected. Retain the same cases and
   frozen forecasts. Tabulate B before and after by pair and stable flag,
   including both directions. Check if the pooled difference in activity
   was already present before either candidate. This is a measurement
   check, with no new hypothesis, threshold or change in verdict.
4. B was already more active by 14.24 percentage points before either
   possible minute, compared with 13.70 in the target. Each pair kept
   its own contrast sign. All 27 original columns of all 8,613 records
   were unchanged by adding this earlier observation and simplifying
   the future-mark check. To show the cost of the gate, also summarize
   the existing unconditional comparator across the same 81 clocks.
   This extra summary is descriptive and cannot rescue a failed rule.
5. With no agreement requirement the same one-step adjustment gained
   .000165 to .001901 over C. Both versions improved on C in all 81
   settings. Requiring agreement beat the unconditional version in
   27/81. This comparison shares C's history throughout, unlike the
   separately adapting models in [#1230](../../theories/current/buzz-history.md).

## Checking the bound

For one target with outcome y, baseline probability p and log odds z,
let u be X − q when the flags agree and zero otherwise. At strength b
the log saving is

```text
g(b) = y b u − log(1 + p (exp(b u) − 1))
g′(b) = u (y − logistic(z + b u))
g″(b) = −u² logistic(z + b u) (1 − logistic(z + b u)).
```

Averaging with nonnegative weights preserves concavity. Bisect on
the slope of the equal-pair mean, then take the larger endpoint of
its tangent line over [0, log(3)]. The tangent dominates the curve
even if the maximizer is on the boundary. The minimum over settings
of these per-setting upper bounds limits the gain one coefficient can
guarantee over all settings. It need not equal the attainable gain.

| Omit | Reported-clock upper bound | Upper bound on guaranteed saving |
| --- | ---: | ---: |
| None | .000822944 | .000712067 |
| 241 | .000403065 | .000353609 |
| 244/245 | .003002942 | .002795380 |
| 255 | .000816306 | .000686308 |
| 259 | .000215305 | .000143046 |

Numbers rounded upward. A second Codex worker independently joined
from A to B with [T-1230's alternative reader](../buzz-history/check.py)
and marginalized the five full prefix likelihoods. Both methods share
the R parser and logistic regression solver. The checker enumerated
301 relative offsets in tenths of seconds for each target, recomputed
the flags, probabilities and losses, and compared the full CSV.
It also scanned 4,097 strengths using the first expression above.
Since |g″| ≤ 1/4, linear interpolation misses the maximum by at most
(log(3)/4096)² / 32, below 2.25 × 10⁻⁹. All ten tangent estimates
lay in the corresponding grid intervals. This checks computation on
the same records, with no independent biological replication.
