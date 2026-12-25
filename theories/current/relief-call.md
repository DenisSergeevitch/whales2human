# T-2758 · A lapwing's call before she leaves the nest foretells that her mate takes over

**The planned test held.** After a call the male comes to sit in 34.5% of cases, after a silent departure in 12.2%. The hour, the pair's habits, her way of leaving and the last changes of duty explain about 5 of these 22 points. **17 points remain (13 to 22).** Pair by pair, he comes more often after a call than after silence in 54 of 63.

**It may only announce a mate who is already beside the nest.** Once the nest has been empty for 3 minutes, 4.5 points are left (1.2 to 7.7). We had asked for 5, so this question stays **undecided**. On made-up birds, a mate standing by (with a shared mood) and a mate who answers her and comes quickly both leave about that much. So the table cannot tell them apart. Nobody played calls to these birds.

**A small second test points the same way.** When a sandpiper answers its returning mate, it then stays away 2.3 h longer than that bird usually does. Without an answer it stays away a quarter of an hour less than usual. These are 28 cases with 10 answers, the same ones in which the authors found it.

These are birds, not whales. The use for this project is a table in which a call and a next move really go together.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2758](https://github.com/DenisSergeevitch/whales2human/pull/2758) · 24 December 2026 · [plan, public before the score](../../experiments/relief-call/plan.md) · [output](../../experiments/relief-call/output.txt) · [checks after the score](../../experiments/relief-call/after.txt) · [recount by a second agent](../../experiments/relief-call/check.txt)

## The question

Lapwings (*Vanellus vanellus*) share the nest. One bird leaves, and then either the mate sits down or the same bird comes back. [Sládeček et al. 2019](https://doi.org/10.1186/s12983-019-0306-0) filmed 63 pairs and noted for 5,033 departures whether the bird called in its last 5 seconds. They found that the male follows more often after the female's call, and published the table. They tested day and night apart and found the link in both. They also found that a *male's* call goes with fewer changes.

Their main model did not hold the hour, his last turn or the last changes of duty. So the call might only echo the past: he has been away long, it is his time of day, she calls more, and he would have come anyway. Or the pair has a lively hour, with many calls and many changes. We tested both.

## Result

3,367 departures of females, 1,385 with a call. No row was left out. Intervals are 95%, with the pair as the unit.

| Question, fixed before the score | Result | Verdict |
| --- | ---: | --- |
| 1. Does the call add to what the past tells? | +17.3 points (12.8 to 21.8) | **yes** |
| ... and in pairs the forecast has never seen? | better by 0.026 bits a departure (0.013 to 0.039) | |
| 2. More than a passing mood? Her departures within 20 min of the call ([half of them say little](#the-mirror-and-its-blind-half)) | +0.4 points (−4.4 to 5.1), against +18.8 at the call itself | **yes** |
| 3. Nest still empty after 3 min: does the call still tell? | +4.5 points (1.2 to 7.7) | **undecided** |

By the rule, questions 1 and 2 decide: **held**. Leaving out any one pair gives 16 to 18 points. Air temperature changes nothing (+17.2). Our counts match the paper: 719 changes after females, 478 of them after a call, 421 after a calling flight.

**A call is no promise.** After two calls in three he does not come. And when the *male* calls before leaving, the female takes over *less* often. The authors found this. It stays when the past is held (−11 points, −17 to −6). They think the male's call may be a warning about a predator. So "a call before leaving" has no single meaning, even in one species.

## The mirror, and its blind half

If a lively hour made both calls and changes, her call would also fit her departures just before and just after it. It does not fit them nearly as well. But the 1,742 close departures of question 2 are weaker evidence than their number suggests.

| Her call against | Cases | He took over there | Link |
| --- | ---: | ---: | ---: |
| her previous departure, at most 20 min earlier | 871 | 1.8% | −1.5 points (−3.9 to 0.9) |
| her next departure, at most 20 min later | 871 | 17.1% | +1.6 (−6.8 to 10.0) |
| her previous departure, at most 12 h earlier | 2,940 | | +1.1 (−3.3 to 5.5) |
| her next departure, at most 12 h later | 2,940 | | +3.8 (−1.0 to 8.6) |
| this departure, same 2,940 | 2,940 | | +17.2 (12.1 to 22.4) |

When he takes over, his whole sitting lies between two of her departures. Two of hers less than 20 min apart therefore almost never have a change between them, so the first row could hardly show a link. The second could, but its range is wide. The rows with 12 h hardly have this fault.

**The verdict survives it.** The reviewer repeated the trials on made-up pairs with the real sitting times. A shared mood without any link then passes as "held" this often:

| The mood lasts | 10 min | 20 min | 30 min | 1 h | 3 h |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Trials of the plan](../../experiments/relief-call/trials.txt) | 66% | 17% | 4.5% | 0% | 0.2% |
| [Real sitting times](../../experiments/relief-call/check.txt), two strengths | 44 to 65% | 12 to 23% | 5.5 to 6.5% | 0.5 to 2% | 0 to 0.5% |

## Is it about him, or about her?

Checked after the score. The authors had already seen that she stays away longer after a call when he does not come. That alone would give him more time to be first. So we counted arrivals for every minute in which the nest was empty.

| Minutes the nest has been empty | He comes, after a call compared with silence | She returns, after a call compared with silence |
| --- | ---: | ---: |
| 0 to 0.5 | 7.1 times as often (3.5 to 14.6) | 0.2 times |
| 0.5 to 1 | 7.0 (4.1 to 12.1) | 0.3 |
| 1 to 2 | 4.0 (2.9 to 5.5) | 0.5 |
| 2 to 3 | 4.9 (3.4 to 7.6) | 0.7 |
| 3 to 5 | 3.1 (1.9 to 5.6) | 0.9 |
| 5 to 10 | 1.3 (0.8 to 2.0) | 0.9 |

**Both.** The call foretells that he comes soon and that she does not come straight back. After about 5 minutes we see no clear difference (1.3 times, 0.8 to 2.0). A male who stands beside the nest, seen by her, would give the first rows of this table too.

**Can the 4.5 points after 3 minutes tell the two apart? No.** We [tried it](../../experiments/relief-call/check_late.txt) after the review on made-up pairs, 400 sets a row, each made to show about the 17 points found.

| Made-up pairs | Left after 3 min | 95% of sets | "Undecided" as here |
| --- | ---: | ---: | ---: |
| No link, he stands by and she calls | 0.0 | −4.2 to 4.3 | 43% |
| The same, and a weak shared mood | **+5.4** | 1.3 to 9.7 | 42% |
| He answers the call, as planned, and the same mood | +9.2 | 4.9 to 13.4 | 3% |
| He answers and comes as quickly as the real birds, and the same mood | **+4.4** | 0.4 to 8.5 | 59% |
| He answers and comes quickly, no mood | +3.8 | −0.1 to 8.6 | 64% |
| **The real table** | **+4.5** | | |

In the scenes of the plan our result, "undecided", came in 42% of sets with a male standing by and in 5% with an answer of this size. That would favour the male standing by. But the planned answer was slower than the real birds. With the real speed, both fit.

Other checks after the score: comparing only departures of the same pair, in the same 3 hours of the day, with the same way of leaving, and without any model gives +17.9 points (12.8 to 23.2). Question 2 asks that the call fit its own departure three times better than the close ones. It stays yes with 30 or 45 minutes in place of 20, also at four times. At 20 minutes and four times it is undecided, and so it is at 10 minutes with three or four times.

## Sandpipers: how long is the next time away?

[Bulla et al. 2022](https://doi.org/10.1111/ibi.13069) filmed 163 changes of duty in 31 pairs of semipalmated sandpipers (*Calidris pusilla*). In 28 the comer called, an answer could be scored and the next sitting is known.

| | Longer after an answer | p |
| --- | ---: | ---: |
| Next time away, as measured | +163 min | .002 |
| **Next time away, beyond this bird's usual, planned** | **+153 min** | **.005** |
| The same, allowing for the seven kinds of calling the paper looked at | | .030 |
| Mirror: the duty the answering bird has just finished | −21 min | .62 |

The 153 min are the gap between the two groups: 138 min above the bird's usual after an answer, 15 min below it without one.

By the rule it **holds**. The answer does not echo a long duty just done. But this is the paper's own finding looked at again: 10 answers in 10 pairs. Only new pairs can confirm it. The other six kinds of calling show nothing clear.

## How many cases does it take?

Runs of 25 successive departures, drawn at random from the lapwing pairs. A plain test sees the raw link of 22 points at p < .05 in:

| Departures | 25 | 50 | 100 | 200 | 400 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Seen | 26% | 45% | 73% | 96% | 100% |

So even a strong link, with a known caller, a known partner and a next move that is always seen, needs 100 to 200 cases.

## What follows for whales, and what does not

Nothing here says that sperm whales do the same. Two things carry over. First, the size: a table of a few dozen exchanges would often miss a link as strong as this one, so a miss there says little. Second, the order of checks: set the call against the moves *just before and just after*, and count arrivals per minute of waiting. The first separates an answer from a lively hour. The second separates "the other comes" from "the caller stays away".

## Limits

- **The calls were seen, not heard.** The films have no sound. A call is a movement of head and bill, checked with a microphone in two sets of films. The paper does not say whether the person who scored it knew what came next.
- **Short shared causes stay open.** On [made-up pairs](../../experiments/relief-call/trials.txt) without any link the rule never says "held", and a shared mood of 30 min or more passes in at most 4.5% of trials. A mood of 20 min passes in 17%, one of 10 min in 66%, and a male standing by in 83%. Question 3 was there for that male, and it cannot decide. The authors name one short cause themselves: she may call at a predator. They doubt it, as the change then comes quickly.
- **The rule misses many real links.** Trials that show 16 points are "held" in 28%, 21 points in 45%, 31 points in 90%. These are the sizes measured. The links planted were 10, 15 and 25, and a weak mood adds the rest.
- **His last turn is unknown at 37% of her departures** (1,251 of 3,367), because he has not sat yet since the film began or last broke off. The link is there [in both parts](../../experiments/relief-call/check_turns.txt): +20.3 points where it is known (14.8 to 25.8), +11.7 where it is not (6.5 to 16.8).
- The first version of question 2 let moods of 30 min to 3 h through. We changed it twice before the score. [The plan](../../experiments/relief-call/plan.md#what-could-this-study-detect) tells how.
- One area and one spring for the lapwings. In the sandpipers the shuffles treat 28 cases from 17 pairs as separate.

## What would settle it

Films with sound and a view of the male. Does he set off before or after she calls? Or calls played while he is out of sight.

## What the review changed

A second agent of the same model wrote [its own program](../../experiments/relief-call/check.py) from the plan. It got the same counts, +17.2 points for question 1 (12.6 to 21.8), +18.3 for question 2, +4.3 for question 3 and +153 min for the sandpipers. No number of the score changed. The page did ([first version](https://github.com/NikitaZhidkov/whales2human/blob/c33d65f0427a8d545a44644d66bcfe4b962b1840/theories/current/relief-call.md)):

- The blind half of question 2 was not mentioned.
- The first version left it at "undecided" for question 3. It did not say that a male standing by explains the result as well as an answer does.
- "54 of 63 pairs" was tied to the 17 points. It belongs to the plain shares. With the past held it is 50 of 63.
- The authors' own test of day and night and their result on the male's call were not credited.
- "Tells nothing more" after 5 minutes was too strong, and the sizes of planted and measured links were mixed up.

No person has checked this page.

## Our shares and the paper's

*Added on 25 December 2026, after a question by @DenisSergeevitch.* The first lines of [output.txt](../../experiments/relief-call/output.txt) are headed "REPLAY of the published raw shares". That heading is wrong for the four percentages: the paper does not print them as raw shares. Its [Table 1](https://doi.org/10.1186/s12983-019-0306-0) gives estimates of a mixed model with the nest as a random intercept, so they stand for a typical nest. Ours are plain shares over all departures, where nests with many departures count more.

| Her departure | Male took over, plain share here | Paper's model estimate (95% credible interval) |
| --- | ---: | ---: |
| Call, flies | 421 of 1,173 = 35.9% | 36% (31 to 42) |
| Silent, flies | 130 of 1,144 = 11.4% | 9% (7 to 12) |
| Call, walks | 57 of 212 = 26.9% | 26% (19 to 34) |
| Silent, walks | 111 of 838 = 13.2% | 12% (9 to 15) |

What does match the paper exactly are its counts: 5,033 departures, 3,367 of them by females, 1,385 with a call, 719 changes of duty after females, 478 of these after a call and 421 after a call and a flight. We did not fit the authors' model again. The score of this page uses neither set of percentages.

## Sources and replay

Lapwings: Martin Sládeček, Eva Vozabulová, Kateřina Brynychová and Miroslav E. Šálek, table and programs on [OSF zmd8g](https://osf.io/zmd8g/), [S2758L](../../SOURCES.md#s2758l-lapwing-nest-relief). **The authors ask to be contacted before a publication that makes substantial use of their table, as they would like to comment first. This study makes such use. @NikitaZhidkov wrote to Martin Sládeček on 25 December 2026, with links to this page, the plan and the programs. No answer had come when this pull request left draft on the same day. Their comments and corrections will be added here.** Sandpipers: Martin Bulla, Christina Muck, Daniela Tritscher and Bart Kempenaers, tables on [OSF e2w7y](https://osf.io/e2w7y/), [S2758S](../../SOURCES.md#s2758s-sandpiper-nest-relief). Neither archive states a licence, so nothing is copied into this repository. For a recount there is an [unchanged copy of the lapwing table](https://raw.githubusercontent.com/NikitaZhidkov/whales2human-data/e951add9ba45144c4c1761cec8ac153390382a36/lapwing-nest-relief-2019/data_lapwing.RData) elsewhere, on the terms named in S2758L. Temperature: [Open-Meteo](https://open-meteo.com/), CC BY 4.0. Versions and checksums are in the [plan](../../experiments/relief-call/plan.md#data).

```sh
cd experiments/relief-call
python3 -I relief.py score data_lapwing.RData openmeteo-2016.json   # with the next line = output.txt
python3 -I sandpiper.py score FOLDER_WITH_BOTH_TABLES
python3 -I after.py data_lapwing.RData FOLDER_WITH_BOTH_TABLES       # = after.txt
python3 -I check.py data_lapwing.RData FOLDER_WITH_BOTH_TABLES       # = check.txt, first part
python3 -I check_moods.py data_lapwing.RData 200                     # = check.txt, last block
python3 -I check_late.py 400                                         # = check_late.txt
python3 -I check_turns.py data_lapwing.RData                         # = check_turns.txt
```

Use these commands. In the plan the replay block is damaged: a second copy of the trial table was pasted into it. We leave the plan as it was before the score. The plan also does not say how the pairs were put into nine groups for the forecast: by their place in the list of nest names, counted round from 0 to 8. The choice does not matter. Twenty random groupings give 0.026 to 0.029 bits, and the lowest lower bound is 0.013.
