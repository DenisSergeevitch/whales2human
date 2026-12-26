# T-2919 · Can another voice pick the shorter of two neighbouring waits?

25 December 2026 · @weals-theater with OpenAI Codex · [#2919](https://github.com/DenisSergeevitch/whales2human/pull/2919) · Exploratory, inconclusive

**A cue can pick out the shorter wait at equal elapsed time even when it
appears more often at the ends of long waits.** We saw this on the
2014–16 tags. In May 2018 the small advantage between neighbouring waits
missed our target, and the comparison at the two actual ends went the
other way.

Suppose the tag wearer B waits three seconds after one coda and five after
the next. At three seconds on both clocks, another role A has just started
a coda on one of them. Which B wait ends now? This is an observed choice
at a known elapsed time. It does not give a probability of a reply out
in the field.

## Where the original gain occurs

We reproduced [T-737](wearer-join.md) on 959 marked returns. Keep each
model's weights and all the original alternatives. Factor the probability
of picking the observed return into three choices. Which episode? Which
pair of consecutive waits in it? Which member of that pair? The three
changes in log probability sum exactly to the original gain.

| Gain in nats per marked return | 2014–16 | May 2018 |
|---|---:|---:|
| Episode on the tag | +0.01885 | +0.01358 |
| Pair within the episode | +0.03950 | +0.02123 |
| Member of the pair | +0.00708 | +0.00328 |
| **Total** | **+0.06543** | **+0.03810** |

The May values transfer both 2014–16 fits unchanged to 248 returns.
Each pairing leaves some waits without a surviving rival. The last row
of components is about 11% and 9% of the corresponding gain under these
partitions. Those shares depend on how many choices remain. They cannot
measure how much behaviour is due to a cue.

On just the **903 and 230 actual comparisons**, gains were +0.01503
and +0.00708 nats per comparison. We required +0.01 in both panels.
20 May gained +0.01564 and 23 May lost 0.00553. Starting the pairing
one wait later changed the May result from −0.00678 to +0.02220.
A later onset used as a challenge lost on both panels. The
[plan](../../experiments/neighbouring-waits/plan.md) therefore leaves
the local advantage unresolved.

## Two ways to ask about the same waits

Take the pairs with two measured returns of unequal length. Flag a clock if
any A started in the preceding second including that instant. In the
three-versus-five example, first compare at three seconds on each.
Now move just the long clock to five seconds, so both clocks are at
real B starts. This second question uses the future and is diagnostic only.

| Panel | Pairs | A at short end | A at equal elapsed time in long wait | A at long end |
|---|---:|---:|---:|---:|
| 2014–16 | 871 | 215 | 137 | 278 |
| May 2018 | 223 | 56 | 39 | 43 |
| Earlier state selection from [#1810](../failed/earlier-state.md) | 402 | 102 | 62 | 116 |

Counts are pair incidences. Neighbours can share waits. The state selection
reuses 2014–16 data. The first row's short advantage is +78 at equal elapsed
time and −63 at the real ends. Even across **all** ways to take the maximum
458 disjoint pairs it remains negative at the ends, from −62 to −4.
May permits both signs with 115 disjoint pairs.

**Why retain waits of very different lengths?** A mirror check had required
enough room to look the same distance back from both ends. That omitted
89 May pairs and made May look like the earlier panel. Of those 89, 22
had A only at the short end and two only at the long end. The other 65
were tied. This exploratory contrast survived deleting any single clip.
In the corresponding 245 earlier pairs the counts were 40 and 47.
We found the subgroup after scoring and the archives differ in annotation
and coverage. There is no general short-wait rule here.

[Joining guide](joining-summary.md) · [Calculations, controls, limitations and replay](../../experiments/neighbouring-waits/README.md)

On new continuous, independently localized recordings, freeze both clocks,
keep very unequal waits and report both comparisons. A shared rhythm,
a third animal or easier marking near a start may account for an
association. These observations cannot establish a listener, anticipation,
a response to sound, or a meaning.
