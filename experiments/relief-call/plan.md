# Plan · Does a call before leaving the nest foretell that the mate takes over?

Written on 24 December 2026, before any call was set against any outcome by us. @NikitaZhidkov with Claude (Opus 5.6) through Claude Code.

## Question

This project asks whether one whale's sound tells what another does next, beyond what the past already tells. With whales the caller is often unsure and the next move hard to time. Birds that share a nest give the same question in a clean form: two known animals, one leaves, and the other comes to sit or does not.

**Main test.** When a female lapwing (*Vanellus vanellus*) calls in the last 5 s before she leaves the nest, does her mate take over more often than after a silent departure, once the hour, the pair's habits, her way of leaving and the last changes of duty are known? How many departures does it take to see this?

**Small second test.** When a sandpiper (*Calidris pusilla*) answers the call of its returning mate, does it then stay away longer than that bird usually does?

## Closest results

- [Sládeček et al. 2019](https://doi.org/10.1186/s12983-019-0306-0): 63 pairs, 5,033 departures. The male took over after 36% of the female's calling flights and 9% of the silent ones, after 26% and 12% when she walked. Their model holds sex, call, way of leaving and the pair. It does not hold the hour, the last change of duty or how long he has been away, and it does not ask whether the call fits the departures before and after just as well.
- [Bulla et al. 2022](https://doi.org/10.1111/ibi.13069): 31 pairs, 163 changes of duty. After a reply the next time away was 1 to 4 h longer (28 cases). Seven kinds of calling were set against the next sitting. Each bird's other sittings were not used.
- [Boucaud et al. 2016](https://doi.org/10.1111/bij.12705): 12 zebra finch pairs, the male's return delayed by hand. We found no open table.
- In this project: [T-2627](https://github.com/DenisSergeevitch/whales2human/pull/2627) used turns in other species and [T-2682](https://github.com/DenisSergeevitch/whales2human/pull/2682) jackdaws leaving a roost. No study here uses lapwings, sandpipers or changes of duty (searched LOG, SOURCES, theories, experiments and open PRs). No whale recordings are used.

## Rival explanations and what separates them

| Explanation | Predicts |
| --- | --- |
| The call is tied to this change of duty | A jump: the call fits this departure far better than her departures a few minutes earlier or later |
| **Only the past echoes.** Hour, habit, his long absence make her call and make him come | Nothing left once these are known |
| **A passing mood of the pair**, for example an hour in which both are lively | The call fits the neighbouring departures nearly as well |
| **He already stands by the nest.** She sees him and calls | He sits down at once. If the nest is still empty after 3 minutes, her call tells nothing more |

## Data

| File | Source, terms | SHA-256 |
| --- | --- | --- |
| `data_lapwing.RData`, table `dd` | [OSF zmd8g](https://osf.io/zmd8g/), no licence stated, linked only | `b88bc3a8ec2597ea0ba22495b02f0782d6adad7fca87d8346b6aa0951c837994` |
| `observations.csv`, `exclusions.csv` | [GitHub, commit a65f8c8](https://github.com/MartinBulla/Exchange_behaviour_incubating_SESA/tree/a65f8c8a6bb873f8aa3c69f1a55c7c88258422bc/Data), linked from [OSF e2w7y](https://osf.io/e2w7y/), no licence stated, linked only | `61793f7d433263a405107726579c94dcba51d70dfaea5f1504da87a514c0128c`, `e2cf6795a324992b34be325e111d6a56770afa81ced68383003880dd9fa6ff6e` |
| Hourly air temperature 49.25° N, 14.08° E, 8 April to 28 May 2016 | [Open-Meteo archive](https://open-meteo.com/en/docs/historical-weather-api), CC BY 4.0 | `31238671471ed8e58b1111f37967cd5699fbfd3a1fcb86d5fd2cbad651dbc799` |

The R file is read by our own small reader ([rdata.py](rdata.py)), which decodes numbers and text and refuses code. Nothing of the authors' programs is run.

**Seen before this plan:** the published results above and the papers' tables, column names, the counts below, the spread of sitting times, the first two rows of the sandpiper table. **Not seen:** any call against any outcome in the rows of either table.

**A weakness of the calls.** The lapwing films have no sound. A call is a movement of head and bill, checked with a microphone in two sets. The paper does not say that the person who scored calls was kept from knowing what came next.

## Lapwings: rows

A row is one departure from the nest: who left, when, call yes or no in the last 5 s, flew or walked, how long the nest stayed empty, who sat next. All 5,033 rows are used, none is dropped. The unit for every interval is the **pair** (63).

| Count | |
| --- | ---: |
| Departures of females / with a call | 3,367 / 1,385 (41%) |
| Departures of males | 1,666 |
| Breaks in the record (next sitting starts more than 60 s after the empty time ends) | 159 |
| Females' departures within 20 min of another of hers, counted from both sides | 1,742 |
| Females' departures with the nest still empty after 3 min | 1,889 |

## Lapwings: what is known when she leaves

Hour of the day (sine and cosine of 24 and 12 h, local time UTC + 2 h), days since the start of this pair's record, flew or walked, length of this sitting (log minutes, and squared), time since the male last left the nest (log minutes, at least 1 min, and squared; 24 h and a mark if unknown), whether she has just relieved him or come back from a break, a mark for a break in the record, whether her last departure ended in a change and whether she called then, whether the one before ended in a change, and marks where these are unknown. After a break in the record the earlier departures and his last turn count as unknown.

## Lapwings: three questions

A logistic model for "the male sits next". The effect is the mean difference in probability with and without the call over all her departures. Intervals are 95%, from one contribution per pair (t with 62 degrees of freedom).

1. **Beyond the past.** The model holds everything above and a term for each pair (penalty 0.01). *Yes* if the interval lies above 0, the effect is at least 5 points, **and** forecasts for unseen pairs improve: pairs are held out in nine groups, the model has no pair terms but the pair's own earlier share of changes and of calls (four pseudo-departures at the average), penalty 1, and the gain in bits a departure has an interval above 0. *No* if the whole interval lies below 5 points. Else undecided.
2. **More than a passing mood.** Her call against this departure (A), and against her next and her last departure if within 20 min (B), both with pair terms, hour, day and flew or walked; B also with direction and time apart. *Yes* if the interval of A − 3B lies above 0, *no* if below, else undecided.
3. **He was not simply there.** Question 1 again, only on departures with the nest still empty after 3 min. *Yes* if the interval lies above 0 and the effect is at least 5 points, *no* if all below 5 points, else undecided.

**Verdict.** *Held* if 1 and 2 are yes. *Failed* if 1 is no, or 1 is yes and 2 is no. Else *undecided*. Question 3 is reported beside it and decides how the verdict may be worded: without a yes there, the call may only announce a mate already on his way.

Also reported, without a vote: the raw shares of the paper (rebuilt first), her call against her last, this and her next departure within 12 h, pairs that go against the rule, leaving out one pair at a time, question 1 with air temperature and its square, and the same for the male's calls.

**How many departures.** Blocks of 25 successive departures from pairs drawn at random, 1 to 32 blocks, 2,000 draws each. In how many does a plain test (Mantel-Haenszel, blocks as strata, two-sided .05) see the raw link?

## What could this study detect?

[Made-up pairs](trials.txt) with the real numbers of departures, breaks, published shares of calls and changes, habits that differ between pairs, and sittings of realistic length. The whole rule was run on each, 400 or 200 times.

| Made-up pairs | 1 yes | 2 yes | 3 yes | Held |
| --- | ---: | ---: | ---: | ---: |
| No link, habits differ | 0% | 3.5% | 0% | 0% |
| No link, pairs that call more also change more | 0% | 2% | 0.8% | 0% |
| No link, both follow the hour and his absence | 0% | 10% | 2% | 0% |
| No link, shared mood of 10 min | 100% | 65.8% | 100% | 65.8% |
| ... of 20 min | 100% | 17.2% | 100% | 17.2% |
| ... of 30 min | 100% | 4.5% | 100% | 4.5% |
| ... of 1 h | 100% | 0% | 100% | 0% |
| ... of 3 h | 100% | 0.2% | 100% | 0.2% |
| ... of 10 h | 99.8% | 0% | 100% | 0% |
| No link, he stands by in 15% of cases and she calls | 100% | 82.8% | 2.2% | 82.8% |
| Planted link of 3 points | 90% | 4% | 27.5% | 3.5% |
| Planted link of 5 points | 98.5% | 7.5% | 59% | 7.5% |
| Planted link of 10 points | 100% | 28% | 95% | 28% |
| Planted link of 15 points | 100% | 45% | 100% | 45% |
| Planted link of 25 points | 100% | 89.5% | 100% | 89.5% |
| Planted link of 10 points, he takes his usual time | 100% | 30.5% | 100% | 30.5% |
| Planted link of 15 points, he takes his usual time | 100% | 57% | 100% | 57% |
| Planted link of 25 points, he takes his usual time | 100% | 90% | 100% | 90% |

Every planted link comes with a weak mood of 3 h, so the effect found lies about 6 points above the planted one.

- **The verdict finds a planted link of 25 points in 90% of trials, one of 15 points in about half, one of 5 points hardly ever.** An "undecided" would therefore not speak against a link of 15 points or less.
- **A shared mood of half an hour or more is caught.** One of 10 min is not, one of 20 min passes in one case of six. So "held" can only mean: tied to the moment of this departure, within some 20 min.
- **A mate who already stands by also passes 1 and 2.** Question 3 is there for him.
- The first version of question 2 compared with the last and next departure within 12 h, whatever their distance. Moods of 30 min and 1 h passed it always, moods of 3 h in 66%. A second version, A − 2B, let moods of 30 min and 1 h through in 40% (40 trials each). Both were dropped before any real score.

## Sandpipers

Rows as in the paper, rebuilt to its counts: 163 changes of duty in 31 pairs, 123 in which the sitter left only after the mate had set out for the nest, 31 where the comer called and a reply could be scored (12 replies), **28 with the next sitting known (10 replies, 17 pairs)**. Excluded as by the authors: `total_exclusion` or `close_to_exchange` = y.

- *Next sitting* of the comer equals the time away of the bird that replied.
- *Beyond habit*: minus the mean of the same bird's other sittings in the table together with one sitting of the average bird of that sex. Entries of one bird that start within 90 min are one sitting. Median of 3 other sittings, none in 4 rows.
- Score: mean after a reply minus mean without. Chance: sittings shuffled 10,000 times among rows with the same sex of the sitter, two-sided.
- Mirror: the same for the sitting the replying bird has just finished.
- Seven looks: the largest t among all seven kinds of calling of the paper under the same shuffles.

*Holds* if p < .05 beyond habit and p < .05 allowing for seven looks. *Holds alone* if only the first. Else *not confirmed*. With shuffled sittings and an added difference, p < .05 comes in 5% (0 min), 49% (120 min), 82% (170 min, about the published size) and 100% (250 min). This is a second look at the paper's own cases and cannot confirm them independently.

## What this cannot show

That he *hears* or *uses* the call: nobody played calls. A short shared cause, such as a crow overhead or the mate walking up, stays open as far as question 3 does not settle it. Air temperature is only a check, other weather is not looked at. One study area and one spring. Nothing about whales follows directly. What may carry over is the method: how large a real link looks in such a table, how much the past takes away from it, and how many cases it needs.

## Also looked at and left

Zebra finches in the wild ([Zenodo 4999478](https://zenodo.org/records/4999478)): 104 duets at 18 nests, length of the next duty not given. Lesser black-backed gulls ([Zenodo 4960963](https://zenodo.org/records/4960963)): 290 changes of duty with calls at 67 nests, but the table does not say which mate sat first, so past and next duty cannot be told apart.

## Replay

```sh
python3 -I experiments/relief-call/relief.py counts data_lapwing.RData
python3 -I experiments/relief-call/relief.py trial mood30 400 7
python3 -I experiments/relief-call/relief.py score data_lapwing.RData openmeteo-2016.json
python3 -I experiments/relief-call/sandpiper.py score FOLDER_WITH_BOTH_| Made-up pairs | 1 yes | 2 yes | 3 yes | Held |
| --- | ---: | ---: | ---: | ---: |
| No link, habits differ | 0% | 3.5% | 0% | 0% |
| No link, pairs that call more also change more | 0% | 2% | 0.8% | 0% |
| No link, both follow the hour and his absence | 0% | 10% | 2% | 0% |
| No link, shared mood of 10 min | 100% | 65.8% | 100% | 65.8% |
| ... of 20 min | 100% | 17.2% | 100% | 17.2% |
| ... of 30 min | 100% | 4.5% | 100% | 4.5% |
| ... of 1 h | 100% | 0% | 100% | 0% |
| ... of 3 h | 100% | 0.2% | 100% | 0.2% |
| ... of 10 h | 99.8% | 0% | 100% | 0% |
| No link, he stands by in 15% of cases and she calls | 100% | 82.8% | 2.2% | 82.8% |
| Planted link of 3 points | 90% | 4% | 27.5% | 3.5% |
| Planted link of 5 points | 98.5% | 7.5% | 59% | 7.5% |
| Planted link of 10 points | 100% | 28% | 95% | 28% |
| Planted link of 15 points | 100% | 45% | 100% | 45% |
| Planted link of 25 points | 100% | 89.5% | 100% | 89.5% |
| Planted link of 10 points, he takes his usual time | 100% | 30.5% | 100% | 30.5% |
| Planted link of 15 points, he takes his usual time | 100% | 57% | 100% | 57% |
| Planted link of 25 points, he takes his usual time | 100% | 90% | 100% | 90% |S
```

Python 3 with numpy and scipy.
