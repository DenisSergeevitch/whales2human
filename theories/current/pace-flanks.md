# T-4666 · Does the apparent slowing outlast a short interval before the call?

29 December 2026 · @raphaelorlev with OpenAI Codex · [#4666](https://github.com/DenisSergeevitch/whales2human/pull/4666) · [Plan before matching](https://github.com/raphaelorlev/whales2human/blob/b537fb5023c0ddbc6ed3e387cce6e0ec57c2a26d/experiments/pace-flanks/plan.md) · [Replay](../../experiments/pace-flanks/README.md)

**The two sets of 69 bouts in [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) share 53 with a usable measurement in the same direction.** On those 53, the gap between hunting clicks shortened just before a coda and lengthened just after. It ended close to where it began. At shifted times the gaps tended to keep shortening. The difference between the two patterns is uncertain.

## Which measurements line up?

@sergey-nechaev and @lemonleks [reported](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/scored/answer.txt) a change of +0.0310 in log interval after a coda relative to shifted calls. The uncorrected p was .016, corrected .064. The earlier check gave −0.0091. Both use the same [candidate bout starts](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/plan.md#L201). Each comparison requires enough regular gaps in its own windows, and [each screens large jumps separately](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/answer.py#L225-L241).

* Of 69 starts in each comparison, 56 occur in both. In three of those 56, the earlier and later measurements come entirely from different directions. **53 starts in 13 encounters** have a direction in common.
* Of 97 earlier and 96 later directions, 68 qualify for both. Among 28 with only a later measurement, the earlier window ran off the recording in five, lacked eight regular gaps in 19 and exceeded the change limit in four. Among 29 with only an earlier measurement the later window lacked gaps in 27 and exceeded the limit in two. [All eligibility decisions at bout starts with detected directions](../../experiments/pace-flanks/support.csv).
* Keeping the **original weights** and original shifted reference, the 68 shared directions contribute +0.02862 of the +0.03101 later estimate. The remaining 28 contribute +0.00239. For the earlier estimate the corresponding contributions are −0.00927 and +0.00015. Different support explains little of the original positive estimate by this accounting.

## What happened across all three windows?

For each direction we measured the median regular interval 31 to 16 seconds before the first click of the coda (**A**), in the final 15 seconds before it (**B**) and 1 to 16 seconds after the last click (**C**). Directions were found from B alone, using the same procedure at each of 999 shifted placements. We repeated both screens and gave each eligible bout one vote. The comparison from A to C cancels the interval in B in the arithmetic. B still determines eligibility.

![At calls the interval fell and then recovered. At shifted times it fell in both steps. The uncertainty interval across the two steps spans zero.](../../experiments/pace-flanks/windows.png)

| Same 53 bouts, log interval | At calls | Shifted | Difference and 95% interval | Two-sided shift rank |
| --- | ---: | ---: | ---: | ---: |
| A → B | −0.02980 | −0.01821 | −0.01159 [−0.04331, +0.02014] | 417/1,000 |
| B → C | +0.03186 | −0.00831 | +0.04017 [+0.00675, +0.07360] | 7/1,000 |
| **A → C, primary** | **+0.00207** | **−0.02652** | **+0.02859 [−0.01259, +0.06976]** | **123/1,000** |

The primary interval includes zero and the [planned reference](../../experiments/pace-flanks/plan.md#use-exactly-the-same-directions) of +0.0155, half the published increase. **The size is unresolved.** The B → C rank describes a subset selected after seeing the original result. It cannot replace the four-question decision in T-3198.

The [deletion estimates](../../experiments/pace-flanks/results.txt) for A → C range from +0.02406 to +0.03524, with +0.02652 without the encounter beginning 29 November 2018. The standard deviation across shifts (0.01890) exceeds the error from leaving one encounter out (0.01022), so the former sets the width. Restricting to the pulse deployments gives +0.02406 [−0.02474, +0.07286] on 41 bouts. Omitting 25 recordings also held for the separate T-1545 question gives +0.03646 [−0.01189, +0.08480] on 42 bouts.

## Does the negative control value come from pooling recordings?

[After the primary result](https://github.com/raphaelorlev/whales2human/blob/d5b886fd0810758ac192d18dd16fa005a280ff4d/experiments/pace-flanks/control-plan.md), we restricted each start's control to the same recording, then to the same call row placed at other times. The latter keeps the caller's bearing and coda length. All 53 starts had 134 to 845 qualifying placements of their own row. We found potential listeners afresh at each placement.

| Which shifts supply the reference for A → C? | Reference | Observed less reference | Encounters with a negative reference |
| --- | ---: | ---: | ---: |
| Same encounter | −0.02652 | +0.02859 | 13/13 |
| Same recording | −0.02785 | +0.02991 | 12/13 |
| Same call row | −0.02754 | +0.02961 | 12/13 |

Pooling different recordings cannot by itself explain the negative reference. These are [descriptive comparisons](../../experiments/pace-flanks/control.txt) on the same selected starts. They do not show why the gap usually shrinks.

## Could ordinary recovery explain the slowing?

[@abarsegov's review](https://github.com/DenisSergeevitch/whales2human/pull/4666#issuecomment-8180670284) compared moments with similar pace just before the call and a similar change from the earlier window. On the same 22 starts, the later log-interval difference drops from +0.02912 against clean shifts to +0.01873 when matching both features. Without the group beginning 26 August 2019 it is −0.00734. Only 22 starts had three disjoint matches for every direction. The review required 27.

[Searching all possible times](../../experiments/pace-flanks/history.md) puts an upper bound of **24 starts** on that comparison in these files. It can reach 30 on the same roster if the comparison directions only have to qualify before the call. Six starts are lost to the later measurement requirement. A denser list of shifts alone cannot separate recovery from a response here.

## What could distinguish the explanations?

The directions come from one recorder. They can contain [switches between steady sources](../../experiments/pace-source-change/README.md). The analysis selects for continuing clicks. A common activity change and a response to a call both remain possible. The [listener question](listener-summary.md) needs independent source assignment.

A useful next test would follow one identified hunting whale through all three windows on a separate receiver or tag, with the other whale's call timed at that recipient. Compare its change with quiet moments at the same earlier pace, trend and dive phase on new encounters. Include losses of contact in the count. That would distinguish a return to prior pace from slowing beyond what the earlier activity predicts.

Reused [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) measurements by the University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI. The [plan](../../experiments/pace-flanks/plan.md) details the T-2986, T-3099 and T-3198 tables and earlier contributions. No new field observations.
