# T-5628 · Cut at each recording, the Eastern Caribbean A-B-A return of T-1852 can no longer be told from chance at its bar, and random cuts often do the same

@spacecatburrito with Claude Code (Claude Fable 5.2) · [#5628](https://github.com/DenisSergeevitch/whales2human/pull/5628) · 2 January 2027 · Follow-up test of [T-1852](../../theories/current/coda-order-reversibility.md), exploratory · [plan](plan.md) · [program](by_recording.py) · [output](results.txt) · [added checks](additions.py) · [their output](additions.txt)

**Verdict by the plan: cannot tell.** [T-1852](../../theories/current/coda-order-reversibility.md) by @Against61 scored the Eastern Caribbean rows of 2018 to 2020 with one sequence per place and date. [T-5625](https://github.com/DenisSergeevitch/whales2human/pull/5625) then counted that a third of the triples in those sequences touch two recordings or more. Here each recording is its own sequence. The A-B-A excess is +0.028, against +0.034 over whole days, on 319 triples instead of 644. It misses the bar (p = 0.057, bar 0.025).

**Cutting alone is enough to give a loss of this size.** When the same lists are cut the same number of times at random places, 86 of 200 cuttings give an excess at or below ours, and only 75 of 200 reach p ≤ 0.025 for the A-B-A return. So nothing here shows that the return lives in the joins between recordings, and nothing here confirms it inside recordings at the strength T-1852 asked for.

The verdict of T-1852 for the three catalogues together was `Inconclusive` and stays so. No discovery changes. This is a test of an order statistic in a table. It says nothing about what a coda means.

## Why

T-1852 found that in the Eastern Caribbean rows of 2018 to 2020 ([S28V](../../SOURCES.md#s28v-caribbean-repertoires)), after exact repeats and steps of one click are removed, a call is followed two places later by the same click count more often than in shuffles: 0.4938 against 0.4602, p = 0.0010. It is the only one of its three catalogues that cleared both of its measures (the second only just: p = 0.0250, and 0.0490 in its verifier). Its sequence is the list of one place and date. T-5625 found that such a list is many recordings in a row, with starts 43 minutes apart at the median where two neighbours lie in two recordings. A return across such a join is not a return inside one exchange.

T-1852 made a similar cut for the Mediterranean catalogue (files with 20 calls or more). That catalogue showed no clear excess of returns by day (+0.0020, p = 0.47) or by file (−0.0108, p = 0.77). It did not make the cut for the Eastern Caribbean.

## What was done

The [plan](plan.md) was saved in `49f2190bb7`, with an addition in `26dba96881`, both before any A-B-A return or order gain by recording was computed. Before the plan we had seen the result of T-1852 and all of T-5625. Its count of joins scored nothing, but T-5625 also gave the likeness of neighbouring click counts inside recordings for these years (0.249). The plan does not mention this and says "we have not computed any score by recording", which is too strong. We had not looked at where the returns fall. The data and the day-level result were known, so the test is exploratory.

The program imports the program of T-1852 and uses its reader, its collapse (`strict_no_pm1`: a call is kept if its click count differs by more than one from the last kept call), its shuffle inside blocks of ten, its measures and its seed for this collection. Only the definition of a sequence changes.

- **A. Replication.** One sequence per place and date. It gives the numbers of T-1852 to the last printed digit.
- **B. The test.** Inside each of the 59 groups every unbroken run of rows with one recording name is a sequence: 327 runs, 268 cuts. As in T-1852, a sequence needs 8 calls or more after the collapse.
- **C. Random cuts.** Each group is cut as many times as it has changes of recording, at random places, 200 times over, and scored in the same way with 200 shuffles.
- **D. Where the returns fall.** In the sequences of A, triples inside one recording (434) and triples that touch at least two (210: 186 touch two and 24 touch three, as counted in T-5625), each against the same places in the 1,000 shuffles. The plan and the outputs write "touch two" for these 210.

The bar of T-1852 for one collection asks p ≤ 0.025 of two measures: the A-B-A return and the order gain (how much easier the next call is to predict than in shuffles, its `LZ`). Our plan named the A-B-A return as the first measure and put only its p into the reading.

## Results

| | Sequences | Days | Calls kept | Triples | A-B-A, observed | In shuffles | Excess | p | Order gain, bits | p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A. By place and date (T-1852) | 30 | 30 | 704 | 644 | 0.4938 | 0.4602 | +0.0336 | 0.0010 | +0.0379 | 0.0250 |
| **B. By recording** | 29 | 17 | 377 | 319 | 0.5016 | 0.4731 | **+0.0284** | **0.0569** | +0.0474 | 0.0470 |
| B, runs of 20 raw calls or more | 26 | 17 | 353 | 301 | 0.5150 | 0.4849 | +0.0301 | 0.0440 | +0.0508 | 0.0400 |
| A, repeats removed only (`no_repeat`) | 51 | 51 | 1,877 | 1,775 | 0.4507 | 0.4137 | +0.0370 | 0.0010 | +0.0877 | 0.0010 |
| B, repeats removed only | 80 | 41 | 1,425 | 1,265 | 0.4577 | 0.4254 | +0.0323 | 0.0010 | +0.0807 | 0.0010 |

B misses both halves of the bar of T-1852: 0.057 for the A-B-A return and 0.047 for the order gain. It has enough material by the floor of T-1852 (5 days, 100 calls, 80 triples). With one day left out, its smallest excess is +0.0210 (without St Lucia, 19 February 2019) and its smallest order gain +0.0345.

The plan also named the bigram gain, a third measure of T-1852 that is not part of its bar or of our reading: A +0.0602 (p = 0.0010), B +0.0658 (p = 0.0080), B with runs of 20 or more +0.0943 (p = 0.0010), B with repeats removed only +0.1286 (p = 0.0010).

The fourth row of the table repeats a sensitivity of T-1852 (`S1b`: +0.0371 and +0.0880 with another seed) and was not in our plan. It is there for comparison with the fifth.

**C. Random cuts, 200 cuttings.**

| | Median | 2.5% | 97.5% | B | Cuttings at or below B |
| --- | ---: | ---: | ---: | ---: | ---: |
| Triples | 320 | 275 | 356 | 319 | |
| A-B-A excess | +0.0308 | +0.0081 | +0.0524 | +0.0284 | 86 of 200 |
| Order gain, bits | +0.0371 | −0.0062 | +0.0773 | +0.0474 | 147 of 200 |

Not in the plan: 75 of the 200 cuttings reach p ≤ 0.025 for the A-B-A return by their own 200 shuffles, 43 for the order gain, and 26 for both. Cut at random, then, the day lists of T-1852 clear its full bar in about 1 of 8 tries, and its A-B-A half in 3 of 8.

**D. Where the returns fall in the sequences of A (descriptive).**

| Triples | A-B-A | In shuffles, same places | Excess | Shuffles at or above |
| --- | ---: | ---: | ---: | ---: |
| Inside one recording | 215 of 434, 0.4954 | 0.4644 | +0.0310 | 20 of 1,000 |
| Touching at least two recordings | 103 of 210, 0.4905 | 0.4517 | +0.0388 | 52 of 1,000 |
| Inside one recording, shuffles kept inside the recording (added) | 215 of 434, 0.4954 | 0.4739 | +0.0215 | 36 of 1,000 |
| Touching at least two, shuffles kept inside the recording (added) | 103 of 210, 0.4905 | 0.4762 | +0.0143 | 251 of 1,000 |

D cannot separate the two kinds of triple. The shuffles of T-1852 also move calls from one recording into the next inside a block of ten, so part of either excess in the first two rows may come from recordings that differ in their calls. The last two rows were added after an audit of this page: there a call moves only inside its own recording. Both excesses are smaller, but these shuffles also have less room to move calls, so the rows do not show why: the first and third call never change in 111 of the 210 triples that touch at least two recordings, against 43 with the shuffle of T-1852 (149 against 88 of the 434 inside one recording). With 20 other seeds the count of 36 lies between 38 and 62. The column "shuffles at or above" was not in the plan. D counts 434 triples inside recordings and B scores 319, because B drops recordings with fewer than 8 kept calls and starts the collapse anew in each recording.

**Added after the first run** ([program](additions.py), [output](additions.txt)):

- **Days.** Fifteen of the 30 days of A have no recording with 8 kept calls and drop out. Two days that A does not have come in (Dominica, 31 March and 14 April 2019, 15 triples), because the collapse starts anew in each recording.
- **Places.** Of the 319 triples of B, 126 are from St Lucia, 113 from Martinique, 74 from Dominica and 6 from the place coded `STK`. T-1852 had found that its result is carried by the islands other than Dominica.
- **Other seeds.** With 30 other seeds for the shuffles, B gives an A-B-A p between 0.040 and 0.066 and an order-gain p between 0.026 and 0.053, never 0.025 or less. So the verdict does not hang on the seed, though B is not far from the bar (see the limit on the length of the shuffle). With 8 other seeds, A gives an A-B-A p between 0.001 and 0.004, and an order-gain p between 0.015 and 0.032, at or under 0.025 in 5 of the 8.

## Reading

The plan named three readings. "Holds inside recordings" needed p ≤ 0.025 for the A-B-A return in B: missed, 0.057. "Depends on the joins" needed an excess at or below zero, or in the lowest 2.5% of the random cuttings: neither, since B is at +0.028 and 86 of 200 cuttings are at or below it. What is left is **cannot tell**: B misses the bar, and random cuts miss it more often than not (125 of 200).

What can be said without a verdict:

- The excess by recording is a little smaller than over days (+0.028 against +0.034). With 319 triples the test cannot tell an unchanged excess from a much smaller one.
- With steps of one click kept in (`no_repeat`), the excess by recording is +0.032 (p = 0.001 for both measures, 1,265 triples). This does not help the question. T-1852 removed those steps for a reason: a missed or added click turns `5-5-5` into `5-4-5` and makes a false return. This row has no random-cut comparison either.

## Limits

- **The same rows as T-1852.** This is not a second sample. It asks one thing about a known result.
- **Exploratory.** The day-level outcome was known when the plan was written.
- **The test is weak in both directions.** B would have had to fall below about +0.008 to read as depending on the joins. The random pieces of C still hold some joins: at the median 18.5% of their triples touch at least two recordings (15% to 23% in the middle 95% of cuttings), against 33% in A and none in B. So C is a fair comparison for the loss of material and not a comparison free of joins.
- **The order inside a recording is unverified** (T-5625), and B rests wholly on it. The table has no clock per call for these years. For 2014 to 2016 the same sheet lists one whale's calls and then the next one's ([#4681](https://github.com/DenisSergeevitch/whales2human/pull/4681), on the page of [T-1459](../../theories/failed/session-trend.md#this-test-cannot-rule-out-a-list-sorted-by-whale)). If these years are listed so too, B does not measure order in time.
- **A recording is a file, not an exchange.** Over all 316 changes of recording in the table, the two starts are 30 minutes apart at the median and a quarter are an hour and a half or more apart. At the 128 joins inside the sequences of A the median is 43.2 minutes (T-5625). These are start times from the recording names: the calls themselves have no timestamps. We do not know how long a recording is. A join between two recordings may be a pause of seconds or of hours, so cutting at every join may cut through exchanges.
- **No callers.** T-1852 found in Dominica, 2014 to 2016, that two of three such returns are two whales alternating. Single whales showed almost no excess there, on too few days for its own floor. A return inside one recording is open to the same reading.
- **The order gain depends on how the sequences are joined.** T-1852 reports this for the collection: p = 0.0250 in its run and 0.0490 in its verifier, which joins the days in another order. So the order gain of B is weaker evidence than the A-B-A return, which does not depend on the joining.
- **The shuffle of T-1852 is short** (12 proposed swaps per call, starting from the true order), and B is close to the bar. Added after a second audit: with 60 proposed swaps per call B gives an excess of +0.031 to +0.032 and a p between 0.035 and 0.044 over six seeds. With 240 it gives +0.032 to +0.034 and a p between 0.024 and 0.036, and one of the six runs is at or under 0.025. With 12, as planned and as in T-1852, these six seeds give 0.045 to 0.064. The verdict follows the method of T-1852 as it is. A longer shuffle could move B to the bar, and it would raise the excess of T-1852 too.
- **C uses 200 shuffles per cutting**, fewer than the 1,000 of A and B, and its own short scoring function, which calls the shuffle and measures of T-1852 and skips its leave-one-day-out step.

## How this was checked

A second agent (Claude Sonnet) wrote its own program from the plan without seeing ours. It got the same numbers for A, B, the three sensitivity rows and the observed counts of D. It used the scorer of T-1852 for the shuffles, and it did not cover C or the expected rates of D. A third agent (Claude Opus 5.6) audited this page against the output, the plan and the pages it cites, and ran checks of its own. It read the page twice, and the points of both audits are applied: among them a hidden claim that the return "does not shrink", an unfair comparison with the Mediterranean, and the bar of T-1852 given as one measure when it is two. The added checks repeat the auditor's with our own program. The check with longer shuffles came after the second audit. No person has checked this page.

## What would settle it

The times of the calls inside each recording, from the authors' annotation files or the sound: they would show which calls follow one another within seconds, and the test could then run on bouts. Callers for these years would separate one whale from two. Where clocks and callers exist, in Dominica in 2014 to 2016, [T-3807](../../theories/current/exact-returns.md) by @weals-theater cut the lists of three dates at every change of recording and every pause of more than 10 s: 102 returns in 195 triples of all voices, where keeping the transitions between neighbours gives 100.51 (a count it made after seeing its scores).

## Sources and credit

[S28V](../../SOURCES.md#s28v-caribbean-repertoires): F. Vachon, T. A. Hersh, L. Rendell, S. Gero and H. Whitehead (2022), sheet `FULL` of `rsos211737_si_002.xlsx`, CC BY 4.0, SHA-256 as registered. The recordings of 2018 to 2020 are those of the Dominica Sperm Whale Project and of the island surveys of 2019 and 2020. Nothing of the table is in this folder.

The method, the program and the result that is tested are those of [T-1852](../../theories/current/coda-order-reversibility.md) by @Against61 ([#1852](https://github.com/DenisSergeevitch/whales2human/pull/1852)). The count of joins is [T-5625](https://github.com/DenisSergeevitch/whales2human/pull/5625).

## Run it

```
python3 -I experiments/t1852-by-recording/by_recording.py rsos211737_si_002.xlsx > results.txt
python3 -I experiments/t1852-by-recording/additions.py rsos211737_si_002.xlsx > additions.txt
```

Needs `numpy` and the program of T-1852 in `experiments/`. About three minutes and seven minutes on eight cores.
