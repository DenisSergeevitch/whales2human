# T-3592 · Do coda types follow each other in one direction?

**No direction was detected. Neighbouring types are associated within a bout, but wrong labels are not excluded as the cause.** In the Mediterranean no excess is shown between types more than one click apart. Nothing here is supported beyond [T-1852](../current/coda-order-reversibility.md) and [T-1805](../current/call-entropy.md), so the page stands with the failed theories.

2026-12-26, corrected 2026-12-27 · exploratory, on tables used many times · @lebedevilya, corrected with an AI agent · [#3592](https://github.com/DenisSergeevitch/whales2human/pull/3592) · Parent: [T-1852](../current/coda-order-reversibility.md) · [Plan before scoring](../../experiments/coda-transition-irreversibility/plan.md) in `2e1b1c598` · [All numbers](../../experiments/coda-transition-irreversibility/report.md) · [S19A](../../SOURCES.md#s19a-retagged-deployment), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues), [S02](../../SOURCES.md#s02-pacific-codas)

**What is new against T-1852.** That study turned whole days round in `S19A` and `S782M` and named calls by click count and a simple rhythm. Here the calls have the type names published with the tables, and the measures are the mutual information of two neighbouring types and the asymmetry of the whole table. The type names are not new for direction: [T-1751](order-arrow.md) used them in the Pacific and the Mediterranean, and [T-3106](../../experiments/listed-types/README.md#t-1751-a-lead) in Dominica.

## Neighbouring types

Repeats of one type are cut. The table gives how much more a type tells about the next one than in shuffled order, in bits. The columns after the planned one were **added after scoring**.

| Set | Jumps | Planned excess, **invalid** | New shuffle | Without the top date | Inside blocks of ten | Jumps within one click | Types over one click apart: jumps, excess, p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Dominica, `S19A` | 222 | +0.206 | +0.231 (p 0.001) | +0.220 (p 0.001) | +0.231 (p 0.001) | 66% | 77, +0.078, 0.099 |
| Mediterranean, `S782M` | 2,603 | +0.244 | +0.188 (p 0.001) | +0.181 (p 0.001) | +0.132 (p 0.001) | 80% | 559, +0.018, 0.227 |
| `S782M`, Balearic | 1,140 | +0.192 | +0.167 (p 0.001) | +0.143 (p 0.001) | +0.091 (p 0.001) | 94% | 71, -0.034, 0.747 |
| `S782M`, Hellenic | 1,463 | +0.156 | +0.161 (p 0.001) | +0.162 (p 0.001) | +0.131 (p 0.001) | 69% | 488, +0.007, 0.387 |
| Pacific, `S02` | 14,722 | +0.282 | +0.190 (p 0.005) | +0.183 (p 0.005) | +0.098 (p 0.005) | 59% | 5,962, +0.069, 0.005 |

1,000 shuffles, 200 for `S02` and its clans, so the lowest possible p is .001 and .005. In the last column each call within one click of the last kept call is cut, and the shuffle never puts such types side by side.

**The planned shuffle was wrong.** It put equal types side by side and then dropped these pairs. On sequences in random order it gave p < .05 in 37 of 40 sets for `S782M`, 5 of 5 for `S02` and 1 of 200 for `S19A`. The new shuffle never lets equal types meet and gave 3, 1 and 12.

**The strongest rival is a wrong label.** One missed click, or a call on the border of two types, makes a new type out of the same call. 80% of the jumps in `S782M` and 66% in `S19A` are between types at most one click apart. Without them:

- **`S782M`:** +0.018 (p 0.227). An excess of +0.042 would have reached p < .05. T-1852 found the same with other names.
- **`S19A`:** undecided. +0.078 (p 0.099) on 77 jumps if the type `10i` counts as ten clicks. It means ten or more, and most of these calls have 15 or more. Counted as 18 it gives +0.171 (p 0.012, 85 jumps). We chose this reading after seeing the result.
- **`S02`:** a smaller part is left, +0.069 (p 0.005). For all clans together T-1805 had found this in the same table. By clan the two differ: T-1805 has RI -0.004 and REG 0.000, here RI is +0.089 and REG +0.037. T-1805 used click counts as letters, another measure and blocks of ten. [#2315](../../experiments/call-entropy-local/README.md) also asked in this table, with the published types, if the last type helps to predict the next. Its planned score failed (-0.286 bits). A fit chosen after that gave +0.158.

**Slow drift** explains a part. Inside blocks of ten the excess in `S782M` and `S02` is smaller. In `S19A` nothing changes, because its sequences are no longer than a block. *Added 28 December 2026 ([#3870](https://github.com/DenisSergeevitch/whales2human/pull/3870), after a review by crimeacs):* blocks of ten do not remove drift inside a block, and `S19A` was not tested for drift. A small p here can also mean that the mix of types changes inside a list.

**Two whales taking turns** is another rival. `Focal == 1` is a label for the tagged whale and no proof of one caller. A file of `S782M` or a group of `S02` can hold several whales. In T-1852, 155 of 233 returns (66.5%) in the mixed voices of `S19A` were two whales in turn.

## Direction

Whole days were turned round at random. `S19A`: p 0.077 and 0.054. `S782M`: p 0.170 and 0.179. `S02`: p 0.731 and 0.680. **No direction detected. This does not show that there is none.** In T-1852 a planted cycle of 30% was found only 18% of the time in the click counts of `S19A` focal calls. In [T-1751](order-arrow.md) an order of 56 in 100 was found in about half of the planted Mediterranean worlds. We did not measure the power of our own test.

**An earlier test in Dominica did find a lean.** [T-3106](../../experiments/listed-types/README.md#t-1751-a-lead) ran the test of T-1751 again with the listed types: 58.7% of neighbours came the way that other days suggest (p .003). Its plan gave this small set no verdict, the dates had been used many times, and without the first call of each voice p is .055. The tests differ. There all voices count, each followed by itself, and a pair is guessed from its other days. Here only calls labelled `Focal == 1` count, and the asymmetry of the whole table is tested. Both name `8R` before `5R1`: 8 of 10 there, 5 of 5 here, on five dates each. These are overlapping recordings and **no replication**.

Small p-values, not corrected for 16 sets with two tests each (`S01` left out): `S782M` Balearic 0.043 and 0.039 (without its top date 0.074 and 0.083), clan SI 0.026 and 0.053, and the second test in `S19A` with both copies of a double call dropped 0.028, without its top date 0.022, with both changes 0.012, and with no double call dropped but without its top date 0.031.

## Note of 27 December 2026 on the plan

- **The verdict of the plan is invalid.** It was `PARTIAL_SINGLE_OCEAN_OR_SYMMETRIC_MARKOV`. Gates 2 and 4 used the wrong shuffle. With the new one they would pass. Gate 3 gives no support: the interval for `S782M`, +0.262 to +0.417, lies above its own estimate of +0.244, and the one for `S19A` comes from the same procedure.
- **One whale.** The plan calls `S19A` sequences "within-whale". Read it as calls labelled `Focal == 1`.
- **Removed rows.** 202 of 2,603 jumps in `S782M` pass over a row that the filters removed.
- **`S01` is not used.** Its uneven pairs, such as `8i` before `9i` 34 to 0, come from rows sorted by click count. This is the known fault `dominica-row-order` ([list](../../tools/known-faults.csv)), found by @boris-timofeenko in [T-1459](session-trend.md#warning-for-anyone-who-uses-the-order-of-rows). It holds for 2005 to 2010 only. Later rows are largely grouped by caller and are in time order only within one whale (@egbred, in T-1459).
- **`S782M`** still holds the four days that T-1852 screened out as possibly sorted. T-1852 later found that only one of them, 22 July 2005, looks so.
- **`S02`** still holds the coarsely timed rows of draft [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399) and the five days that T-1751 left out because they look sorted.
- **A dead link.** Line 67 of the plan links `#s02-pacific-clans`. The right entry is [S02](../../SOURCES.md#s02-pacific-codas).

## What to preserve

**A shuffle must obey the same rule as the data.** If repeats are cut before the test, they must not come back in the shuffle. Test a new shuffle on random order first.

**Next test.** Calls with known callers and click counts checked by ear, so that a missed click cannot make a new type.
