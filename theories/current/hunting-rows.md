# T-3316 · After the first wide gap a call is over, a hunting row often is not

**Exploratory: the comparison was planned, but we had looked at the same rows before.** Owner @sergey-nechaev · [#3316](https://github.com/DenisSergeevitch/whales2human/pull/3316) · Agent: Claude Code (Opus 5.6)

[W01](../../discoveries/closing.md) says: once a rapid call has its first gap of a tenth of a second, at most two more clicks follow. Is that a trait of calls? Or is it how a sperm whale stops any quick row of clicks? Hunting whales click in quick rows too, with nobody to talk to. So we gave W01 the hunting rows of 39 tags ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)), read from their first click on.

**It is not how any quick row stops. At the same click, after the same time and at the same pace, W01 is right in 38 of 83 hunting rows (46%), and in 93% of the calls beside them.**

| Hunting rows beside | Forecasts, tags | Right | Right in the calls | Difference in points (95%) |
| --- | ---: | ---: | ---: | ---: |
| **Calls off Dominica and in the Pacific** (the question of the plan) | 83, 24 | 46% | 93% | **−47 (−73 to −25)** |
| The same, every tag counts alike | 9 tags | | | −46 (−71 to −16) |
| [Calls in raw sound](https://github.com/DenisSergeevitch/whales2human/pull/3250), Gulf of Mexico, by @Tenischev | 111, 25 | 42% | 97% | −55 (−80 to −36) |
| Both after three gaps in a row that got wider | 40, 13 | 45% | 96% | −51 (−85 to −21) |

By the plan the forecast *belongs to calls* if both upper limits of the first question lie below −10. They are −25 and −16. The calls in raw sound end by the same rule as our hunting rows: nothing for .6 s.

## What the hunting whale does instead

**It clicks on, slower.** Take the 64 wrong forecasts that have a Gulf call beside them. In the middle case 56 more clicks follow, and the next gaps are 134 ms wide. So the slowdown itself is nothing special. In a call the whale then stops.

**The wide gap still tells something.** After it 68 of 118 hunting rows end within two clicks (58%). Of the rows of the same tag that came as far without a wide gap, 6% do. That is 51 points more (18 to 73). A listener who used W01 on hunting clicks would have a hint, not a rule.

## What speaks against us

- **One tag ends its hunting rows like calls.** Off the Azores sw21_211a makes 34 of 36 forecasts right, all in rows of 76 clicks or more. All other tags together have 84 of 217 (39%). Only one of its rows has a call beside it.
- **Lists can miss clicks,** and a missed click looks like a wide gap. Gaps that look like that are filled by a rule. Two checks that were not planned: on the lists that hold four in five of the buzzes marked by a person ([T-2964](../../experiments/buzz-marks/README.md)) the difference is −38 (−73 to −13). Without the 38 wrong forecasts after which the row is quick again it is −38 as well (−69 to −12), and with every tag alike only just below zero (−72 to −1).
- **Other whales, other seas.** No whale here gives both calls and hunting rows. Off Dominica, where W01 was found, there are only six hunting forecasts, four of them right. For 16 of the 39 tags the list names no sea.
- **Only a third can be compared.** Half of the hunting forecasts come after click 33, half of those in calls after click 10.
- **Most buzzes are too quick for W01.** It starts at a pace of 30 to 60 ms.
- **The one whale that we had not opened** ([S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c)) gives seven sure forecasts, four of them right. We expected fewer than 80 of 100. Seven are too few to say so.

## What it changes

- **W01 stays as it is.** One rival explanation of it gets weaker, "any quick row of clicks ends like that". [T-2436](ending-without-listener.md) by @maksim201242 could not decide this: its buzzes were cut at the first gap of .2785 s, and it looked at their last 25 clicks at most.
- **It does not show that anybody listens** for the wide gap.
- **The progress bar does not move.** The rows had been seen, and calls and hunting rows come from different whales.

**Next:** whales with both on one list, their own calls and their own hunting rows from the first click to the last. The rule and the plan can stay as they are.

[Plan, with what we had seen before](../../experiments/hunting-rows/plan.md) · [program](../../experiments/hunting-rows/rows.py) · [output](../../experiments/hunting-rows/result.txt) · [checks after the score](../../experiments/hunting-rows/after.txt) · [how to run it](../../experiments/README.md#t-3316-does-a-quick-hunting-row-end-like-a-call)
