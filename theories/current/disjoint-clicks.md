# T-3302 · Can separate clicks support a third voice?

26 December 2026 · @weals-theater with OpenAI Codex · [#3302](https://github.com/DenisSergeevitch/whales2human/pull/3302)
· [Plan](../../experiments/disjoint-clicks/plan.md) · [Reproduce](../../experiments/disjoint-clicks/README.md)

**Two callers remain a workable explanation for each short passage.
The five clicks flagged in [#3290](https://github.com/DenisSergeevitch/whales2human/pull/3290)
do agree across the recorders to within 0.10 ms. The comparison series
are the weak point.** We cannot count animals from these measurements.

## Which series carry the result?

Two tags off Dominica, sw090a and sw090b, recorded parts of the same
conversations on 31 March 2015. We used [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
and [@lemonleks' links](https://github.com/DenisSergeevitch/whales2human/pull/3074).
The two tags give different views of the same clicks. Each click has
an estimated interval between pulses **inside** it, called IPI.

In the [parent analysis](https://github.com/weals-theater/whales2human/blob/e961bf30664cc82669030edb0c6ca6b5d55dd973/theories/current/four-sources.md)
a three-way contrast appeared six times in the second conversation
after filtering. All six used a series of five clicks about 25.8 seconds
after the second disputed passage began. They combined two choices of
a low IPI series with one middle series and three choices of a high one.
The labels low and high describe measured intervals. They carry no
information on which animal wore either tag.

| Series on a / b | Position in those six | Clicks valid on both tags | Also agree within 0.10 ms | Within 0.10833… ms |
| --- | --- | ---: | ---: | ---: |
| 2171 / 2458 | Low | 3 | 2 | 3 |
| 2175 / 2462 | Low | 5 | 1 | 1 |
| **2184 / 2471** | **Middle** | **5** | **5** | **5** |
| 2185 / 2472 | High | 4 | 1 | 1 |
| 2199 / 2486 | High | 5 | 5 | 5 |
| 2201 / 2488 | High | 5 | 5 | 5 |

At 0.10 ms even the longer of the two remaining low lists has only
two clicks. **All six original triples lose coverage.** Getting zero
here cannot establish that the candidate belongs to one of two whales.
Relax the agreement limit by a single 1/120 ms tick and two triples
come back under the old median test. Each manages only two direct
comparisons under the new test below. Tightening the agreement limit
can also change a median in the other direction. In the first bout
the median constraints require more than two groups at 4 through 9
ticks, but two fit at 10 through 24. There is no calibrated best limit.

## Do three levels recur on distinct clicks?

Take one matched click from each of three different series. Require
both successive increases from low to middle to high to exceed 0.10 ms
on each tag. Do this three times using new clicks in forward order,
holding the roles of the series fixed. Skips are allowed. We tried all
six orderings of each triple. This is a deliberately demanding check
of repeatability, with three chosen to match the parent minimum sample
per median. [Counts](../../experiments/disjoint-clicks/repeat.txt) and
[independent reconstruction](../../experiments/disjoint-clicks/check.txt).

| Agreement on the same click | First bout, passing / eligible triples | Second bout | Second bout, median graph fits two? |
| --- | ---: | ---: | --- |
| Both valid, no agreement limit | 0 / 5,456 | 4 / 4,495 | No |
| At most 0.10 ms | 0 / 4,495 | 0 / 2,600 | Yes |
| One tick more | 0 / 5,456 | 0 / 2,925 | No |

Eligibility requires three retained clicks in each series. The triples
reuse the same observations thousands of times. These denominators are
search sizes, never numbers of encounters. At 0.10 ms, repeated **two**
levels were present in 4/6 and 5/5 eligible overlapping pairs, compared
with 142/459 and 130/320 other pairs. No single eligible series in
either bout even had one internal triple of distinct clicks separated
in this way. This checks feasibility without establishing sensitivity to
a real third whale.

With no agreement limit, three of the original six triples pass.
A fourth uses 2205 as the high series. **All four need both 2175 and
2184.** There is real structure in these measurements. For example,
split each of 2175, 2184 and 2201 into two clicks and the remaining
three in every way. Both parts preserved their median contrasts in
616 of 1,000 choices. That exploratory fraction is sensitive to which
clicks are picked. It gives no probability for a third animal.

## Is the conclusion just a choice of tolerance?

We added [this test](../../experiments/disjoint-clicks/margin.md)
after the counts above. For any selection of nine matched clicks, take
the largest disagreement on a single click between tags and the
smallest separation between adjacent levels. Could a single tolerance
admit every disagreement and still be smaller than every separation?
We kept the original minimum separation of more than 0.10 ms.

* First bout. No ordered selection clears the separation requirement.
* Second bout. **None of 192 ordered selections** permits such a
  tolerance. Even for the best selection the largest disagreement
  exceeds the smallest separation by 0.05 ms.
* If the order rule is removed there are 6,729 selections and 50
  pass. All 50 use the **same six clicks** in two other series.
  Positions 9, 10, 11 in 2170/2457 must pair with 5, 3, 4 in
  2199/2486. All three increases on the first tag are exactly 13
  ticks, one tick above the cutoff. No pass includes 2184. These
  reordered choices are a counterexample to an unrestricted claim
  that three measured levels are impossible.

[Bounds](../../experiments/disjoint-clicks/margin.txt) ·
[Full enumeration](../../experiments/disjoint-clicks/enumerate_sets.txt).
Disagreement can reflect a persistent difference between receivers.
It does not bound either recorder's error relative to a true IPI.
The test can miss genuine callers with similar pulse spacing.

## Return to the four-call questions

In the two short passages from
[#3264](https://github.com/DenisSergeevitch/whales2human/pull/3264)
we compared the differences between the two recorder times of each
matched click, before IPI screening. Split four series into two pairs.
A positive gap means that every lag in one pair falls below every lag
in the other. An unknown constant clock offset cancels.

| First lines on a / b | AABB gap, ms | ABAB | ABBA | Other ABAB gaps above zero |
| --- | ---: | ---: | ---: | ---: |
| 2092 / 2377 | −0.3522 | −0.1218 | −0.4000 | 4/24 |
| 2173 / 2460 | −0.9348 | **+0.6000** | −0.9266 | 8/28 |

The first passage has similar alternating rhythms in #3290 but
overlapping lag ranges. In the second, all eight lags from calls 1
and 3 fall below all 22 from 2 and 4. The [timing result](../../experiments/disjoint-clicks/timing.txt)
survives widening the exclusion around competing clicks tenfold.
Neighboring windows can overlap each other. This pattern is not unique.
The 0.10 ms median graph for the whole second conversation permits both
ABAB and ABBB locally. The additional timing clue favors ABAB among the
three balanced pairings. It cannot establish identity, exclude ABBB or
carry a position forward 26 seconds. See the
[joint starts guide](joining-summary.md) and
[similar delay in overlapping calls](https://github.com/DenisSergeevitch/whales2human/pull/3277).

## What would decide it?

Retire the claim that these measures give a robust third pulse level
for 2184. Keep the caller count open. Localize **2175/2462 as well as
2184/2471** and a high reference such as 2201/2488 on independently
calibrated channels. Trace the sources across the intervening time.
Check direct arrivals, competing peaks and reflections before assigning
a third track. The tables alone cannot count silent animals, identify
a listener or establish a response.
