# T-3807 · Does returning to an earlier click count require a two-step rule?

**Unresolved in the Galápagos.** A sequence like 5, 7, 5 comes back to
its starting count. On 14 catalogue days we reproduced **57 returns
in 190 triples**. The earlier local shuffle expected about 47.5. Keeping
all adjacent transitions gives **51.68**, with an exact upper tail of
.061. The test would often miss even a substantial preference for returns.

**Off Dominica the choice of voices matters.** In a second, time-ordered
sample, the tagged whale's calls alone give 81 returns against 80.59
expected. Much of the larger excess when voices are mixed can also
arise with their calling slots fixed and the wearer's own sequence
shifted. The mixed sequence does not by itself establish that a whale
recalls the count from two calls ago.

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[#3807](https://github.com/DenisSergeevitch/whales2human/pull/3807) ·
Exploratory reanalysis · [Plan](../../experiments/exact-returns/plan.md)
· [Proof and replay](../../experiments/exact-returns/README.md)
· [All counts](../../experiments/exact-returns/expected.txt)

## What the extra control buys

[T-1852](coda-order-reversibility.md) by @Against61 asked whether
returns survive shuffling within groups of ten. A separate question
is whether the 5 before a 7 matters once we know how often a 7 goes
to a 5. We keep **every ordered pair count** on each day. If only
the immediately preceding count matters and that rule stays the same
throughout a day, every compatible order starting with the same count
has equal probability. We count all these orders, including the
dependence of triples sharing one or two calls.

[@Nafarion](../failed/return-after-switch.md) sampled orders with
this constraint for other sequences including repeats. We derive
the full distribution for shorter paths and an exact mean and variance
also usable on long paths. [Two back](../failed/two-back.md) asks
about forecast error instead. Our score uses whole strings in hindsight.

## Galápagos catalogue, planned comparison

Follow T-1852 on [S03](../../SOURCES.md#s03-galapagos-codas). Starting
with the first count, skip counts equal to or one away from the last
kept count. For example, 5, 6, 7, 5 becomes 5, 7, 5. In 687 rows, 685
have at least three clicks and valid gaps. Keep the earlier date and
length screens. The 218 remaining symbols allow 33 to 72 returns at
fixed directed counts. Only 11 days can change that number. On 22
February all five returns are forced. On 11 April two orders are
possible and both give three returns.

| Comparison | Returns / triples | Expected | SD |
| --- | ---: | ---: | ---: |
| Fixed daily transitions, primary | 57 / 190 | 51.68 | 3.11 |
| Also keep transitions inside each block of ten | 57 / 190 | 55.00 | 2.18 |
| Restore both dates removed by the earlier order screen | 61 / 198 | 55.35 | 3.20 |
| Exclude short gaps and both sides of near duplicates | 56 / 180 | 49.59 | 3.10 |

[After review](https://github.com/DenisSergeevitch/whales2human/pull/3807#issuecomment-8123102057)
we reran all three S03 panels. @crimeacs found a missing comparison.
The exact daily upper tail on the **cleaned** panel is **.028500**.
Restoring the two screened dates instead of cleaning gives .054115.
Keeping transitions inside blocks of ten as well gives .250088 on
the primary panel, .215640 on the restored panel and **.106626**
on the cleaned panel. The latter combination is a post hoc check.
The cleaned result crosses .05 only under the daily comparison.
Neither the primary rule nor the data exclusions have been changed.
See the [expanded output](../../experiments/exact-returns/expected.txt).

Omitting any day still leaves 4.07 to 5.80 more returns than expected.
But the primary upper tail .0610 exceeds .05. Weight each compatible
order twice as much per additional return and the planned rule detects
this in only **61.0%** of trials. A second program [enumerated
1,455,675 daily paths](../../experiments/exact-returns/check.txt)
and gave the same complete distribution. These are catalogue numbers,
with no call times or assignments. The earlier screen uses uncompressed
order, a further selection the conditional test cannot reproduce.

## Dominica, planned checks

For [S19A](../../SOURCES.md#s19a-retagged-deployment) take the same
one tag per date as T-1852. The 3,933 rows leave 3,080 on those tags,
3,068 valid and 1,179 marked as the wearer's own. **Strict** drops both
repeats and neighbours one click away. **Repeat** drops only exact
repeats. The first two views below both had a reported excess of
8.1 points under the earlier local shuffle.

| Series | Returns / triples | Fixed transitions, mean ± SD | Also within blocks of ten, mean |
| --- | ---: | ---: | ---: |
| All voices, strict, 11 dates | 233 / 482 | 193.61 ± 6.15 | 223.27 |
| Wearer, repeat, seven dates | 81 / 197 | 80.59 ± 3.48 | 79.07 |
| Wearer, repeat, restoring 19 March 2015 | 87 / 216 | 86.29 ± 3.63 | 85.07 |
| Wearer, repeat, within 10 s and one REC | 57 / 109 | 55.67 ± 0.85 | 55.67 |

The last line reaches its maximum, yet only three of 49 chains can
change their number of returns. The whole-day comparisons can cross
long pauses. Different dates and different filters complicate a direct
comparison of the voices.

## After the score, compare the same dates and roles

[Role plan](../../experiments/exact-returns/role-plan.md) ·
[All panels and reverse parsing](../../experiments/exact-returns/roles.txt)

On 2, 19 and 26 March 2015 all four views are available. The last
column fixes transitions between **(count, wearer status)** pairs,
still scoring the return of a count regardless of who made it.

| Same dates | Returns / triples | Excess at fixed count transitions | Also fix roles on those transitions |
| --- | ---: | ---: | ---: |
| All voices, repeat | 405 / 714 | +13.95 points | +12.84 |
| Wearer, repeat | 62 / 158 | −0.56 | same |
| All voices, strict | 127 / 304 | +8.90 | +5.42 |
| Wearer, strict | 19 / 67 | −1.06 | same |

Read the raw calls from the other end before applying the strict rule
and all three wearer count strings change. The last difference becomes
+1.42 points. In S03, 12 of 14 change and 55 of 182 triples return.
As T-1852 warned, an apparent direction can arise from the way counts
were skipped.

## After the score, preserve the speaking slots

[Phase plan](../../experiments/exact-returns/phase-plan.md) ·
[Every date and attainable tails](../../experiments/exact-returns/phase.txt)

If two whales each repeat one preferred count while taking turns,
the combined record can return often. Keep each onset and the full
sequence of other voices. Move only the wearer's counts by every
circular shift within short recording segments. This keeps the wearer's
order except at the cut. Reapply the same collapse each time.

| Panel | Observed | Shifted, ratio of expected counts | Placements reaching the observed rate |
| --- | ---: | ---: | ---: |
| Repeat, eight matched dates | 445 / 718 (61.98%) | 61.05% | 11.1% |
| Repeat, common three | 350 / 553 (63.29%) | 62.77% | 28.4% |
| Strict, common three | 102 / 195 (52.31%) | 50.75% | 24.3% |
| Strict, without 2 March | 27 / 55 (49.09%) | 47.02% | 40.2% |

**The breaks matter too.** They remove 109 of the 304 strict triple
opportunities. Recomputing transition means on these same short
segments after seeing the phase scores gives 100.51 expected, or
101.18 with roles, close to 102. We cannot attribute the reduction
to moving one voice alone.

Only 54 of 237 segments on the eight-date panel vary in returns or
triples. One exception to the pooled picture is 16 April 2014, at
its maximum of 28 in 53, reached by 0.54% of placements. Four segments
can vary there. It is one of several dates inspected after scoring.
Shifting can break a link to movement or time of day, and no reason
has been established for natural phases to be equally likely.

## Limits and next comparison

Dominica roles are retrospective. The other voices can be several
whales, and overlapping calls can share a click. Missed marks, repeats,
echoes, group changes or a local drift in preferred forms remain
possible. The two collections are reused separately. Random orders on
different sequences are assumed independent in the calculations.
Neither this comparison nor the earlier block shuffle establishes
memory, syntax or a listener's response.

On new dated exchanges with two independently identified callers, keep
the speaking schedule and record every mark with coverage. Compare
each caller alone with their interleaved sequence, fixing adjacent
counts within independently identified bouts. Count how many bouts
can actually change their number of returns before reserving the test.
See the [chance guide](chance-summary.md).
