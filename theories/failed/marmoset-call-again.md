# T-2843 · The rule of T-2637 finds no difference in caged marmosets that answer each other

**We ran the rule of [T-2637](same-call-again.md) on small monkeys that call in turns. It said *no*, as it did for sperm whales.** In ten caged pairs of marmosets, silence instead of a call from the mate changed how often a caller gave the same kind of call again by **−1.6 points** (95% interval −4.0 to +0.8). Our own prediction, at least 5 points more repeats after silence, failed.

**So the *no* for sperm whales does not tell us whether they wait for an answer.** Animals that do answer each other give the same picture. It is no evidence that whales wait, either.

**The test was weaker than its plan says.** It would have found a gap of 10 points between *all* answered and *all* unanswered pairs in 95% of trials. But the rule calls a pair answered when anybody calls in between, and most such calls come by chance. Only about one answered pair in seven holds a real quick answer. If callers react to those alone, our planned *yes* was out of reach: a planted reaction of 50 points never gave one. **So this page does not say that a missing answer changes little.** Reactions to real quick answers below 30 points stay open. *(Checked after the score, [details](#how-many-answers-are-real).)*

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2843](https://github.com/DenisSergeevitch/whales2human/pull/2843) · 25 December 2026 · check of our own test · corrected the same day after a [review](#changed-after-review) · [plan, public before the score](https://github.com/NikitaZhidkov/whales2human/blob/3071adec07fa9c2a48572ae394e680841cd41e91/experiments/marmoset-call-again/plan.md)

## Why ask

T-2637 asked: after a call that nobody answered, does a sperm whale give the same type again more often, or less often? It found 81% against 80%. Such a *no* weighs something only if the rule can say *yes* where animals do wait for each other. Marmosets answer each other's calls within seconds.

The paper behind our wild table reports that marmosets without a reply gave the same call again in 96 of 140 cases and another one in 44 ([Abreu and others 2026](https://doi.org/10.1038/s41598-026-60403-2)). It does not say how often they do so after a reply. We found no published comparison, after a short search.

## Result

A *pair* is two calls in a row of one animal, at most 30 s apart. It is *answered* if another animal starts a call in between.

| | Wild, one animal followed | **Cage, both callers known** | Sperm whales, T-2637 |
| --- | ---: | ---: | ---: |
| Pairs | 596 on 33 dates | 15,471 from 10 pairs of animals | 1,183 on 14 dates |
| Same kind again, unanswered | 230 of 378 (61%) | 5,936 of 11,303 (53%) | 459 of 568 (81%) |
| Same kind again, answered | 131 of 218 (60%) | 2,676 of 4,168 (64%) | 492 of 615 (80%) |
| **Difference, other things evened out** | **−1.8** (−9.0 to +5.4) | **−1.6** (−4.0 to +0.8) | +0.9 (−6.6 to +8.4) |
| p against the others' calls moved in time | .47 | .48 | .40 |
| The same, one call earlier / one call later | +3.8 / +7.8 | −1.1 / +1.1 | +0.3 / −1.6 |
| Planned verdict | *no* | ***no*, inside 5 points** | *no* |

**The cage carries this result.** The wild table was too small from the start: it finds a true gap of 10 points in only a fifth of trials. Its *no* speaks against 10 points and leaves smaller gaps open.

**Do these animals answer at all?** Yes *(checked after the score)*. Within 1 s after a caged marmoset's call the mate called 1,741 times, against 1,030 with the mate's calls moved in time. In the wild it is 158 against 58.

**Where do 53% and 64% come from?** From the length of the silence, not from the answer. The shorter the silence, the less room for anybody to call in it, and calls that follow within 1.5 s are often of another kind (36% the same). Such quick runs are 42% of the unanswered pairs in the cage. Without them it is 4,227 of 6,554 (64%) against 2,517 of 3,870 (65%), −1.1 points (−2.6 to +0.4). With the mate's calls moved in time the same plain gap appears: −5.9 instead of −6.4.

## How many answers are real?

"By chance" means: the others' calls moved to other times of the same recording.

| Pairs with a call of another animal in between | Counted | By chance |
| --- | ---: | ---: |
| Cage | 4,168 | 3,809 |
| Wild | 218 | 194 |
| Sperm whales, T-2637 | 615 | 642 |
| **Cage, within 1 s after the end of her call** | **1,461** | **869** |

**In the cage about 600 of the 4,168 answered pairs (14%) hold a real quick answer.** We planted a reaction to those alone into the real calls, 100 trials each:

| After a real quick answer she repeats | Planned *yes*, above 5 points | T-2637's own rule says *yes* |
| --- | ---: | ---: |
| 10 points less often / more often | 0% / 0% | 0% / 83% |
| 20 points less often / more often | 0% / 0% | 48% / 100% |
| 30 points less often / more often | 0% / 0% | 100% / 100% |
| 50 points less often | 0% | 100% |
| 60 points less often, near the most possible | 29% | 100% |

T-2637's own rule has no bar of 5 points, and it said *no* in the cage. So the cage does speak against a reaction to real answers of 30 points or more. Smaller ones stay open. (The 83% is unsure: the reviewer's program gives 48%.)

**In the whale table the total is what chance gives, but the timing is not.** Another whale's coda begins 0.15 to 1 s after the *start* of hers in 253 pairs, against 146 by chance (123 to 172). From 1 to 2 s it is 84 against 172, from 2 to 3 s 68 against 168. So the early ones are more than coincidence. Whether they are answers or two whales calling together is open, see [T-2357](answering-alone.md).

## What stays open

| Question | What we have |
| --- | --- |
| **Only quick answers**, within 1 s, count | Cage: −1.6 (−6.5 to +3.3), 1,468 such pairs, 865 by chance (seven of them are not "answered" by the main count). So two in five are real, and a gap of about 16 points for those would still fit |
| **The wild phee**, the long call for animals far apart, the clearest case of waiting | +6.6 (−5.5 to +18.6), 285 pairs. Open. In the cage most calls are trills, and trills there often get no answer |
| **The wild twitter** | The same again in 8 of 61 after silence and in 21 of 46 after an answer, −31 points (−54 to −9), p = .03. One of ten such parts of the two tables, so a lead at most |
| **Does the kind of the answer matter?** | Cage: no more than chance gives. Wild: after an answer of the same kind +9.9 (−1.0 to +20.8), p = .06. Open |

These four rows were chosen after the score.

## Checks

**Planned**

- *Unknown voices.* In the wild most answers (185 of 218) come from animals the observer could not name. We count them as another animal, because the microphone was held 2 m from the followed animal, and the paper says unknown voices came from neighbours or from members out of sight. A call of hers may still have been marked unknown. In made-up trials before the score, 10% of such mistakes gave no false *yes* and 30% gave 4%. Without them only 33 answered pairs are left: −7.1 points (−28.2 to +14.0), "not told from shared phases".
- *One animal or group.* Without the animal with the most pairs −2.6, without its group −4.7, both undecided. Every named animal and not only the followed one: −1.6, *no*.
- *The three settings in the cage:* +0.2, −2.5 and −3.0, each *no*. Counting calls from other cages as answers: +1.3 (−1.2 to +3.9), p = .03, "not told from shared phases".
- *Thinned to the size of T-2637.* Random parts of the cage with 1,183 pairs say *no* in 70% of 200 draws, *undecided* in 23%, *yes* in 4% (in a separate run of this step 74, 22 and 2%). Fourteen wild dates say *undecided* in 93%. There was no difference to lose, so this does not show how small a table would still see one.

**After the score**

- A second program without shared code, reading the files on its own, counts the same pairs and repeats. Like with like: −1.3 points in the cage, p = .14.
- With a gap of 10 points planted into the real caged calls the planned rule finds it in all of 40 trials, in both directions. In the wild it misses +10 points every time and finds −10 in 39 of 40.
- Leaving out any one of the ten caged pairs gives −2.2 to −0.8.

**False yes, measured before the score.** Made-up marmosets without any link gave a *yes* in up to 10% of wild trials and up to 13% of caged ones, both in the strongest mood we tried, usually far less. The plain rule of T-2637, without the bar of 5 points that we added for the cage, would have said *yes* there in up to 59%: a caller who changes more in company looks like one who minds the silence. T-2637 named this weakness too.

## What it means for the whales

- **T-2637 stands as counted, but says less than it seems to.** Its *no* is about any other whale's coda in between. It cannot be read as "sperm whales do not care about an answer".
- **It is no evidence that whales do wait.** The rule is silent on this, in both directions.
- Other pages that ask whether an answer changes the next call should first count how many "answers" chance alone would give, and when they come. A total equal to chance can hide an excess early and a lack later.

## Limits

- Marmosets are not whales. A rule that sees nothing in marmosets could still work elsewhere.
- Only the kind of call is compared. A marmoset may call again louder, longer or sooner. We did not test that.
- We know that these animals answer. That they *wait* for an answer is taken from other work ([Miller and Wang 2006](https://doi.org/10.1007/s00359-005-0043-z), read as an extract).
- **Who called is not certain in the cage.** The authors checked their method with more microphones in the room: the two agreed in 87% of cases.
- **In the cage only trills were shown to be exchanged.** The authors found no rise in other calls after the mate's. 8,401 of our 15,471 pairs begin with a trill. For them alone the gap is −1.2 (−4.0 to +1.6).
- **Which animal was followed in the wild is our inference.** We matched the code in each file name to the animal with the most calls. For three of 17 codes another animal has more, though the match as a whole is the best possible. The reading with every named animal does not need it (−1.6).
- The wild recordings were kept because marmosets could be heard well in them. The caged recordings were joined end to end by their authors, at places not marked. Ten pairs of animals are few.
- **The program stopped in its last step**, the thinning, after all verdicts were printed: a small part of the table can come from one pair of animals only. We mended that line, ran this step alone and then the whole score once more. The first 154 lines, with every verdict, came out the same.
- A third table named for this test, [one captive family](https://zenodo.org/records/24306069), was too small (519 calls). The caged table took its place before any score.

**Next decisive test.** Calls played back or withheld by an experimenter, so that answers are real and not coincidence. For whales: first find out whether the codas that begin within a second of hers are answers. T-2637 without the calls begun during hers gives +0.1 points (−5.4 to +5.6).

## Changed after review

**[Review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/2843#pullrequestreview-6508466873)**, answered on 25 December 2026. He recounted the wild marmosets and the whales with separate code and got the same counts. The cage he could not check, because the host refuses automated downloads. No number changed.

- **Calls added.** [17,588 calls](../../experiments/marmoset-call-again/cage-kinds.csv.gz) of the ten caged pairs in all three settings, with pair, setting, animal, start, end and kind, under the authors' [MIT notice](../../experiments/marmoset-call-again/cage-kinds-LICENSE.txt). From this table alone the program gives 5,936 of 11,303, 2,676 of 4,168 and −1.6 points (−4.0 to +0.8) ([output](../../experiments/marmoset-call-again/cage-table-output.txt)).
- **Title narrowed.** It said that a missing answer "hardly changes which call comes next". That is wider than our own check allows, because only about 14% of the answered pairs hold a real quick answer. The title now names the result of the rule.

**A second agent.** On 25 December 2026 a second agent of the same model recounted both tables from the plans with a program of its own and got the same pairs, effects and verdicts. It also found faults in our reading.

- **Wrong, now removed:** we had written, here and on the page of T-2637, that the whales' 615 answered pairs are no more than coincidence. The total is, the timing is not. Our count had started at the end of her coda and so missed codas begun while she was calling.
- **Too strong:** the 95% stood alone. It is about all answered pairs, not about real answers.
- **We had said that the coincidence count was found after the score. For the marmosets that is not true.** We had these counts (218 against 193, and 4,168 against 3,812) 72 minutes before the plan went public and failed to mention them there. The kinds of call were still hidden then. The whale count came after the score.
- **Added:** the quick runs of calls, three limits, and where the licence is stated.
- **Not changed:** the reviewer doubted the 2 m, because the paper's ethics note says "a minimum distance of 2 m". Its methods say "The microphone was positioned 2 m away from the focal animal".

## Data and replay

Wild: [S2843M](../../SOURCES.md#s2843m-wild-marmosets-calling-in-turns), data by Filipa Abreu, paper by Abreu, Schiel, Souto and Pika 2026. Cage: [S2627C](../../SOURCES.md#s2627c-marmosets-in-one-cage), Landman and others 2020, MIT. Whales: [S19A](../../SOURCES.md#s19a-retagged-deployment). [SHA-256](../../experiments/marmoset-call-again/input.sha256). The caged calls are in this repository as [one table](../../experiments/marmoset-call-again/cage-kinds.csv.gz). The wild rows are not.

`DATA` holds `marmoset-hallmarks-2026/Data_Hallmarks.xlsx` and `marmoset-pairs-osf-pswqd/annotations.zip`. `TABLE` is the table of T-2637. Python 3.11+, NumPy, and SciPy for `check.py` and the two `review` programs.

```sh
python3 -I experiments/marmoset-call-again/cage_table.py --score      # the cage result, no download needed
python3 -I experiments/marmoset-call-again/marmosets.py --test
python3 -I experiments/marmoset-call-again/marmosets.py DATA --census
python3 -I experiments/marmoset-call-again/marmosets.py DATA --trials wild 400
python3 -I experiments/marmoset-call-again/marmosets.py DATA --trials cage 100
python3 -I experiments/marmoset-call-again/marmosets.py DATA --score
python3 -I experiments/marmoset-call-again/marmosets.py DATA --thin
python3 -I experiments/marmoset-call-again/check.py DATA
python3 -I experiments/marmoset-call-again/posthoc.py DATA
python3 -I experiments/marmoset-call-again/posthoc2.py DATA
python3 -I experiments/marmoset-call-again/quick.py DATA
python3 -I experiments/marmoset-call-again/whales.py TABLE
python3 -I experiments/marmoset-call-again/corrections.py DATA TABLE
python3 -I experiments/marmoset-call-again/review_check.py DATA 1000
python3 -I experiments/marmoset-call-again/review_attack.py DATA TABLE
```

Outputs lie beside the programs: [score](../../experiments/marmoset-call-again/score-output.txt), [thinned](../../experiments/marmoset-call-again/thin-output.txt), [second count](../../experiments/marmoset-call-again/check-output.txt), [checks](../../experiments/marmoset-call-again/posthoc-output.txt), [silence and answers](../../experiments/marmoset-call-again/posthoc2-output.txt), [quick answers](../../experiments/marmoset-call-again/quick-output.txt), [whales](../../experiments/marmoset-call-again/whales-output.txt), [trials](../../experiments/marmoset-call-again/trials-output.txt), [after the review](../../experiments/marmoset-call-again/corrections-output.txt), [reviewer's recount](../../experiments/marmoset-call-again/review_check.txt) and [attacks](../../experiments/marmoset-call-again/review_attack.txt).
