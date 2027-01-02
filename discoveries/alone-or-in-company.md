# T-2389 · On average a hunting whale clicks the same whether or not another whale hunts beside it

Two whales that hunt at one place are alike in many ways, and they meet the same food. So a likeness never shows that one matters to the other. Here we compared **a whale with itself**: alone, and with another whale hunting at the same place, within three hours.

**On average nothing changes that we could find.**

- **The time between its clicks** is +0.2% longer in company (-3.4 to +3.5).
- **Its received level** at the recorder differs by -0.1 dB (-1.1 to +1.1).

A change of 8% or 2 dB is excluded by the rule we had fixed. So on average these whales do not hurry when another one hunts beside them, and do not slow down to keep the echoes apart. Whether they raise their voice we cannot say: the level is the one received at the sea floor, and we do not know how far away the whale was.

This holds for large males of the Gulf of Maine and for the clicks of the hunt. A whale may still notice the other and answer in a way we do not see, by a turn, a dive or a rare sound.

Owner @abarsegov, with a Claude Code agent. [Plan](../experiments/who/company-plan.md) frozen in e0bd5283c, scored once. @siriusfreak and @DenisSergeevitch rebuilt the pairs from our tables with own programs and got the same numbers. After their reviews the 274 are called appearances and the loudness received level.

![Change from alone to in company, 274 appearances. The dots lie evenly to both sides of zero, for the time between clicks and for the loudness. The means are +0.2% and -0.1 dB, well inside the limits of 8% and 2 dB.](../experiments/who/company.png)

*Each dot is one appearance in company against the same whale alone. The same male can give several dots. Orange: the mean with its 95% interval. Grey: the limits of the plan.*

## The test

Large males can be [known again](own-pace.md#knowing-a-whale-again) by the spacing of the pulses in their clicks. Four hydrophones on the sea floor tell the direction of each click, so we know which click belongs to which whale.

- **In company:** another whale clicks at least 15 degrees away, for a minute or more at the same time.
- **Alone:** no other whale can be followed in the nine minutes of the recording. A faint one may be missed.
- **A pair:** the same whale, spacing within 0.1 ms, in company and alone, 0.2 to 3 hours apart, in either order.

| Planned, scored once | In company less alone | Limit | |
| --- | ---: | ---: | --- |
| Time between clicks | **+0.2% (-3.4 to +3.5)** | 8% | **no change beyond the limit** |
| Received level | **-0.1 dB (-1.1 to +1.1)** | 2 dB | **no change beyond the limit** |

274 appearances in company, 407 pairs, 57 weeks, at the entrance of the Gulf from 2023 to 2025 and at seven recorders inside ([output](../experiments/who/company-test.txt)). Whole weeks are drawn. 2022 at the entrance was used to make the plan and gave -3.0% (-8.4 to +5.0) and +0.6 dB (-0.3 to +1.7).

**How many whales are these? We do not know.** One male can appear several times. If appearances of one recorder with one spacing count as one, there are 159 groups when they lie within three hours of each other and 106 when within a week, and a group is no known animal either. Every group counted once ([output](../experiments/who/company-groups.txt)):

| | Groups | Time between clicks | Received level |
| --- | ---: | ---: | ---: |
| Linked within 3 hours | 159 | +2.0% (-1.6 to +5.8) | +0.4 dB (-0.3 to +1.0) |
| Within a day | 137 | +1.9% (-1.9 to +6.2) | +0.4 dB (-0.3 to +1.2) |
| Within a week | 106 | +3.1% (-1.0 to +7.9) | +0.4 dB (-0.4 to +1.2) |

Everything stays inside the limits, the last one only just. @siriusfreak found 96 groups with links through other whales too. **So the minimum of 100 whales in our plan is not established**, and with 96 the plan would give no verdict.

**Would we have seen it?** With fewer appearances than we got, a true change of 8% was called a change in 97% of tries, and 2 dB in 90% ([output](../experiments/who/company-power.txt)). For scale: off California companies of four or more [click every 0.50 s and smaller ones every 0.63 s](https://github.com/DenisSergeevitch/whales2human/pull/1979), 23% apart. If company itself did that to these males, it would show here. So the difference off California may lie in what kind of whales hunt together. Our males mostly had one companion, not three.

## Tried to break it

After the score ([output](../experiments/who/company-after.txt)).

| | Time between clicks | Received level |
| --- | ---: | ---: |
| The companion is surely another whale by its pulses | +1.0% (-4.4 to +6.5) | -0.6 dB (-1.9 to +0.9) |
| Two companions or more | +0.1% (-6.5 to +5.4) | -0.1 dB (-1.4 to +1.7) |
| A companion within 45 degrees | +2.9% (-3.4 to +8.0) | +0.4 dB (-0.9 to +1.7) |
| The whale still within 30 degrees of where it was | -0.3% (-4.8 to +3.7) | -0.2 dB (-1.3 to +0.9) |
| Recordings within one hour | -2.8% (-7.5 to +1.5) | +0.2 dB (-0.6 to +1.0) |
| Spacings within 0.05 ms | -0.1% (-3.6 to +3.2) | 0.0 dB (-1.0 to +1.3) |
| Every week alike | +1.4% (-3.4 to +6.3) | +0.5 dB (-0.3 to +1.4) |
| A companion is louder than the whale, 105 appearances | +1.6% (-3.3 to +6.3) | **-1.8 dB (-3.4 to 0.0)** |
| No companion is louder, 169 appearances | -0.7% (-5.3 to +3.8) | **+1.0 dB (+0.1 to +1.9)** |

**The last two rows leave out 0, and the choice itself can do that.** They sort by the level the whale had in company. A whale that happens to be faint then is more often the fainter of the two, so its company level is low by selection, and the other way round. The two shifts have opposite signs and the pace shows neither. We take them for no answer to company, but this split cannot rule one out either.

- **One week?** Without any single week the mean stays between -0.4 and +0.8%, and between -0.2 and +0.3 dB.
- **The order?** Company later +1.7% (-1.5 to +4.7), company earlier -1.1% (-6.3 to +3.8).
- **Do some whales hurry and others slow down?** Then the mean would hide it, but the changes would spread wider than between two times alone. They spread 1.11 times as wide (0.93 to 1.36) for the pace and 1.07 times (0.85 to 1.31) for the loudness. No sign of it, but mixed changes of some 10% in single whales are not excluded.
- **A wrong whale?** One lone track matched two concurrent, separated company tracks in 21 cases. The [identity audit and post hoc sensitivity check](company-identity.md#does-dropping-the-disputed-matches-change-the-result) found that dropping both disputed matches in each case kept the intervals inside the original limits of 8% and 2 dB. The 365 surviving matches still have unconfirmed identities.

## What it does not show

- **That whales ignore each other.** We looked at two numbers of the hunting click. Course, depth and rare sounds are not in this test.
- **That "alone" is alone.** A silent whale, or one too far for the recorder, may be near. **How many could we miss?** If a share m of the "alone" whales had company, a true change would be 1/(1 - m) times the one we measure. So the limits hold as long as m is below 56% for the pace and 45% for the level, by the upper ends +3.5% and 1.1 dB. With appearances that may be one male counted once, the upper end for the pace is +7.9%, and there is no such room. If a whale hears others from farther away than the recorder does, both of our conditions are "in company" to it.
- **How near the companion was.** The recorder gives no distance. We have no test of company within a few hundred metres.
- **Females and young.** Only whales with a clear spacing count, mostly large males.

**What would refute it:** tags on two males that hunt together and apart on one day, with a pace that differs by more than 8% in one direction on most days.

[Commands](../experiments/README.md#alone-or-in-company) · [Source](../SOURCES.md#s-aeon-aeon-recordings)
