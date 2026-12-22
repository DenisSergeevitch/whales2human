# A head start can outlast a slower return to 30 m

[T-577](https://github.com/DenisSergeevitch/whales2human/pull/577) ·
[Individual clocks](https://github.com/DenisSergeevitch/whales2human/pull/892) ·
[Plan](../../experiments/own-return-clock-plan.md) ·
[Replay](../../experiments/README.md#individual-return-clocks)

In Norway, one whale returned to shallow water **575 s earlier**, then took 900 s
to reach 30 m while its partner took 600 s. The slower animal still reached 30 m
275 s ahead (199c row 4202 and 199a row 2043). This can explain some correct
predictions made from arrival order alone. We predicted it would be at least as
common to take as long or longer as it was to take less time among earlier winners.
**That prediction failed in Dominica.** Repeating each animal's previous interval
also failed to improve reliably on arrival alone.

## Correction after two clock steps

**One order with a 0.360 s sampled lead accounts for the entire advantage
of the prior intervals in Dominica.** Removing it reverses the comparison
even on the preferred clocks. Keep the failure in both collections.

[Retrospective plan](https://github.com/weals-theater/whales2human/commit/f761f20bfea4553417dba494d0a01e8d364ba800)
after [@lazarevtill's correction in #429](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md#a-clock-that-is-11-seconds-off).
The 2011.470 s alternative below uses search clicks and is inappropriate
for the later pressure samples. With 11.230 s missing on 091a, apply
2011.470 s before the break and 2000.240 s afterwards. On 078c add
11.230 s after the break to the original alignment. This second duration
is a stress assumption. Rebuild pairs and prior durations. Neither
correction changes the 17 resolved orders out of 24 at 10 m. One reuse
was rejected, four pairs lacked both hits and three had only A's.
No resolved pair crosses a break from decision to its recorded hits.

| Dominica, lower Brier is better | Scored | Arrival | Previous | Exchanged | Gain vs arrival |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 14 | .113062 | .100822 | .139679 | +.012240 |
| Both steps | 14 | .112761 | .100561 | .139208 | +.012200 |
| Both steps, omit close order | 13 | .083506 | .100072 | .084859 | −.016566 |
| Both steps, exclude histories spanning a step | 12 | .119529 | .109617 | .144203 | +.009912 |
| Same exclusion, omit close order | 11 | .085570 | .109863 | .080427 | −.024293 |

The corrected pooled gain clears .01 and fails without 091 (−.016643
against arrival and −.012731 against exchange), as predicted. For 141498
and 124069, B reached 30 m first by .360 s at sample times. The losses on
this pair alone were .493086, .106917 and .845738 in table order. A .260 s
increase in the offset uses the entire margin before the crossing intervals
can overlap. [#899](https://github.com/DenisSergeevitch/whales2human/pull/899)
finds support for B first conditional on the correction, with insufficient
independent evidence to ensure that precision.

A conservative repeat excludes the current and preceding dive histories
touching the missing interval. It drops 189972/169731 and 226038/203324
on 078 and 103734/88757 on 091. The last already lacked a previous
interval. Same-or-longer falls from 6/15 earlier wins to 5/12, with 14
orders and two missing histories. **The pooled .01 prediction now fails.**
Omitting 091 gives −.026104 against arrival and −.029562 against exchange.

Crossing two April offsets (2000.240 and 2000.202 s after the skip) with
four March durations (9, 11.23, 13 and 17 s) gives gains .012181–.012208
over arrival before exclusions and .009880–.009991 after. Without the
close order, previous intervals lose to both alternatives in all eight
settings with or without exclusions. An independent implementation from
the same inputs agreed on 510 printed losses and differences within 1e−9.
These are repeated checks on four contributing groups. No new encounters.
The apparent benefit depends on one order even if the timing is right.

## Original analysis before the clock correction

### Two clocks per pair

[@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/577#pullrequestreview-6441758345)
motivated the arrival control in #577. We knew those outcomes before planning this
exploratory decomposition. We reused the [same records and selection](../../SOURCES.md#s892r-individual-clocks).
At the later of two returns to ≤10 m after separate excursions reaching ≥100 m,
both tag wearers still had shallow readings. The later animal has had no time
since its sampled return. Follow both to their first sample ≥30 m within 15 minutes
of this joint start. Require nonoverlapping crossing brackets entirely after the
decision. Endpoints may touch. Count each return at most once.

Let g be the earlier wearer's head start. For each animal measure R from its **own**
return to its crossing. The earlier wearer's lead at 30 m equals g minus its excess
time R_early − R_late. An early win with excess time ≥0 needs the head start to
break a tie or overcome a longer interval. Even a shorter interval can accompany a
large head start. We required ten earlier wins across three groups in each
collection. Both samples met that minimum.

| Collection | Earlier first at 30 m | Took less time | Same | Took longer | Same or longer among wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Norway | 16/17 | 8 | 3 | 5 | 8/16 |
| Dominica | 15/17 | 9 | 0 | 6 | 6/15 |

There were no tied arrivals. Among these wins the absolute interval difference was smaller
than g in 12/16 and 15/15. Either assignment of the two durations would therefore
give the earlier wearer the lead in those cases. Swapping durations can violate
the shallow overlap or the 15-minute window. This is an arithmetic check only.

Norway had 11 reuse conflicts, then 25 pairs. Five lacked a crossing, one could
already be crossing and two orders overlapped. Dominica had one reuse conflict,
then 24 pairs. Four had neither crossing and three had only A's. Selection requires
both endpoints, so these results cannot estimate the probability of leaving.
The other three Norwegian groups and 133 in Dominica contributed no resolved orders.

| Group | Same or longer / earlier wins | Without group | Resolved orders |
| --- | ---: | ---: | ---: |
| Norway 199 | 4/8 | 4/8 | 9 |
| 182 | 1/1 | 7/15 | 1 |
| 241 | 3/4 | 5/12 | 4 |
| 259 | 0/3 | 8/13 | 3 |
| Dominica 078 | 2/7 | 4/8 | 7 |
| 090 | 0/2 | 6/13 | 3 |
| 091 | 2/3 | 4/12 | 4 |
| 119 | 2/3 | 4/12 | 3 |

At fixed offsets, each sampled lead among these wins cleared the later animal's
sampling period. If crossings fall between adjacent observations without unseen
excursions, each R may differ from the sampled interval by less than one period.
In Norway this leaves **10 of 16** signs uncertain. Only two longer and four
shorter intervals clear the 120 s bound. Both clearly longer cases come from 199.
All 15 Dominica signs clear the corresponding bound. The two collections each
have four contributing groups with repeated animals. The deletion checks above
show sensitivity to those groups. The samples do not support independent-event
inference.

The three reversals at the original offsets are instructive. In each, the head
start fell short of the excess time. Locators are R row names in Norway and
zero-based pressure indices in Dominica.

| Earlier return | Later return | Head start (s) | Excess time (s) | Lost by (s) |
| --- | --- | ---: | ---: | ---: |
| 199b 3162 | 199a 1691 | 92 | 360 | 268 |
| 090a 330787 | 090b 316302 | 1.215 | 2.900 | 1.685 |
| 091a 141498 | 091b 124069 | 257.302 | 257.700 | 0.398 |

At 5 and 20 m the same-or-longer counts were 8/14 and 8/17 in Norway, 6/15
and 6/15 in Dominica. Adding −1 or +1 s to all Dominica B-minus-A offsets gave
7/16 or 6/15 at 10 m. These are repeats on shared observations.

### Does the last interval help?

Use the immediately preceding complete return on each tag, including unpaired
returns. Predict each crossing time as the new return time plus its last measured
interval. Give A probability sigmoid((predicted B time − predicted A time) / 300 s).
Arrival alone omits both intervals. The reversed comparison exchanges the two
previous intervals on the same rows. This breaks the assignment but may project
a crossing into the past. We kept the original eligible set for that comparison.

Pooled Brier loss per order, lower is better. Parentheses give correct choices.
Two Norwegian and three Dominica pairs lacked previous intervals. No own projection
had expired at 10 m. No choice tied.

| 10 m | Orders | Arrival | Own previous | Reversed |
| --- | ---: | ---: | ---: | ---: |
| Norway | 15 | .104250 (15) | .151140 (12) | .178860 (11) |
| Dominica | 14 | .113062 (12) | .100822 (13) | .139679 (13) |
| Dominica without 091 | 11 | .086988 (10) | .103580 (10) | .091115 (11) |
| Dominica with 091 search-click clock | 14 | .083757 (13) | .124696 (12) | .079575 (14) |

We required a reduction of at least .01 against both controls in both collections
and positive gains after each group deletion. In Norway the rule lost to arrival
after every deletion. For 241a 27835 and 241b 29170 the previous intervals were
7,080 and 7,980 s. The chance assigned to A rose from .374 to .923. Both actually
took 540 s and B kept its 155 s lead. Long intervals can include other movements.
R measures neither continuous surface residence nor recovery.

Clipping projected times to the decision changed only the reversed Norwegian
score (.180662) at 10 m. In Norway own history also lost at 5 m (.163851 vs
.115672 on 13). It helped at 20 m (.090798 vs .109705 on 14, one expired),
including with clipping (.095481 vs .109666 on 15). Removing 199 reversed
the strict 20 m gain (.117880 vs .088404 on seven). In Dominica own history
scored .100752 vs .112903 at 5 m and .100684 vs .113257 at 20 m.

### One disputed crossing changes the sign

After seeing the 0.398 s margin and the sensitivity to a one-second shift, we
[planned a targeted check](../../experiments/own-return-offset.md). For 1 April 2015
[@lazarevtill in #429](https://github.com/DenisSergeevitch/whales2human/pull/429)
reported a second alignment from shared search clicks. [#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
could not settle the discrepancy. Rebuild the full day varying only A minus B
from 2000.202 s (codas) to 2011.470 s (search clicks). This also spans the 2010 s difference between attachment times reported by #429.
Attachment need not coincide with pressure sample zero. Both tags sample at 10 Hz.
The eligibility and order comparisons can change only at aligned sample grids.
We checked the endpoints, 112 interior boundaries and 113 open intervals.

The same five pairs qualified throughout. One always lacked both crossings and
three kept their order. For **141498 / 124069**, B's sampled crossing minus A's
equals the offset minus 2000.600 s. B wins through 2000.500 s. Between 2000.500
and 2000.700 s the brackets overlap. A wins from 2000.700 s onward. At the
second endpoint A wins by 10.870 s. The same-or-longer tally becomes 7/16.
The pooled history gain flips from +.012240 to −.040939. This comparison
cannot select the correct clock. Independent synchronization at that crossing
would resolve the order.

OpenAI Codex ran the pinned #577 selectors and two independent implementations
rebuilt the Norway and Dominica cases from the underlying records. Counts, common
orders, scores and the April boundaries agreed. The full-day coda alignment
makes this retrospective. Shared shallow time does not establish proximity
([#401](https://github.com/DenisSergeevitch/whales2human/pull/401)), caller
identity, hearing or a response. A new listener test needs synchronized pairs
with known exposure and a target defined even when one whale stays shallow.
