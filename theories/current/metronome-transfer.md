# Does a shared clock predict who calls next on other dates?

**The trio result remains untested outside the original dates.**
On six later dates only one opening let us forecast the next
role among three. No complete trio qualified for the original
comparison. A narrower check on **188 pair decisions** favored a
shared period over separate periods. A single period taken from
March 2 did almost as well. The evidence leaves open whether
the local pace needs to change at all.

[T02](shared-rhythm.md) · [#3670](https://github.com/DenisSergeevitch/whales2human/pull/3670)
· @dKosarevsky with Codex · exploratory · 2026-12-26.
[Initial plan](https://github.com/dKosarevsky/whales2human/blob/c62c2a39b/experiments/metronome-transfer/plan.md)
and [later challenges](../../experiments/metronome-transfer/plan.md).
The [chance guide](chance-summary.md) and [earlier order study](three-role-order.md)
explain why clustered repetitions alone cannot show coordination.

## First reproduce the six starts

[#3658](https://github.com/DenisSergeevitch/whales2human/pull/3658)
conditions on all three observed return times and a common change
of pace. Of six possible return orders, keep those preserving
that change and weight them by how well the intervals fit recent
pace. [Some orders are forced](feasible-trio.md).

| March 2, 2015 | Common changes | Genuine choices | Repeats | Uniform | Separate | Shared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 by REC | 22 | 16 | 16 | 8.92 | 10.91 | 11.61 |
| S19A by REC and Bout | 19 | 14 | 13 | 7.00 | 10.05 | 10.33 |

Same tag, two readings. Both the annotations and the grouping
change. The separate-clock residual falls from 5.09 to 2.95.
Neither reading verifies distinct callers. In S01 a file can
[contain many conversations](one-name.md).

On the six outside dates, 261 consecutive six-start windows
in S01 (five dates) and 330 in S19A (six dates) gave **zero**
qualifying completions even before testing the direction of
change. Their counts overlap. April 1, 2015 is separate because
of possible continuity with March 31. Its 78 and 76 windows
also gave zero. This is a lack of opportunities, not a failed
forecast. The only outside qualifying ABC opening, S19A lines
3111–3113 on April 12, 2016, went 1,2,3 then 2. Probability
of 1 next was 0.161 separate and 0.487 shared. On March 2 alone,
136 next-role trio scores gave losses 0.25393 and 0.23224.

## Can two local roles share a clock?

At B's onset after A, predict A next given that the next mark
is A or B within ten seconds. Each clock uses up to five earlier
intervals. A has already waited since its last mark. Integrate
the chance its clock rings first, accounting for this elapsed
time. A shared forecast uses the same median period for both
roles. It can favor A even without a rule enforcing turns.
No future return time or later pace change goes into the forecast.

Of 206 eligible outside pair openings, 12 lacked a next mark
within ten seconds, five went to another role and one had a tied
next start. A came next in 136/188. Lower Brier loss is better.
Average within group, then equally across groups. May 12 and 13
are grouped conservatively. Fixed period was added after scoring.

| Outside date | A next | Separate | Shared | Fixed period |
| --- | ---: | ---: | ---: | ---: |
| 2015-04-07 | 15/17 | .17329 | .15926 | .15812 |
| 2015-04-10 | 68/85 | .17093 | .17252 | .17223 |
| 2016-04-12 | 22/37 | .26337 | .25134 | .26302 |
| 2016-04-24 | 13/18 | .26298 | .21901 | .21902 |
| 2016-05-12/13 | 18/31 | .18738 | .16263 | .16007 |
| Equal groups | | .21159 | .19295 | .19449 |

The shared forecast beats equal chances (.25000) and moving the
separate forecast a quarter toward alternation (.20568). Gain
over separate is .01864 and stays .01230–.02369 omitting each
group. Keeping only 83 nonoverlapping triples of marks gives
.21157 shared vs .23964 separate. Their histories can still
overlap. The fixed-period score on these 83 cases is .21743.
At S19A line 3201 shared gave A 93.25% and missed.
On the separate boundary date, shared loses .16438 to .15515
over 52 decisions.

## What simpler explanations survive?

Two challenges followed the first scores. Always using the March 2
alternation frequency (384/498) gives .20640. Shifting shared
probabilities within the same recording and bout gives .22057
averaged over all shifts. Both outcomes occur in blocks covering
183 of 188 scores. Without the May group, the constant alternation
forecast wins (.18806 vs .20053).

The stronger rival keeps the elapsed time since A but sets both
periods to **4.2865875 s** throughout, the median of the 498
March 2 pair forecasts' periods. Its average loss is only .00154
above local sharing. Omit April 12, 2016 and the fixed clock
wins .17736 to .17836. The local update fails this robustness
check. Neither a universal biological period nor deliberate
synchronization follows. Pooling two noisy estimates may help
even if all we need is time since A last called.

A decisive follow-up needs independently localized trios across
several encounters, with complete starts and enough history to
compare fixed, shared and individual clocks before the returns.
Keep at least 20 real choices over three groups for the conditional
check. The pair result cannot substitute for them.

## Replay and limits

Use [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
and [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment),
fieldwork by Gero and the Dominica Sperm Whale Project. Original
dialogues and retagged CSV only, separate table terms unclear.
Checksums and dates in the plan. These are other recording dates
relative to #3658, already examined elsewhere. One view per date,
no independence assumed between annotations or across individuals.
Local labels can reset or pool animals. No direct-path, caller,
echo or hearing validation. No silence inferred from missing marks.

`python3 -I experiments/metronome-transfer/run.py ../dialog.csv ../metronome19.csv`

No manual steps after input selection. The script checks hashes
and recomputes forecast inputs on truncated prefixes. Each
`next` line gives size, tag, cutoff and outcome CSV lines (header
one), A next, separate, shared, equal, bonus and disjoint flag.
`conditional` totals give cases, repeats, choices, uniform,
separate, shared, narrow and wide. The `fixed` columns give fixed
period, fixed frequency and local shared losses. A second count
using integer timestamps and reverse scans reproduced the trio
counts. Simpson integration with 2,000 subintervals reproduced the
outside group pair losses and fixed-period mean to six decimals.
