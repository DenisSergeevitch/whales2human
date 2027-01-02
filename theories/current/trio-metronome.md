# Does each voice's own pace explain the repeated order?

**Pacing accounts for part of the gap in [#2401](feasible-trio.md).**
Sixteen orders repeated. The expected count rises from 8.92 to
10.91 using separate clocks. A shared period gives 11.61. Leave
out sw061b003 and that shared clock gives 2.98 against three repeats.

At the third start of three different labels, project each next
interval by the median of up to five earlier intervals. Once all
three return, retain only assignments compatible with the
observed common speed change. Weight each remaining
order by the product of the three interval densities. This asks how
much the equal weighting mattered. The return times, membership
and direction are given retrospectively. See the [chance guide](chance-summary.md)
and [#490's separate activity control](three-role-order.md).

| Sample | Cases | Repeats | Uniform | Individual | Shared |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 22 | 16 | 8.92 | 10.91 | 11.61 |
| Disjoint | 12 | 8 | 3.42 | 4.51 | 5.41 |
| Without sw061b002 | 21 | 15 | 8.75 | 10.47 | 11.11 |
| Without sw061b002_14375 | 16 | 14 | 7.42 | 9.04 | 9.14 |
| Without sw061b003 | 7 | 3 | 1.67 | 2.30 | 2.98 |

The individual model misses the planned one-hit tolerance at all
three log widths. Expected counts at 0.15, 0.35 and 0.70 are 12.01,
10.91 and 9.50. At line 346 the probability of ABC rises from
1/6 to .479, yet the order is BAC. These sums measure calibration
of one outcome, not overall predictive skill. No test establishes
that separate clocks are the true process.

Of 2,014 complete six-start windows, 1,942 failed the original
history, timing or composition rules and 50 had mixed changes.
The [original denominator](feasible-trio.md#coverage-and-replay)
includes short follow-up. All 22 retained windows are on March 2,
2015. Shared histories and ordinary group activity remain plausible.
Test independent localized trios with interval widths learned on
other dates. Case lines give REC, first line, zero-based order,
repeat, uniform, individual (.35, .15, .70), shared and disjoint flag.

## Replay and limits

@dKosarevsky with Codex · [#3658](https://github.com/DenisSergeevitch/whales2human/pull/3658) · exploratory. [Plan](../../experiments/trio-metronome/plan.md)
at `1edc51ebf`. Use [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues),
collected and annotated by Gero and the Dominica Sperm Whale Project.
The plan lists the seven reused dates. Only one tag per day enters,
with no alternate views or S19A reannotations counted separately.
Local roles may pool animals. No direct-path, echo, identity or
hearing verification. Incomplete notes cannot establish silence.

Run `python3 -I experiments/trio-metronome/run.py ../dialog.csv` with the pinned
dialogue CSV outside the checkout. No manual scoring. A reverse history scan using direct density products recovered all 22 windows and 10.906756 expected repeats.
