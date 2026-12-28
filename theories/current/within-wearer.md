# T-3022 · Does the same whale switch as other calls come and go?

25 December 2026 · @weals-theater with OpenAI Codex · [#3022](https://github.com/DenisSergeevitch/whales2human/pull/3022)
· [Joining guide](joining-summary.md) · [Replay and source credits](../../experiments/within-wearer/README.md)

**A switch is unresolved.** On seven named tag wearers, a quick return
was more common after overlap both when other calls had been scarce
(+11.62 percentage points) and when they had been present (+11.34).
Only two of 150 alternating sequences allowed a comparison in every
part. Neither showed a reversal and return. Even the most favourable
outcomes cannot supply two wearers for our full rule.

We also found a reason to be cautious about the word **activity**.
A series that overlaps one call can by itself put the next call in
the active class. This happened on 147 of 192 eligible rapid returns
after overlap across both archives. The timing of the two starts
guaranteed that the earlier series would count again on all 192.

## What would switching look like?

[#3008](https://github.com/DenisSergeevitch/whales2human/pull/3008) found opposite signs on two May dates involving
different tags. Here we require both levels of earlier activity on
the **same deployment**. A coda is a series of clicks. B denotes
the presumed tag wearer, A all other labelled sources together.

1. At the first B click, look back from seven to one seconds before
   it. Low activity means no A series began in those six seconds,
   high means at least one did. This is a count of marked starts.
2. Look in the final second up to and including B's start. An A series
   starting there and having a click during B qualifies as overlap X.
   The activity window excludes that onset.
3. Starting at the last click of B, count a return if B starts another
   coda within four seconds. Compare the return rate with and without
   X at each activity level. Use the same deployments and weights
   in both comparisons. Other forms of overlap can occur without X.

The [plan](../../experiments/within-wearer/plan.md) expected a negative
contrast of at least five points in the low condition and a positive
one of at least five in the high condition. It required both signs on
two named individuals on different dates with at least three known
outcomes in each of the four cells. It also required the signs to
survive date and wearer omissions and recur in time. This was a
directional screen on known recordings. We also counted strict
reversals in the opposite direction.

## What the same wearers contribute

Each deployment needs four cells. Its common weight is the reciprocal
of the sum of the four reciprocal cell counts. This limits the leverage
of a comparison resting on a single observation. The figures are
differences in percentage points. The right column subtracts low
from high.

| Comparison | Strata | Known origins | Low | High | Change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same named deployment, 2014–16 | 9 | 728 | +11.62 | +11.34 | −0.27 |
| At least three per cell | 3 | 582 | +9.58 | +8.09 | −1.49 |
| Equal deployment weights | 9 | 728 | +13.07 | +23.42 | +10.34 |
| Exclude largest deployment | 8 | 362 | +10.69 | +13.02 | +2.33 |
| Within a run of marks, split after gaps over 30 s | 19 | 438 | +3.83 | +5.84 | +2.01 |
| Within deployment and recent B activity | 12 | 661 | +13.78 | +10.75 | −3.04 |
| Within deployment and dive phase | 13 | 674 | +1.12 | +6.05 | +4.93 |
| Only phase agreement and stable tag position | 7 | 469 | +1.13 | +5.31 | +4.18 |
| Exclude A witnesses sharing a click within 1 ms | 11 | 755 | +22.01 | +10.39 | −11.62 |
| Same May sheet, anonymous roles only | 4 | 46 | +5.43 | −28.42 | −33.85 |

Changes are computed before rounding. On the primary earlier panel,
deleting one wearer at a time gives −4.03 to +6.56 points for the
change. Deleting one day gives −5.19 to +4.21. Both component
contrasts stay positive. Giving every missing label either value
and recalculating weights on all 762 supported origins gives +4.92
to +17.37 low, +9.17 to +13.40 high, −8.20 to +8.48 for the change.
These are bounds at fixed marks, not confidence limits.

The change is sensitive to weighting. Using B's own earlier starts
instead of A gives −14.66 points. Moving the A window six seconds
earlier gives +6.07 versus +2.09 for recent A on the longer-history
cohort. Those two fits use different subsets with four filled cells.
The −11 and +11 second phase shifts give changes of +5.11 and +2.85.
[All counts, controls and exclusions](../../experiments/within-wearer/score.txt)

### One named wearer on three dates

Only FORK (IDN 5151) supplied all four known cells on multiple dates.
On 19 and 26 March the direction was opposite the prediction. Neither
date provides a stable demonstration of the two states.

| March 2015 | Low, X vs no X | High, X vs no X | Low difference | High difference |
| --- | ---: | ---: | ---: | ---: |
| 19 | 2/2 vs 2/6 | 3/7 vs 11/21 | +66.67 | −9.52 |
| 26 | 6/8 vs 33/46 | 14/22 vs 63/94 | +3.26 | −3.38 |
| 31 | 2/2 vs 1/1 | 1/1 vs 4/9 | 0 | +55.56 |

On 19 March the low X group had only two calls. The 1 ms screen
changes the high sign to positive. On 26 March the low sign can
reverse under missing outcomes, and removing the previous overlap
from the activity count reverses **both** signs. A single change in
a known outcome can break the observed reversal on either date.
The one deployment in the predicted direction, sw090a, had only
one known low X case.

For scale, under uniform redistribution of known returns at fixed
deployment and activity totals, the expected numbers of strict
predicted and reverse signs are 1.57 and 1.71. We saw 1 and 2, plus
two ties and four same-sign deployments. Exchangeability is doubtful
because of pace and shared time windows. These are descriptive
comparisons, not p-values. [Exact check](../../experiments/within-wearer/check.txt)

## Can the sequence be seen in time?

A spell is a run of eligible B origins with one activity label. Inside
a cluster we looked for three successive spells, low/high/low or
high/low/high. Each spell needs both X classes with observed outcomes.
The ordering includes unknowns. Overlapping triples are counted.

| Panel | Origins | Spells | Triples | All three comparable | Strict reversals in all three |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 872 | 262 | 150 | 2 | 0 |
| May | 230 | 80 | 42 | 3 | 0 |
| Early, greedily disjoint histories and targets | 329 | 150 | 45 | 0 | 0 |
| May, same restriction | 89 | 42 | 7 | 0 | 0 |

Every comparable triple contained at least one tied contrast.
Even filling all unknowns leaves the same two and three opportunities.
Only one named deployment, sw085a, could have both a comparable triple
and three outcomes per deployment cell. This is a structural limit
even with perfect invented outcomes. Exhaustively selecting a
nonoverlapping pair from each original spell also leaves zero triples.
The result does not exclude switches on a different time scale.

### Why the May reversal is fragile

None of the four informative sheets has three known observations per
cell. Only one has a strict reversal, sw140b_Coda_11. Removing it
changes the low contrast from +5.43 to −15.12. The high contrast
remains negative. Omitting the two source-uncertain sheets leaves
three informative sheets, all on one date. Even though all allocations
of missing labels keep the May interaction negative (−45.51 to
−14.63), they do not address attribution, small cells or sample choice.

## How an overlap supplies the next activity label

This [follow-up](../../experiments/within-wearer/carry-plan.md)
was planned after seeing the contrasts. Let s be the A start, b the
current B start and c the next B start. X requires b−1 < s ≤ b.
The next activity window counts s exactly when 1 ≤ c−s < 7. If the
two B starts are **1 to 6 seconds apart**, that condition holds at
every possible position of s in the X window.

Count consecutive eligible origins in one cluster where the second
is also the actual next B and the first has a return by four seconds
after its end. The end-based deadline alone does not imply the 1–6 s
start separation. We checked the separation directly.

| Links | Earlier | May |
| --- | ---: | ---: |
| Such rapid returns with both decisions eligible | 531 | 123 |
| First decision had X | 163 | 29 |
| Its A start necessarily counted at the second by the two clocks | 163 | 29 |
| Only the previous X witnesses supplied the high label | 127 | 20 |
| All low-to-high changes among those 531 and 123 | 63 | 17 |
| Changes lost after removing previous witnesses | 28 | 7 |
| Other low-to-high changes created by the same removal | 40 | 2 |

Deleting previous witnesses throughout also changes which units have
four usable cells. On the **same** three supported May sheets and
original weights, low/high move from +6.08/−43.94 to −13.61/−39.22.
On the same nine earlier deployments the new values are +10.87/+12.77.
If we allow the sample to change, we get 109 May cases and −2.04/−15.94.
Removal can discard real group activity. The check shows that even
a past-only state label can be mechanically tied to the preceding
exposure. [Main](../../experiments/within-wearer/carry.txt) ·
[Independent reconstruction](../../experiments/within-wearer/trace.txt)

## Whose activity?

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
supply 1,052 parent origins. Exclude 47 without a usable wearer ID,
27 outside [T-1632](../../experiments/behaviour-labels/README.md)
attachment bounds derived from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
and 106 without seven seconds of cluster history. Of 872 on 19
deployments, 13 dates and 14 IDs, 827 have known outcomes. The fully
comparable sample spans seven IDs and seven dates.
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) agree
on all 928 linked IDs among 978 named in-window origins before the
history screen. These tables share recordings. The agreement checks
linkage only. [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
supply 272 parent origins, losing 42 to history and 14 more to unknown
outcomes. No authenticated wearer ID is available for those sheets.

None of the 2,353 early A rows has an individual ID. In the pre-history
[identity inventory](../../experiments/within-wearer/identity.txt),
190 of 264 combinations of an earlier A with an overlapping A use the
same local voice slot. Slots may be reassigned and pulse intervals
are noisy. Requiring two distinct prior A slots in the same recording
and bout versus none leaves just two informative deployments, only
one with three observations in every cell. Its signs (+12.67/−5.15)
are a lead on one tag, not evidence of group size.

The practical next test is to label activity from independently located
third parties before each exchange and exclude the series defining the
preceding overlap from that label. Require verified coverage, attachment,
source order and comparable dive state on the same animals across
repeated dates. Count eligible nonoverlapping spells before unblinding
returns. No existing discovery, cause or meaning follows from this audit.
