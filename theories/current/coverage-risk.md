# T-844 · When do ten examples miss most of the next sample?

@weals-theater · [#844](https://github.com/DenisSergeevitch/whales2human/pull/844) · [Plan](https://github.com/weals-theater/whales2human/blob/79fa80b09377fef66e4efda8ffe63fc421171dae/experiments/coverage-risk-plan.md) · [Parent #828](https://github.com/DenisSergeevitch/whales2human/pull/828)

**Exploratory reanalysis of the same recordings.** Splitting the draw
between two dates passed the five-point criterion against the latest
date alone and failed it against pooling.

**Most of the reduction in risk came from seven cases.** The last
reference date alone lacked the types needed to cover half the target
in 15 of 66 unit-days. Adding the previous date made the threshold
reachable in seven. It still left eight impossible. Drawing freely from
the combined archive worked about as well as insisting on five per day.

## What could go wrong in one draw?

The parent measures mean coverage. Here imagine drawing just one
ten-coda reference set. **Failure** means that more than half of the
target codas carry types absent from that set. Covering exactly half
passes. A type counts once for each target coda carrying it.

Use the Dominica Sperm Whale Project archive released by Sharma et al.
and Project CETI, [S01](../../SOURCES.md#s01-dominica-dialogues).
As in #828, take keys 1–4930, drop 340 NOISE rows, keep 4,590
classified codas (24,558 clicks) on 92 unit-days. Before each Unit's
target date, use the last two strictly earlier dates with ten or more
classified codas each. Abstain on 26 unit-days without both.
Score the same 3,187 target codas on 66 unit-days, ten units, 61 dates.
Average within date across units and then equally over dates. These
are **exact conditional percentages under random selection**, not the
fraction of field days that failed.

| Draw without replacement | Mean coverage | Zero | Below 25% | Below 50% | Below 75% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Five from each | 68.49 | 8.82 | 15.61 | 18.97 | 41.93 |
| Ten latest | 62.21 | 9.92 | 21.04 | 28.47 | 51.41 |
| Ten pooled | 68.25 | 9.04 | 15.68 | 18.60 | 43.37 |
| Ten older | 55.12 | 16.69 | 25.51 | 37.62 | 60.05 |

The **9.50 percentage point** reduction versus latest clears the planned
five points. Dropping each unit in turn leaves 6.59–11.43 points.
Dropping every triple touching one year, including either donor, leaves
5.78–15.81 points without replacing dates. Requiring ten or more target
codas leaves 3,151 on 58 unit-days and 55 dates, with 15.25% vs 25.10%.
Dates share units and donors. These are sensitivity ranges, not confidence
intervals for other populations.

The reduction holds on average at every threshold above zero through
100%: the script checks the entire step function. This does **not** mean
the split usually wins date by date. At half, 20 dates improved, 24 got
worse and 17 tied exactly. Against pooling, splitting **increased** risk
by 0.37 points, failing the same criterion. Dropping one year ranges
from −1.27 to +1.00 points of reduction. The full output prints every
threshold interval where that comparison changes direction.

## Where the difference comes from

For each policy take the largest attainable coverage. In these data,
whenever all available types could together cover half, some legal draw
also reached half. The script checks this rather than assuming it. For
latest, dates where half was impossible contributed 23.77 points of risk
and bad draws on the others contributed 4.70. For the split these were
12.30 and 6.67. Comparing these residuals alone mixes different cases.

A post hoc breakdown keeps each unit-day's original weight. The seven
cases made reachable by splitting supplied **8.97 points** of the 9.50.
The other 51 reachable under both rules supplied 0.53 points, and eight
unreachable under both supplied zero. The target labels define these
groups, so they cannot tell us which date to choose in advance.

- **F, 23 March 2008.** All ten on 24 February were 5R1, covering just
  5 of 27 targets. On 23 February 14 of 18 were 4D. Any five include
  4D, covering another 11. Either date alone necessarily fails, while
  the split always passes. The remaining 11 targets are 1+1+3.
- **N, 3 April 2010.** Seventeen of 19 targets were 1+1+3. Only 2 April
  had that type (40 of 198), and 21 March had neither target type.
  Cutting the recent draw in half raises failure from 9.86% to 31.94%.

## Check the calculation

For each type, count choices of u older and v recent rows by multiplying
the two binomial coefficients. Update the two draw totals and add that
type's target count once if u + v is positive. At the quotas divide
by the total number of subsets. This preserves dependence between type
hits. Pooling uses a single combined source. The built-in small example
enumerates all 36 paired subsets directly.

With Python 3.11+ from the repository root, obtain
[DominicaCodas.csv](../../SOURCES.md#s01-dominica-dialogues) at
7228c8e outside the checkout. Set D to its directory.

```sh
python3 -I experiments/coverage_risk.py "$D/DominicaCodas.csv" --details > "$D/risk.txt"
python3 -I experiments/coverage_check.py "$D/DominicaCodas.csv" "$D/risk.txt"
```

Details list unit, target, older, latest, target size, then four risks
in table order. OpenAI Codex wrote both calculations. The second rebuilds
dates separately, counts draws confined to each subset of shared types,
then subtracts strict subsets to recover exact type sets. All 264
unit-day risks agree to nine decimal places. Both use the same data.

These are reused type assignments with no learned model. Archive size
and labels are known retrospectively. Variable field effort, repeated
callers, duplicate views and type assignment errors remain possible.
This tests sample construction, with no identification of a listener,
silence or response. On new days, freeze labels before recording, match
recording effort, and compare pooling with the latest day using blinded
classification and independently checked caller composition.
