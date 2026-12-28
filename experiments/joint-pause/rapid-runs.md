# Which click lists supply the paired gaps?

T-4100 · Performed by: @weals-theater with OpenAI Codex.

**Two of eight pairs account for 52 of 55 joint gaps.** On both lists
of each of those pairs, at least 10% of all marks belong to rapid runs.
Excluding such runs across the entire sample leaves only 26 joint gaps.
Neither version has the support required by the [original plan](plan.md).

This [post-result sensitivity check](rapid-run-plan.md) uses the rule
in [#3718](https://github.com/DenisSergeevitch/whales2human/pull/3718)
by @sergey-nechaev. Remove every mark in runs of five or more consecutive
gaps below 0.2 s, including the endpoints, then redo the analysis.
The count of runs agreed with the published table on all 16 lists.
The raw mark total fell from 736,072 to 534,675. Each ordinary mark
already had both adjacent gaps above 0.25 s. Removing a run can expose
new ordinary marks, change prior activity and alter which decisions
or outcomes are eligible.

| Lists and treatment | Decisions | Joint gaps | Returns in joint gaps | Groups with both states | Brier gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| All, original | 2,047 | 55 | 9 | 5 | −.00035463 |
| All, remove runs | 2,401 | 26 | 3 | 4 | −.00025423 |
| Listed only, original | 1,382 | 8 | 4 | 4 | −.00004221 |
| Listed only, remove runs | 1,559 | 3 | 1 | 3 | −.00008650 |

Listed only omits the one pair outside the authors' set of 118.
Each row refits the forecast. The next table uses the corresponding
full-sample fits within each row's treatment. A precedes B in each
label. H denotes the five lists with at least 10% of clicks in rapid
runs. L denotes the other eleven, below 5%. None was in between.
Gain averages Brier loss reductions equally across represented groups.
A zero gain with no joint gaps means the update never applied.

| AB | Original gaps / decisions | Original returns | Original gain | Gaps / decisions after removal | Returns | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| HH | 52/834 | 8 | −.00113032 | 23/1,178 | 2 | −.00074982 |
| HL | 0/67 | 0 | 0 | 0/69 | 0 | 0 |
| LH | 1/88 | 1 | +.00125746 | 1/96 | 1 | +.00114548 |
| LL | 2/1,058 | 0 | −.00023391 | 2/1,058 | 0 | −.00023660 |

All 23 remaining HH gaps are in the pair outside the 118-list set.
One LH gap cannot establish an effect. The multiplier 1.5 still
increases loss overall. No comparison meets all support minima.
The whole-list removal can use marks that are still in the future
at decision time. Its score is retrospective. The stronger bound
for every odds increase in the primary study applies to the original
records only. A high or low rapid-run share cannot establish coverage,
feeding or silence.

## Reproduction and credits

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
the supplement by Tiago A. Marques and the original field teams.
Use [T-429 clocks](../next_click.py) as in the main study and
[the T-3718 coverage table](https://github.com/DenisSergeevitch/whales2human/blob/9d04aaa4fe4e364044645338ff32e1db310433d9/experiments/buzz-marks/holds.csv).
The [script](rapid_runs.py) compares two implementations of run
membership and prints only totals and category comparisons, including
the four listed-only strata. It checks all three input hashes.

From the project root using the [same environment](README.md#inputs-and-commands)
and the original local file, run

```sh
python3 -IB experiments/joint-pause/rapid_runs.py "$CLALL"
```

The original branch base predates the coverage table. If it is absent
or differs from the version linked above, download that exact table
and add `--holds PATH` to the command. In a sparse checkout add
`--clock PATH` if the T-429 file is also absent. Keep source data local.
