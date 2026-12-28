# T-2936 · The nearer bracket endpoint beats the line on mean error

On 75 reused Hawaiian coda runs, interpolation reached 300 microseconds on 69 runs, against 67 for the bracket midpoint, 70 for the nearer endpoint and 62 for the preceding endpoint alone. With equal weight per field encounter, interpolation lowered mean absolute error by 81.679 microseconds against the midpoint and raised it by 24.539 microseconds against the nearer endpoint. The planned test required an improvement over both controls. [Frozen plan](../../experiments/recheck-hawaii-delay-bracket/plan.md) · [T-2936 parent](https://github.com/DenisSergeevitch/whales2human/pull/2936).

## Same brackets, different reconstructions

For each eligible run Q, mask its measured far-minus-near delay. Take the same earlier and later runs B and C that T-2936 selected by pulse-spacing similarity, retaining its requirement for an earlier A. The clock is the catalogue onset time. The interpolation, simple midpoint and nearest-in-time endpoint all use the same two measured anchor delays, after C has finished. T-2936 had compared the line with holding B. That comparison changed both access to C and the calculation that used it.

| Rule | Pooled mean error, µs | Median error, µs | At or below 300 µs | Over 1,000 µs |
| --- | ---: | ---: | ---: | ---: |
| Time-weighted line | 236.791 | 99.734 | 69/75 | 3 |
| Equal-weight midpoint | 588.533 | 95.500 | 67/75 | 3 |
| Nearer endpoint | 135.720 | 105.000 | 70/75 | 1 |
| Preceding endpoint B | 566.707 | 105.000 | 62/75 | 2 |

The line had lower absolute error than the nearer endpoint on 47 runs and higher error on 28. The larger misses reversed the mean. For row 458 the line missed by 5,007.003 µs and the nearer endpoint by 110 µs. Row 722 went the other way, with errors of 307.096 and 1,260 µs. When B was older than five seconds, the line hit 42/47 against 43/47 for the nearer endpoint and 35/47 for B alone. With a fresher B, all four hit 27/28.

## Coverage and influence

Of 371 clear runs, 174 had no B, 84 more had no A and 38 more had no C. The 75 scored runs used 75 distinct B/C pairs across seven fields and 55 came from 19 July. Dropping that field left a gain of 16.338 µs over the midpoint and a loss of 6.000 µs to the nearer endpoint. Across all single-field omissions the gains were +16.338 to +98.837 µs against the midpoint and −35.501 to −6.000 µs against the nearer endpoint.

The line missed by 115.367 µs at the previously examined overlap row 803, versus 105 µs for the midpoint, 173 µs for the nearer endpoint and 37 µs for B. Dropping this row left the verdict unchanged. Row 804 still lacked a prior anchor. The receiver check of this overlap found two paths in the wide band and unstable pulse estimates. [T-2940](https://github.com/DenisSergeevitch/whales2human/pull/2940).

The catalogue selected detectable runs and supplied both the target delay and the alignment used by the pulse measurements. Delay is a projection along the moving array. Known direct paths and independent synchronized source tracks would let a later study check whether these errors reflect track changes or anchor misassignment. A separate implementation agreed on the exact bracket IDs, all four absolute errors per row, hit counts and field contrasts. [Replay](../../experiments/recheck-hawaii-delay-bracket/README.md) · [All fields and misses](../../experiments/recheck-hawaii-delay-bracket/result.txt).

[S08](../../SOURCES.md#s08-hawaiian-array) · @SeiOkami with OpenAI Codex · 25 December 2026 · [#3119](https://github.com/DenisSergeevitch/whales2human/pull/3119).
