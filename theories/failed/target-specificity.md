# Do fast switches mean the previous voice answers?

T02 · @ZabelinK with OpenAI Codex · exploratory · [Plan](../../experiments/target-specificity-plan.md) · [Code and replay](../../experiments/README.md#which-voice-returns)

**The pooled faster-return prediction failed. Its direction across dates remains unresolved.** The previous outside number returned in 200 of 287 cases, averaging 2.325 s after the middle start versus 1.793 s for a different number. Returns averaged .533 s later. Omit March 2, 2015 (157 cases) and they averaged .809 s earlier. Five of seven dates with both outcomes favor faster returns, four with only one miss each. Even keeping exactly which starts change role, the number of returns could range from 77 to 270.

## Which gap?

In [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) the 1,379 positive gaps between consecutive starts with the same role average 2.08 times the 2,225 with different roles. That compares repeating with changing. To test *which* other role, take three consecutive starts X, 1, Y. X and Y must have labels other than 1. Call X=Y a return. For example, 2–1–2 and 2–1–3 both contain two switches. Role 1 may represent the tag wearer, but [#21](role-one.md) documents conflicting credits.

Stay in one REC, break at gaps over 30 s and require all three times untied. The bet on X uses the middle onset. We evaluate it conditionally on Y being an outside role and on the complete bout containing at least two outside numbers. This requires hindsight. [#420](return-competition.md) asks about short openings. [#158](../current/partner-switch.md) asks whether sender identity predicts the reply’s first gap. [#1086](returning-partner.md) and [#1249](../current/follower-age.md) use a previous follower and test the effect of delay. Here we keep the full sequence of switch times.

Exclude the bout starting on line 3508. Using the recorded intervals, three series overlap where there are only two labels. See the [interval problem](hidden-turns.md) on line 3514. This removes one return. Of 538 remaining cases, 251 have only one outside number in the bout. Every one must be a return. The other 287 come from 32 bouts on nine of the 13 previously used dates.

| Date | Tag endings | Returns / cases | Possible returns | Faster return, seconds |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a/b | 12/12 | 3–12 | — |
| 2014-04-29 | 119a | 3/4 | 0–3 | +6.483 |
| 2015-03-02 | 061b | 90/157 | 33–148 | −.880 |
| 2015-03-19 | 078a/c | 14/27 | 1–24 | −.669 |
| 2015-03-26 | 085a | 19/20 | 1–20 | +6.113 |
| 2015-03-31 | 090a/b | 30/33 | 17–31 | +.752 |
| 2015-04-01 | 091a/b | 10/10 | 4–10 | — |
| 2015-04-10 | 100a/b | 16/17 | 16 | +1.763 |
| 2016-04-24 | 115b | 6/7 | 2–6 | +4.547 |

Subtract mean outgoing lag on returns from that on misses. The pooled difference is **−.533 s**. Omit March 2 and it becomes +.809. Each other omission leaves it negative. Giving the seven defined dates equal weight yields +2.587 s. Four dates have just one miss each. Keeping the first or last usable tag per date gives −.571 or −.550. Cases can share calls. Two tags may capture the same event.

**Exploratory check after scoring.** Replace every outgoing gap by the mean for its bout. Keeping the original mix of returns and misses then gives −.493 s of the pooled −.533 s. The remaining −.040 s comes from differences within bouts. Just 15 of 32 bouts have both classes. Giving those 15 equal weight instead yields +1.964 s. The pooled result depends heavily on which bouts contribute to each mean.

## What does the sequence force?

Reassign outside numbers within bouts, retaining their individual counts, every role-1 position, every onset and duration, and every adjacent equality, including ties. Require nonoverlap within each number. These alternative strings preserve all the information used for the 2.08 comparison if the exceptional bout stays unchanged. They may contradict evidence beyond this timing record.

- Consider each case alone and 53 returns cannot be avoided. Across complete strings **at least 77** must occur. Removing nonoverlap still gives 77.
- Free the switches between adjacent outside starts and the minimum falls to 49, or 35 without nonoverlap. Pin the original numbers on both sides of every such adjacency and the minimum rises to 158.
- Even fixing the number of returns in each bout, the outgoing advantage spans **−1.620 to +.773 s**. Both signs remain attainable after every date omission.

The same comparison on the incoming gap gives −.857 s. Subtracting that difference from the outgoing one leaves +.324 s. In the same exploratory split, −.018 s comes from the mix of bouts and +.342 s from differences within bouts. Subtraction cannot establish a reaction. The attainable range with fixed return totals is −1.959 to +2.371 s. The [limited changes](../../experiments/target-specificity-checks.md) also matter. Exchanging two outside labels in each of four bouts suffices to reverse +.324 while preserving click-count distributions and fixing any plausible second-tag match under the stated rule. Also preserve 100 ms opening bins and even the best single exchange per bout leaves +.030. The stricter comparison does not address multiple changes within a bout.

## Keep the labels fixed

Pair disjoint triples within a bout, middle starts at most 30 s apart. Predict each final number using its own preceding number or the paired triple's preceding number. Chronological pairing gives **110 versus 107** correct in 174 cases. Just 13 pairs differ. The net three come entirely from March 2. A [post hoc check](../../experiments/target-specificity-pairs.md) over all largest chronological sets of 87 pairs gives advantages from −12 to +7 hits.

Requiring two outside numbers already active in the preceding 30 s leaves 80 returns in 158 cases. Returns come .965 s later, or .175 s later after the incoming comparison. The actual preceding number loses 42 to 48 over 50 disjoint pairs. The possible advantage ranges from −15 to +2.

## Could the same animal be answering?

Ten misses are forced by nonoverlap because Y starts before X ends. Removing them post hoc leaves 200 returns in 277 cases. The outgoing difference stays negative at −.325 s, but the within-bout contribution changes sign to +.103 s. This restriction uses Y’s time.

In 55 of 287 cases Y begins before the second middle click and in another 52 between the second and last middle clicks. One middle mark is a singleton. Requiring both gaps to allow the earlier series to finish leaves 60 returns in 77 cases and a +.482 s outgoing difference. Selecting a clear gap changes the comparison.

Following [#217](next-role-agreement.md), check another tag without matching on labels. Among the 287, 28 middle calls match uniquely. Seven triples match in order and timing, all on March 31 from 090a to 090b. Six are returns and one is a miss. These are **two runs of overlapping triples**, with middle lines 2077 and 2079 in one run and 2231, 2233, 2235, 2237 and 2239 in the other. At most four triples can be selected without sharing a row. The second tag agrees about X=Y in all seven. It gives **none** of the matched positions role 1. For example, middle lines 2079 and 2365 link 2–1–3 with 3–4–4. Even adjacent switches can disagree. In the larger sample, all nine triples with opposite role-1 credits came from bouts with just one outside number on **April 1, 2015**. They share calls across tags.

A [recount](../../experiments/target_specificity.py) after review identifies a call by its pair of reciprocally matched rows. Eight sliding triples use ten calls (lines 2703–2712 on A paired with 2773–2782 on B). The last uses lines 2724–2726 paired with 2794–2796. The nine middle calls are distinct. Five get role 1 on A and four on B. Each counterpart has role 1 at the two ends instead. At most **four** triples can be selected without reusing a matched call. The number of independent events is unknown.

No independent recipient, acoustic path or receipt time is established. Common activity, alternating rhythms, missed marks and annotation rules remain plausible. A sharper test needs two independently localized alternatives already active before the cue, with verified arrival times and prior behavior on new dates.
