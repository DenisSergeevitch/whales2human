# T-1730 · Do whales sound more like a neighbouring clan just after it was near than just before?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · [#1730](https://github.com/DenisSergeevitch/whales2human/pull/1730) · 22 December 2026 · [Plan, committed before the score](../../experiments/foreign-accent/plan.md) · [Output](../../experiments/foreign-accent/output.txt) · [Replay](../../experiments/foreign-accent/README.md)

**Undetermined.** In the days after a neighbouring clan was near, a clan's codas had moved **3.8% of the way** to that neighbour's, compared with the days before (−5% to +27%, p = .24). The plan asked for an upper limit below 25% to rule out large borrowing. It is 27%.

Copying half of what is heard would have been seen in every simulated world, a quarter in 85%. So large borrowing is unlikely, and small borrowing is open.

This is exploratory. Every date of the catalogue has served other questions.

## The idea

Sperm whales of one **clan** share a repertoire of codas, short patterns of clicks. In the Pacific several clans use the same waters. If whales pick up what they hear, they should lean towards the neighbour **after** meeting it. Before, there was nothing to pick up. Clans that are alike for any other reason lean the same way on both sides.

[#1334](https://github.com/DenisSergeevitch/whales2human/pull/1334) and [#1314](https://github.com/DenisSergeevitch/whales2human/pull/1314) compared *places* near and far from a neighbour, and study 8 of [T-1115](../failed/company-signals.md) the *same day*. We found no page that compares after with before.

## Result

[S02](../../SOURCES.md#s02-pacific-codas), 193 days with ten or more codas of one clan. 84 cases on 70 days have another clan recorded within 7 days and 300 km on one side only: 36 after, 48 before, in 14 place-years. Chance comes from swapping before and after in whole place-years, all 16,384 ways.

| | Share borrowed | One-sided 95% limits | p |
| --- | ---: | ---: | ---: |
| **Within 7 days and 300 km, the planned score** | **+3.8%** | **−5% to +27%** | **.237** |
| Within 3 days | +10.1% | −14% to +41% | .162 |
| Within 14 days | +5.9% | −2% to +21% | .130 |
| Without the Galápagos 1985, 21 of 84 cases | +14.9% | −4% to +34% | .068 |

0% is no change, 100% is the neighbour's own codas. The share stays above 0 without any one place-year (+1% to +15%). Within 100 km too few cases are left to say anything.

## A lead, found after the score

A day may lean towards *every* other clan, for reasons that have nothing to do with the neighbour. Taking off its mean lean towards clans never recorded at that place in that year leaves **+9.3% (+2% to +18%), p = .030**. It is larger when the neighbour was one or two days away (+18%) than five to seven (+3%), but both have wide limits.

**We do not count this as a finding.**

- It is one of several looks made after the score, and p is not corrected for that.
- **It rests on one season.** Without the Galápagos 1987 it is +1%.
- With 3 days (+6%, p .20) or 14 (+7%, p .08) it is weaker.

## Checks

- **Second program.** Another agent wrote [it](../../experiments/foreign-accent/recount.py) from the plan and the table alone. It gets the same 84 cases, 3.79%, p .237 and limits −4.6% and 27.0%. Its other readings of unclear places in the plan give the same verdict.
- **It found a gap in our plan.** The plan compares the lean with clans absent that year and does not say how to pool them. By the pooling chosen, their lean is .005 to .267 against .190 for the neighbour. So that check could have passed or failed. It decided nothing here, because p had already failed.
- **Estimate.** With 0, 10, 25 and 50% planted, the median estimate was 0, 10, 25 and 49%.

## Limits

- **Only whole codas count.** The same coda spoken a little differently, an accent in the narrow sense, is not tested.
- **Nobody knows whether these groups heard each other.** They were within 300 km and a week.
- **Clans were assigned from the codas.** A day full of borrowed codas would be filed under the neighbour. That can only hide borrowing.
- **The Galápagos give 63 of 84 cases.** Few pairs of clans were met on both sides, 12 of 26.
- The plan was committed locally and published with this page, after the score. Its header says 23 December, the commit is of the 22nd.

## Next decisive test

**Freeze the score with absent clans taken off, state the pooling, and run it once on encounters outside this catalogue:** two clans met within days of each other, with 25 codas or more on each day. The Caribbean catalogue cannot serve, since its second clan was recorded on very few days.

## Source

Hersh et al. 2022 and the Pacific field teams ([S02](../../SOURCES.md#s02-pacific-codas)). No rows are published here.
