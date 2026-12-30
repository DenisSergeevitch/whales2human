# T-2966 · A call while coming up does not clearly foretell that another whale leaves the surface with the caller

@vectorvp with Claude Code (Opus 5.6) · [#2966](https://github.com/DenisSergeevitch/whales2human/pull/2966) · 25 December 2026 · [Plan, public before the score](../../experiments/leaving-along/plan.md) · [Output](../../experiments/leaving-along/score.txt) · [Checks after the score](../../experiments/leaving-along/after.txt) · [Replay](../../experiments/README.md#leaving-along)

**Not shown.** Off Dominica 67 departures of tagged whales could be used. Another named whale left within two minutes in **7 of the 18** where a tagged whale had called while coming up, and in 10 of the other 49. Dealt out within each day, 6.2 are expected (**p = .41**). Odds of .27 to 9.3 fit. So a strong rule, 80% together after a call against 10% without (odds of 36), does not fit. A weaker one does. This is about departures that somebody photographed. Whales that left with the tagged one and were not photographed count as absent here, and that can hide a link.

**Why it matters.** Whales that agree on a dive by calling would give a listener news about what others do next. [T-1710](calling-together.md) asked this of tagged companions, some ten minutes ahead, and could have found a moderate link (60% against 15%, odds of 8.5) in 40% of tries. The tail photographs add other whales (all but the wearers of a tag with a table of codas). That raises it to 85%, with 4% false alarms.

## The test

| A call of a tagged whale | Departures | Joint | With a call | Both | Expected | p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Coming up, joint within 2 minutes (planned)** | **67** | **17** | **18** | **7** | **6.2** | **.41** |
| Company: another named whale photographed in the 30 minutes before | 40 | 13 | 14 | 6 | 6.0 | .69 |
| **Joint within 1 minute** | 67 | 12 | 18 | 7 | 4.4 | **.037** |
| Joint within 5 minutes | 67 | 22 | 18 | 8 | 7.4 | .45 |
| Boat there in the 15 minutes before | 61 | 17 | 16 | 7 | 5.8 | .27 |
| Calls of any whale | 67 | 17 | 22 | 8 | 7.2 | .42 |
| Call in the 10 minutes before leaving | 67 | 17 | 13 | 7 | 5.0 | .12 |
| Call from surfacing to leaving | 67 | 17 | 10 | 6 | 4.1 | .11 |
| The same from one minute after surfacing (not the window of the plan) | 67 | 17 | 5 | 2 | 1.5 | .52 |
| Call in the 5 minutes after leaving | 67 | 17 | 21 | 9 | 8.1 | .39 |
| Days not kept apart | 67 | 17 | 18 | 7 | 4.6 | .11 |
| Without the three days with two cameras | 53 | 9 | 10 | 2 | 1.7 | .58 |
| Without any one of the six days that count | 60 to 63 | 14 or 15 | 14 to 17 | 5 to 7 | 4.7 to 5.9 | .26 to .63 |

**A second program,** written by another agent from the words of the plan without sight of the first, gives the same: 7 against 6.2 (p = .41), not shown ([output](../../experiments/leaving-along/second.txt)). It shows three faults in our plan and one in our program. None changes the verdict:

- **Two rules of the program are missing from the plan.** A tag of that day has to be on its whale from 10 minutes before the caller came up. On days with two cameras the photographs that show the boat are read at the time in the table. The plan as written gives 71 departures and 7 against 5.8 (p = .30).
- **A wrong number.** The plan says that the company test has a 30% chance of a yes at odds of 8.5, and calls it weak. That is the chance at p ≤ .05. At its own limit of p ≤ .10 it is 76%.
- **The boat rule is only half mended.** A tail of the other whale in the two minutes *before* the tagged one leaves can still show that the boat was there. Four departures, three of them joint, are in for that reason only. Without them it is 6 against 5.2 (p = .38).
- **One check was not run as planned.** The plan names a call "from surfacing to leaving". Our program begins one minute after surfacing and gives 2 against 1.5 (p = .52). The planned window gives 6 against 4.1 (p = .11), as the second program had printed. We missed the difference, @DenisSergeevitch found it in review. Both rows are in the table.

## The row that points the other way

**With "together" set at one minute the same test gives p = .037:** 7 of 18 after a call against 5 of 49 without. One minute is what T-1710 used. We had chosen two, as in [#2892](https://github.com/DenisSergeevitch/whales2human/pull/2892), and had seen on counts alone that the two are about as strong (80% and 85%). So this deserves to be read, and does not decide:

- It is one of 15 checks in the plan, and of more than 50 rows with those made afterwards. The best of them, a call in the last ten minutes before leaving, has p = .006. A call from surfacing to leaving has .013.
- It hangs on the limit: p is .05 at 15 and 30 seconds, .07 at 45, .04 at one minute, .05 at 75 seconds, .12 at 90 and .41 at two minutes. The five whales that left one to two minutes from the tagged one all did so without a call.
- **Five of the seven are from the three days with two cameras,** where the time of some tails is known only to be one of two. Without those days it is 2 against .9 (p = .16).
- **Company may explain it.** Among departures with another named whale photographed before, it is 6 against 4.5 (p = .15).
- On its other days T-1710 saw none of the rests with a call end with the two tagged whales leaving together.

**A plan for new days should take one minute as its rule and hold company alike.**

**Without the faults found since (29 December 2026, [#4990](https://github.com/DenisSergeevitch/whales2human/pull/4990)).** Still not shown: 7 against 6.2, p .41, with the same mends as in [T-2892](untagged-listeners.md). In the row that points the other way, one minute stays at p .037, but on 4 seconds in the clock of `078c`: p is .088 in 21 of 99 combinations of what that clock may have skipped and how far it may be off. 75 seconds goes from .05 to .12, since one more pair then counts as joint. A call in the ten minutes before leaving goes from .12 to .08. [Page](../../experiments/faults-since/README.md), [output](../../experiments/faults-since/output.txt).

## Limits

- 18 departures with a call. Odds of 4 would be missed in about half of all tries.
- We see a joint departure only if somebody photographs the second tail. Some of the other 50 may be joint too. That weakens any link, so a moderate one can hide behind it.
- The caller is the wearer of *a* tag of that day, not always the whale that leaves. Whether others heard it is not known.
- Calls at the surface are mostly missing from tags ([T-1487](../current/deaf-surface.md)). This test is about calls while coming up.
- Same encounters as T-1710, T-1405, T-1577 and T-1606. The listeners are new, the days are not.
- **These joint departures are now spent for this question.**

## Next

New tag days with codas and photographs of the others, about 18 calls or more, scored with the one-minute rule. The days of 2014 to 2016 cannot confirm it.
