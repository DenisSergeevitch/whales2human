# T-248 · Can repeated roles hide a change of caller?

**Yes, and the choice of target can reverse a forecast comparison.**
On the seven Dominica development dates, take as many adjacent pairs as
possible without using a coda twice as an endpoint. All such selections
give 894 pairs. In **every** selection the alternation bet loses for
wearer versus non-wearer and wins for a change of local number. Put all
1,279 pairs back and it loses for both. Each maximum selection has to
keep 437 isolated pairs, so they carry more weight.

This is a counterexample to interpreting role scores as caller scores.
The original [T-117](azores-turn.md) result for binary roles reproduces.
Local numbers do not establish identity. Nothing here demonstrates a
reply, a preference to alternate or a translation.

@weals-theater with OpenAI Codex · [#248](https://github.com/DenisSergeevitch/whales2human/pull/248)
· [plan before scoring](https://github.com/weals-theater/whales2human/blob/7d78289295d88ed9e08608b09198b01e64282f62/experiments/hidden-turns-plan.md)
· [follow-up after the main result](https://github.com/weals-theater/whales2human/blob/0daa038cbd4b1c9eb3feb3b0b1a22c9d6be254e1/experiments/hidden-turns-checks.md)
· [replay](../../experiments/README.md#hidden-turns)

## One sequence, two answers

Take [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) recording
`sw061b002_14375`. At the first start in each pair, use the previous
one to four unblocked starts within 60 seconds. Ask about the very next
marked start, conditional on a lag of 2–30 seconds. In the two examples
the preceding four numbers are 1,2,1,2 and 2,1,2,2 respectively. Role B
is the wearer (1). Every other number is A. Line numbers include headers.

| S01 lines | Lag | Local numbers | Role change? | Number change? | History → alternation bet on change |
| --- | ---: | --- | --- | --- | --- |
| 340–341 | 3.6229 s | 2 → 2 | No | No | 1/2 → 3/5 |
| 379–380 | 3.1496 s | 3 → 2 | No | Yes | 1/3 → 3/7 |

The second pair costs the alternation bet 0.07256 on the first target
and saves it 0.11791 on the second. The starts and forecasts are identical.
This ambiguity applies only when both marks have the pooled role A.
For a given wearer, B→B stays a repeat, and crossing roles stays a switch.

## Frozen bets and a changed target

Reusing [@vezmenov's T-117 code](../../experiments/azores_turn.py), write
p = (1 + earlier marks of the opposite role) / (2 + history size).
For the second bet, multiply the switch odds by 1.5, so q = 3p/(2+p).
After B this complements both original probabilities of B. Squared
errors are unchanged for the original role target. Score the same
numbers as proxies for a caller switch without fitting new probabilities.
Gain is history Brier error minus alternation error, averaged within
each date and then equally across dates. Positive favors alternation.

**On all 1,582 Dominica pairs**, there were 519 role changes and 739
A→A transitions. The role errors were 0.17271027 and 0.19108691. If
all 739 hid changes, the errors would be 0.34167498 and 0.29297419.
The possible gain thus spans **−0.01837664 to +0.04870079** under
the non-wearer constraints below. The interval is a sensitivity bound,
not a confidence interval. No Azores observations enter this calculation.

| Cases | Count | A→A | Gain at zero hidden | Gain at all hidden | Fewest hidden for positive / ≥0.005 |
| --- | ---: | ---: | ---: | ---: | ---: |
| All dates | 1,582 | 739 | −0.018377 | +0.048701 | 51 / 71 |
| Omit recording with wearer overlap | 1,552 | 730 | −0.018065 | +0.048561 | 50 / 70 |
| Earliest disjoint pairs | 1,102 | 479 | −0.010782 | +0.053024 | 17 / 27 |
| S01 alone | 1,279 | 653 | −0.019689 | +0.053357 | 36 / 47 |

Changing target y from 0 to 1 adds exactly 2(q−p) to the gain for
that pair. Divide by its day's sample size and the number of dates.
Every increment is positive. Sorting them gives exact extrema at any
budget of hidden changes. On all dates the best 50 still lose by
0.00022322. The best 51 save 0.00004344, the least influential 51
lose by 0.01741426. The best 51 include all 28 candidates on 29 April,
where each gets much more weight than on 2 March. This is an adversarial
minimum, not an estimate of the number of switches. The 0.005 column
tests one margin against history only. T-117 required more.
Omitting each date in turn leaves both signs possible (lower endpoints
−0.02084 to −0.01648, upper +0.04426 to +0.05264).

### Can the assignments exist on the marked intervals?

Within each recording, require separate A tracks for series that
overlap from first through last click inclusive. Count all unblocked
marks, even those outside the score. Let K be the largest number of A series active at once.
K+1 A tracks suffice for **any** choice above. At a new start at most
K−1 A tracks are busy. A scored predecessor has already ended and
nothing has started between the two. Reuse its track for a repeat or
exclude it for a change. At least one permitted track remains. The
[script](../../experiments/hidden_turns.py) emits assignments, checks
the intervals again and rescores the resulting changes.

The full range constrains A only. In May sheet `sw140b_Coda_25`,
wearer rows 52 and 54 overlap. Removing the entire sheet gives the
second row of the table. Two recordings also require at least three A
tracks (S01 lines 649–651 and 1378–1380 overlap in triples). Removing
those two leaves 1,166 pairs with two-track endpoints −0.017622 and
+0.047131. Removing all three recordings leaves 1,136 with both
constraints satisfied and endpoints **−0.017310 and +0.046991**.
These are feasible schedules under explicit assumptions. Echoes,
duplicate marks or incorrect focal labels can violate those assumptions.

## What the actual local numbers say

On **S01 only**, 205 of the 653 A→A pairs change local number.
The gain moves from −0.019689 to **−0.000385** (errors 0.225475 and
0.225860). These are changes of annotation, not verified changes of
animal. Four dates favor alternation. Leave one date out and the
overall gain ranges from −0.002886 to +0.002117.

| Date | Pairs | Changes within A→A | Gain for local numbers |
| --- | ---: | ---: | ---: |
| 16 Apr 2014 | 58 | 6/23 | −0.015233 |
| 24 Apr 2014 | 28 | 0/6 | +0.003755 |
| 29 Apr 2014 | 42 | 6/28 | −0.015399 |
| 2 Mar 2015 | 670 | 112/352 | +0.007341 |
| 19 Mar 2015 | 92 | 10/35 | +0.009111 |
| 26 Mar 2015 | 223 | 16/69 | −0.006890 |
| 31 Mar 2015 | 166 | 55/140 | +0.014620 |

Keep the number of hidden changes fixed **separately in each recording**
(205 total). Choosing their positions gives −0.001838 to +0.001639.
Even the best placement misses +0.005. As an extra control, putting
them uniformly among each recording's A→A pairs gives expected gain
−0.000326. For h changes in m slots, add h/m times the sum of that
recording's increments. Much of the difference is explained by how
often the target changes, without knowing where it changes.

## Post hoc attempts to break the result

**Pair selection.** A positive result for earliest disjoint pairs
motivated the [second plan](../../experiments/hidden-turns-checks.md).
Keep the original histories. Of 663 chains of adjacent scored pairs,
154 permit a choice. A chain with an odd number of edges has a unique
maximum matching. With 2k edges, exactly one of the k+1 even-indexed
vertices (starting at zero) is unused. Each choice keeps k pairs on
the same date. Minimizing or maximizing within each chain therefore
gives the exact aggregate limits without enumerating their product.

| S01 target | All 1,279 | Earliest 894 | Latest 894 | Range over all maximum selections |
| --- | ---: | ---: | ---: | ---: |
| Binary role | −0.019689 | −0.013022 | −0.015517 | −0.020809 to −0.007025 |
| Local number | −0.000385 | +0.009266 | +0.007544 | +0.000877 to +0.016668 |

The signs separate when averaging the seven dates, with equal weight per date. The smallest local
gain misses +0.005 and can turn negative (−0.002504) when a date is omitted.
As a further diagnostic, remove the 437 single-pair chains from those
selections. Even the best local score on the remaining 457 pairs is
negative (−0.000640). Disjoint endpoints still share histories,
recordings and conditions. They do not give 894 independent encounters.

**Inconsistent duration.** S01 line 3514 lists six clicks with a fifth
gap of 6.95 s. The first four gaps already sum to the stated duration
of 1.1542763 s. The extra gap makes this interval overlap line 3516
on the same number. [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
line 3608 has the same recording, onset and first four gaps with five
clicks. Keep the original intervals. Omitting `sw119b001_1020` removes
14 pairs, no A→A slots, and raises local gain to +0.001391. The change
reflects reweighting. It cannot be attributed to fixing that one mark.

**Label exchanges.** Preserve each local number's frequency and the
hidden-switch count within each recording. Leave the inconsistent
recording alone. Allow one exchange per other recording, with no
same-number overlap among unblocked marks. Of 76,831 swaps of distinct non-wearer
numbers, 40,509 pass overlap and 11,882 also preserve the count.
The best three exchanges still lose by 0.00004992. Four suffice for
+0.00000367 (3542↔3543, 1613↔1652, 3160↔3167, 2486↔2497).
Changes add across recordings, so ranking the best in each is exact.
This check retains all original numbers, which exceed K+1 non-wearer
tracks in six recordings. The resulting switch targets are separately
realizable with the capped tracks. No labels have been corrected.

## Scope and next test

Use the [original selection](azores-turn.md#which-role-starts-next) with
one view per date for S01 development, sw103a from S19A and the retained
[Gubnitsky et al. May sheets](../../SOURCES.md#s04-may-recordings).
From 2,986 marked series in 132 recordings, 95 were blocked, 185 lacked
history, 116 lacked a next mark, 43 faced a blocked mark and 965 were
outside the lag window. Unmarked periods do not establish silence.
The scores condition on the future lag and supplied labels. They are
unsuitable for live source identification.

Separate code rebuilt the source times, barriers and forecasts with
decimal clocks and rational losses. It reproduced the 1,582 decisions,
the switch budgets, the local counts, the disjoint bounds and the
four-exchange threshold. The dates were already studied. This reproduces
the arithmetic on overlapping data. A biological test needs independent
localization of at least three callers, tracking through the next start,
and a sampling rule fixed before examining the turn sequence.
