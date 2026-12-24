# T-2758 · A lapwing's call before she leaves the nest foretells that her mate takes over

**The planned test held.** After a call the male comes to sit in 34.5% of cases, after a silent departure in 12.2%. The hour, the pair's habits, her way of leaving and the last changes of duty explain about 5 of these 22 points. **17 points remain (13 to 22), in 54 of 63 pairs in the same direction.**

**It may only announce a mate who is already on his way.** Once the nest has been empty for 3 minutes, 4.5 points are left (1.2 to 7.7). We had asked for 5, so this question stays **undecided**. Nobody played calls to these birds, so we cannot say that he hears the call and comes.

**A small second test points the same way.** When a sandpiper answers its returning mate, it then stays away about 2.5 h longer than that bird usually does. These are 28 cases with 10 answers, the same ones in which the authors found it.

These are birds, not whales. The use for this project is a table in which a call and a next move really go together.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2758](https://github.com/DenisSergeevitch/whales2human/pull/2758) · 24 December 2026 · [plan, public before the score](../../experiments/relief-call/plan.md) · [output](../../experiments/relief-call/output.txt) · [checks after the score](../../experiments/relief-call/after.txt)

## The question

Lapwings (*Vanellus vanellus*) share the nest. One bird leaves, and then either the mate sits down or the same bird comes back. [Sládeček et al. 2019](https://doi.org/10.1186/s12983-019-0306-0) filmed 63 pairs and noted for 5,033 departures whether the bird called in its last 5 seconds. They found that the male follows more often after the female's call, and published the table.

Their model did not hold the hour or the last changes of duty. So the call might only echo the past: he has been away long, it is his time of day, she calls more, and he would have come anyway. Or the pair has a lively hour, with many calls and many changes. We tested both.

## Result

3,367 departures of females, 1,385 with a call. No row was left out. Intervals are 95%, with the pair as the unit.

| Question, fixed before the score | Result | Verdict |
| --- | ---: | --- |
| 1. Does the call add to what the past tells? | +17.3 points (12.8 to 21.8) | **yes** |
| ... and in pairs the forecast has never seen? | better by 0.026 bits a departure (0.013 to 0.039) | |
| 2. More than a passing mood? Her departures within 20 min of the call | +0.4 points (−4.4 to 5.1), against +18.8 at the call itself | **yes** |
| 3. Nest still empty after 3 min: does the call still tell? | +4.5 points (1.2 to 7.7) | **undecided** |

By the rule, questions 1 and 2 decide: **held**. Leaving out any one pair gives 16 to 18 points. Air temperature changes nothing (+17.2). Our counts match the paper: 719 changes after females, 478 of them after a call, 421 after a calling flight.

**The call does not fit the past or the future equally well.** Against her departure before it, the call shows +1.1 points (−3.3 to 5.5), against the next one +3.8 (−1.0 to 8.6), against this one +17.2.

**A call is no promise.** After two calls in three he does not come. And when the *male* calls before leaving, the female takes over *less* often (−11 points, −17 to −6). So "a call before leaving" has no single meaning, even in one species.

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

**Both.** The call foretells that he comes soon and that she does not come straight back. After about 5 minutes it tells nothing more. A male who stands beside the nest, seen by her, would give the first rows of this table too.

Other checks after the score: comparing only departures of the same pair, in the same 3 hours of the day, with the same way of leaving, and without any model gives +17.9 points (12.8 to 23.2). Question 2 asks that the call fit its own departure three times better than the close ones. It stays yes with 30 or 45 minutes in place of 20, also at four times. At 20 minutes and four times it is undecided, and so it is at 10 minutes with three or four times.

## Sandpipers: how long is the next time away?

[Bulla et al. 2022](https://doi.org/10.1111/ibi.13069) filmed 163 changes of duty in 31 pairs of semipalmated sandpipers (*Calidris pusilla*). In 28 the comer called, an answer could be scored and the next sitting is known.

| | Longer after an answer | p |
| --- | ---: | ---: |
| Next time away, as measured | +163 min | .002 |
| **Next time away, beyond this bird's usual, planned** | **+153 min** | **.005** |
| The same, allowing for the seven kinds of calling the paper looked at | | .030 |
| Mirror: the duty the answering bird has just finished | −21 min | .62 |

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
- **Short shared causes stay open.** On [made-up pairs](../../experiments/relief-call/trials.txt) without any link the rule never says "held", and a shared mood of 30 min or more passes in at most 4.5% of trials. A mood of 20 min passes in 17%, one of 10 min in 66%, and a male standing by in 83%. Question 3 was there for that male, and it is undecided.
- The rule finds a link of 25 points in 90% of trials and one of 15 points in about half.
- The first version of question 2 let moods of 30 min to 3 h through. We changed it twice before the score. [The plan](../../experiments/relief-call/plan.md#what-could-this-study-detect) tells how.
- One area and one spring for the lapwings. In the sandpipers the shuffles treat 28 cases from 17 pairs as separate.

## What would settle it

Films with sound and a view of the male. Does he set off before or after she calls? Or calls played while he is out of sight.

## Sources and replay

Lapwings: M. Sládeček, E. Vozabulová, K. Brynychová and M. Šálek, table and programs on [OSF zmd8g](https://osf.io/zmd8g/). Sandpipers: M. Bulla, C. Muck, D. Tritscher and B. Kempenaers, tables on [OSF e2w7y](https://osf.io/e2w7y/). Neither states a licence, so nothing is copied here. Temperature: [Open-Meteo](https://open-meteo.com/), CC BY 4.0. Versions and checksums are in the [plan](../../experiments/relief-call/plan.md#data).

```sh
python3 -I experiments/relief-call/relief.py score data_lapwing.RData openmeteo-2016.json
python3 -I experiments/relief-call/sandpiper.py score FOLDER_WITH_BOTH_TABLES
python3 -I experiments/relief-call/after.py data_lapwing.RData FOLDER_WITH_BOTH_TABLES
```
