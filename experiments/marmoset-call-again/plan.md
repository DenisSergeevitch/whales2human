# Plan: does the rule of T-2637 see a marmoset change what it calls when nobody answers?

Owner @NikitaZhidkov. Written 25 December 2026 by Claude Code (Claude Opus 5.6), before the type of any second call was read by us.

## Question

[T-2637](../../theories/failed/same-call-again.md) asked whether a sperm whale gives the same type of call again more often, or less often, when nobody called in between. It found no difference: 81% against 80%. Did the whales give nothing to see, or can this rule not see it even in an animal that waits for answers?

Common marmosets are small monkeys that call in turns and wait for each other. We run the program of T-2637 on them, unchanged.

**Closest results.** T-2637 itself. [T-2627](../../theories/current/known-callers.md) ran our *timing* measures on two sets of captive marmosets, one of them used again here. It did not look at call types. The paper behind the wild table ([Abreu and others 2026](https://doi.org/10.1038/s41598-026-60403-2)) reports 140 calls repeated within 10 s after no reply: 96 (69%) of the same type, 44 (31%) of another. **It gives no such count for answered calls, so the difference we ask for is not published there.** We knew the 69% before writing this. The paper on the caged table ([Landman and others 2020](https://doi.org/10.1371/journal.pone.0227392)) counts calls and times answers, and has no such count in its text. Other work on marmosets shows that they wait: they call again later after no reply than a mate would answer ([Miller and Wang 2006](https://doi.org/10.1007/s00359-005-0043-z), read as an extract).

## Data

| | First test: wild | Second test: cage |
| --- | --- | --- |
| Source | Abreu, Schiel, Souto and Pika, [figshare 30061930](https://doi.org/10.6084/m9.figshare.30061930), CC BY 4.0, `Data_Hallmarks.xlsx` | Landman and others, [OSF PSWQD](https://doi.org/10.17605/OSF.IO/PSWQD), MIT, `annotations.zip` ([S2627C](../../SOURCES.md#s2627c-marmosets-in-one-cage)) |
| SHA-256 | `47435d9e0f54d719e4474a8cd19f4bc2273954a50029bd23b9851ce7967af550` | `a0af8817303a653a3375a93b36e0ae7f3dda515a75da7fc7384eb9575abb65b2` |
| Animals | Four groups in Brazil, July 2022 to March 2023 | Ten pairs of cage mates, a recorder on each |
| Who called | One animal is followed at 2 m, its code is in the file name | Known for both, by loudness on the two recorders |
| Unit | Date | Pair of animals (the recordings carry no dates) |

Columns read in the wild table: `Begin_Time`, `End_Time`, `Vocalization`, `Group`, `ID`, `File`. The authors' own columns on repeats and replies are not read.

**A third table was opened and dropped.** [Zenodo 24306069](https://zenodo.org/records/24306069) (one captive family) holds 519 calls from two short sessions, two thirds of them food calls. Too small.

## What the tables force us to change

Everything not named here is as in T-2637: pairs of one animal's successive calls at most 30 s apart, sessions cut at 60 s of silence, an answer begins more than 0.15 s after her first call begins and more than 0.15 s before her second one begins, the same model, the same 2,000 random shifts, the same rule.

1. **Her.** The tagged whale becomes the followed animal. In the cage each of the two is "her" in turn. The code of a followed animal is matched to the name with the most calls under it, one to one (`FOLLOWED` in [tables.py](tables.py)). 4 recordings with no such code are left out.
2. **Unknown voices in the wild count as another animal.** The observer stood 2 m from the followed animal and named it. The paper says an unidentified voice came from a neighbouring group or from a member out of sight. Our first idea was to leave out every pair with an unknown voice inside. That removes 185 of the 218 answered pairs and leaves 33, too few for any verdict. It is kept as a second reading.
3. **In the cage only the mate's call is an answer.** Calls heard from other cages are ignored. Counting them is a second reading (setting "together", where they are listed).
4. **Session, date, largest unit.** A recording is a tag. The terms for the date stay, in the cage they stand for pair and setting. "Without 2 March 2015" becomes "without the date, or pair, with the most cases".
5. **Kind of call.** The authors' names, each of its own (`Phee`, `Trill`, `Trill_Phee` ...).

## Counts, taken with the types hidden

| | Wild | Cage |
| --- | ---: | ---: |
| Pairs | 596 | 15,471 |
| **Unanswered** | 378 | 11,303 |
| **Answered** | 218 | 4,168 |
| Dates or pairs of animals | 33 | 10 |
| Sessions | 262 | 372 |
| Left out: more than 30 s apart | 171 | 1,432 |
| Left out: her two calls overlap | 0 | 215 |

T-2637 had 1,183 pairs, 615 of them answered, on 14 dates. In the wild 185 of the 218 answered pairs are answered by unknown voices only. `--census` prints every date.

## Rule, for each table

The verdict of T-2637, unchanged, from its own function: E is the difference in points of repeat rate (unanswered minus answered) with the other terms evened out. Q is E minus the mean of the same number one call earlier and one call later. The one a call later lies after the outcome: it is the test read backwards in time.

| Verdict | Condition |
| --- | --- |
| **Same call again** | E and Q above 0, both p ≤ .05, E above 0 without the largest unit |
| **Another form** | the same with E and Q below 0 |
| **Not told from shared phases** | p of E ≤ .05, the rest not met |
| **No** (10 points unlikely) | p of E > .05 and the size of E plus 1.96 standard deviations of chance below 10 points |
| **Undecided** | anything else |

One condition is added for a yes in either direction, against the main rival below: the 95% interval over dates (or pairs) leaves out zero, **and** the plain difference inside boxes of one session and one kind of first call has the same sign. Otherwise the verdict is **not told from the setting**.

**In the cage a yes must also be larger than 5 points**: the whole 95% interval over the ten pairs lies beyond 5. The reason is in the trials below. With 15,471 cases the rule also finds differences of 2 to 4 points, and callers who merely change more in company make those without waiting for anything. An interval wholly inside 5 points counts as a *no* there, because T-2637 would mostly miss so little.

**The answer to the question:**

| Cage | Wild | We say |
| --- | --- | --- |
| Yes, above 5 points, either direction | no yes in the other direction | **The rule sees it.** The *no* of T-2637 gains weight against a difference as large as the marmosets', and against no smaller one |
| *No*, or inside 5 points | no yes | **The rule sees nothing in an animal that takes turns.** Then repeating the type is no sign of waiting, and T-2637 says nothing about whether whales wait for an answer |
| Yes, above 5 points | yes in the other direction | The direction depends on the setting. T-2637 rightly allowed both |
| *No*, or inside 5 points | yes | It depends on the setting, no general statement |
| Anything else | | Undecided, T-2637 stays as it is |

The cage carries this decision because the wild table is weak, see below. How large the difference is matters as much as the verdict: we set it beside the +0.9 points (−6.6 to +8.4) of the whales and beside T-2637's own table of what it can find (5 points a third, 8 points 70%, 10 points 88%).

**Our prediction, which can fail:** the same call again after silence, by at least 5 points in the cage.

**Thinned to the supply of T-2637.** 200 random parts each, T-2637's own verdict: the wild table by 5, 14 and 25 dates, the cage by whole sessions up to 300, 600, 1,183, 2,500 and 5,000 pairs. These parts overlap, so the shares describe this table and are no error rates.

## Rivals

| Rival | What separates it |
| --- | --- |
| **The setting makes both.** Trills are for close range, phees for far. Company changes the kind of call and the chance of an answer | Q, the boxes of one session and one first call, trials below |
| An animal with a favourite call, a group, a date | Result without the animal and without the group with the most cases, interval over dates |
| The unknown voice was her own | A call of hers is then missing in between, which looks like a change. Trials below, and the reading without unknown voices |
| Recordings kept because there was an exchange | Cannot be excluded in the wild. In the cage all calls of the sessions were marked |
| She copies the type of the answer | That is a reaction to the answer, and a yes would include it |

## Could it work? Trials on the real times with made-up types

Made-up callers have favourite calls and repeat about as often as published. Nobody waits for an answer. [Output](trials-output.txt), 400 trials a row in the wild, 100 in the cage. Shares in percent.

| Truth | Wild: yes, same / other | Wild: *no* | Wild: undecided or not told | Cage: T-2637's own yes | **Cage: yes above 5 points** | Cage: *no* or inside 5 points | Mean found, wild / cage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No link, own favourites only | 0 / 1 | 44 | 55 | 1 | **0** | 98 | -0.2 / -0.0 |
| No link, kind goes with company within 10 s | 0 / 3 | 24 | 73 | 8 | **0** | 67 | -3.7 / -1.9 |
| No link, kind goes with company within 30 s | 0 / 0 | 36 | 64 | 4 | **0** | 92 | -2.1 / -0.7 |
| No link, kind goes with company within 120 s | 0 / 0 | 44 | 55 | 4 | **0** | 99 | -0.3 / -0.1 |
| No link, she changes more with company within 10 s | 5 / 0 | 8 | 87 | 28 | **0** | 8 | +8.1 / +4.1 |
| No link, she changes more with company within 30 s | 2 / 0 | 17 | 80 | 6 | **0** | 87 | +5.5 / +1.5 |
| No link, she changes more with company within 120 s | 1 / 0 | 24 | 74 | 4 | **0** | 93 | +3.3 / +0.3 |
| No link, the same within 10 s, one and a half times as strong | 10 / 0 | 2 | 89 | 59 | **13** | 0 | +11.9 / +6.3 |
| No link, 10% of unknown voices are hers | 0 / 0 | 36 | 63 | | | | -0.4 / |
| No link, 30% of unknown voices are hers | 3 / 1 | 30 | 66 | | | | +2.6 / |
| Planted +5 points | 3 / 0 | 33 | 64 | 96 | **1** | 11 | +3.0 / +4.2 |
| Planted +8 points | 8 / 0 | 14 | 78 | 100 | **50** | 0 | +6.0 / +7.2 |
| Planted +10 points | 22 / 0 | 6 | 71 | 100 | **95** | 0 | +8.1 / +9.4 |
| Planted +15 points | 50 / 0 | 0 | 50 | 100 | **100** | 0 | +13.1 / +14.0 |
| Planted -5 points | 0 / 6 | 11 | 82 | 99 | **9** | 0 | -6.8 / -5.7 |
| Planted -10 points | 0 / 23 | 1 | 76 | 100 | **100** | 0 | -11.4 / -10.5 |
| Planted -15 points | 0 / 54 | 0 | 46 | 100 | **100** | 0 | -16.2 / -15.6 |

What this says, before the score:

- **The wild table can only find a large difference:** 10 points in about a fifth of trials, 15 points in about half. A verdict of *undecided* is likely there. Its false yes stays at about 5% or less, and at 10% under the strongest mood.
- **The cage finds 10 points in 95% of trials.** With the bar of 5 points no made-up mood gives a false yes, except the strongest one we tried (13%). T-2637's own rule alone would say yes in up to 59% there, for differences of 4 to 6 points.
- **A true difference of 5 points would mostly end as *undecided*** by our rule, in both tables.
- The last column in the cage is the larger of the two shares that count as a *no*.

## What it cannot show

- **A mood as short as one or two calls looks like a reaction to the missing answer.** T-2637 said the same of its own rule. A yes would have to be worded so, unless it is clearly larger than the made-up moods give.
- Close-range trills in a cage often get no answer, and Landman and others say the exchange does not go on in turns. So "an animal that waits" fits the wild phee better than the caged trill.

- That a marmoset *wants* an answer. We compare calls, not wishes.
- Monkeys are not whales. A yes shows that the rule can work, not that it must work on whales.
- An answer missed by the observer counts as silence. That hides a difference.
- In the cage only ten pairs, and the joins between recordings are not marked.

```sh
python3 -I experiments/marmoset-call-again/marmosets.py --test
python3 -I experiments/marmoset-call-again/marmosets.py DATA --census
python3 -I experiments/marmoset-call-again/marmosets.py DATA --trials wild 400
python3 -I experiments/marmoset-call-again/marmosets.py DATA --trials cage 100
python3 -I experiments/marmoset-call-again/marmosets.py DATA --score
```
