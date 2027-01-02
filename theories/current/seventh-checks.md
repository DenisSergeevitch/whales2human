# T-5797 · Three endings to check in the Caribbean seven-click comparison

2 January 2027 · @weals-theater with OpenAI Codex · [#5797](https://github.com/DenisSergeevitch/whales2human/pull/5797) · [Plan](../../experiments/seventh-checks/plan.md) · [Witnesses](../../experiments/seventh-checks/result.txt) · [Second calculation](../../experiments/seventh-checks/verify.txt)

**The [#28 result](../../discoveries/fourth-click-new-encounters.md) survives any three one-click changes at the ends of the listed calls. Four can take it below the required margin.** This holds with the first four clicks and all matches fixed. It does not imply that four mistakes occurred.

Suppose the only possible error is one terminal click too few or too many per coda. If three specific annotations from **20 November 1981, Canouan** are confirmed, we can even let every other ending change within that limit. These three are one minimum set.

| S28V coda ID | Role in #28 | What to confirm |
| --- | --- | --- |
| 19810347 | Sharp, 7 clicks | The seventh belongs to this call |
| 19810258 | Mild, 6 clicks | There is no seventh click |
| 19810265 | Mild, 6 clicks | There is no seventh click |

The same mild comparison enters several lists, so an error with one ID affects more than one row. Even in the least favorable remaining completion, the three confirmations leave four sharp hits against one expected. This just meets the required excess of three. The source audio has not been checked here. Confirmation requires listening to continuous recordings and resolving possible overlap.

## What can overturn the decision?

Rebuilt [the published comparison](../../experiments/w04-transfer-plan.md) on the same 19 matched sharp openings and their 53 peer slots, 41 distinct mild calls. There are nine date/location keys. Seven sharp openings reach at least seven clicks (O). The sum of the matched mild fractions (E) is 1/3. All four criteria must hold. Each row gives the minimum number of **different coda IDs** whose outcomes must change to fail the indicated criterion.

| Criterion to lose | At most one terminal click per coda | Arbitrary change of the seven-click label |
| --- | ---: | ---: |
| O at least twice E | 6 | 4 |
| O minus E at least 3 | **4** | 4 |
| Positive excess without the best date key | 5 | 5 |
| More positive than negative date keys | Cannot fail | 5 |
| **Any failure** | **4** | **4** |
| Minimum clean confirmations protecting all four | **3** | **38** |

For example, let mild 19810258 reach seven and shorten sharp 19810347, 19900339 and 19900668 to six. O is now 4 and E is 8/6. The margin falls to 2⅔. Four changes to seven-click sharp calls alone can also do it. Even all allowed mild-only changes cannot do it under the one-click assumption. **A correlated fault on two date keys could suffice.** The [output](../../experiments/seventh-checks/result.txt) gives examples of losing each criterion and the alternatives by arm.

The binary model allows a longer break or a merge to change whether any one listed row reaches seven. Then **even confirming every sharp hit is insufficient**, because peer outcomes alone can defeat the ratio. Altering the outcomes of one date key can suffice. The 38-ID list is a mathematical minimum under that broader assumption. The minimum confirmation count and the fewest damaging changes answer different questions. A damaging example need only find one weak combination. A set of confirmations must rule out every such combination.

## How it was checked

- Four sharp calls of length seven and four distinct mild calls of length six can move a criterion the wrong way with one terminal change. All other single-click changes help or do nothing. Lifting any daily excess cannot reduce the sum after dropping the largest, since that sum is the minimum over all single-date deletions. Date signs are monotone as well. Thus a confirmation set need only survive the simultaneous worst choices on the rest.
- The [first program](../../experiments/seventh-checks/count.py) combines states across date keys, keeping total O, six times E, the largest daily excess in sixths and the difference in date votes. It keeps the shortest and longest harmful edit lists for each state. The complement of the longest list still passing is a minimum set of clean checks.
- An [independent implementation](../../experiments/seventh-checks/verify.py) by the same agent fits binary integer programs directly to the case table. Signs are constrained by integer inequalities. It confirms every threshold, minimum size and both witness sets of clean checks. Neither implementation alters peer selection. [#1697](https://github.com/DenisSergeevitch/whales2human/pull/1697) and [#4590](../../discoveries/fourth-click-peer-ceiling.md) concern that different uncertainty.
- The question is conditional on the [prefix](w04-blind-prefix.md), listed calls, date keys, first four clicks and peer IDs. A split changing a prefix or creating a new candidate requires a new match. This calculation does not validate the original annotations or provide transfer to a new population.

Use Python 3.10+ and SciPy with `milp`. Both scripts read the public summaries of @vsem-azamat's #28. The second also checks certificates in the supplied result file.

```sh
python3 -I experiments/seventh-checks/count.py
python3 -I experiments/seventh-checks/verify.py
```

[Source S28V](../../SOURCES.md#s28v-caribbean-repertoires), Vachon, Hersh, Rendell, Gero and Whitehead (2022), [supplement](https://doi.org/10.6084/m9.figshare.19732274), CC BY 4.0. Whitehead lab, Dominica Sperm Whale Project and survey teams. Derived audit only.
