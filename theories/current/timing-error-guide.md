# T-4032 · When a sperm whale repeats a coda, is its timing error a fixed number of milliseconds or a fixed share of the gap?

@lebedevilya with an AI agent · [#4032](https://github.com/DenisSergeevitch/whales2human/pull/4032) · 27 December 2026, `main` at `6ad8f8c69` · A guide to 8 pages. No new scoring and no new result. **The author of this guide also wrote five of the eight pages.**

**Neither rule is shown to hold everywhere.** Four-click codas, mostly uneven ones, are closer to fixed milliseconds in two tables: the older Pacific one and the Mediterranean. Even four-click codas in the Pacific lean to percent, but this is undecided once the coarsely timed rows are left out. The few four-click codas of the Galápagos in 2023 lean to percent too, undecided.

At 5 to 10 clicks the codas of one Pacific clan, Regular, are closer to milliseconds, and so are even codas off Dominica as long as no marking error is taken out ("as marked" below). For even Regular codas alone this rests on the slope of T-1427. Their score in T-1843 has a range that includes 0. The six other Pacific clans, the Mediterranean and the Dominica tags are undecided.

In most of the larger tables a middle rule fits better than both: a longer gap has a larger error, but less than in proportion.

**This describes the marks in the tables, not yet the whale.** In even codas the error from marking the clicks may be nearly as large as the whole scatter. Nobody has measured it for the Mediterranean, and for the Pacific only a part is known.

A **coda** is a short pattern of clicks. A **gap** is the time between two clicks. A coda is **even** if all its gaps are about equally long. The **scatter** is how far the gaps of similar codas from one day stray from their average, after the speed of each coda is taken out. If a gap twice as long has the same scatter, the error is fixed in milliseconds (ms). If it has twice the scatter, the error is a fixed percentage.

## The numbers

Brackets give the 95% range. The pages use two measures:

- **Slope:** 0 is fixed ms, 1 is fixed percent.
- **Score:** how much better one rule forecasts the scatter on dates it was not fitted on. Above 0 fixed ms is ahead, below 0 fixed percent. It only says which of the two is *closer*.

| Codas | Calls, dates | Result | Reading | What it leaves open |
| --- | --- | --- | --- | --- |
| **Pacific, 4 clicks**, seven clans ([T-3184](weber-4click-audit.md)) | 2,576, 104 | Score +0.227 (+0.131 to +0.356) | Closer to ms. A planned test, passed | Uneven codas carry it: +0.295 (+0.180 to +0.433). Even ones lean to percent, −0.132 (−0.257 to −0.006), but undecided without the coarsely timed rows: −0.072 (−0.167 to +0.021) |
| **Mediterranean, 4 clicks** ([T-2124](weber-mediterranean.md)) | 2,820, 77 | Score +0.348 (+0.217 to +0.537) | Closer to ms | Split off after scoring. The planned table of 4 to 10 clicks gave +0.236 (+0.126 to +0.378). Without one date, 2006-08-09, four clicks give +0.271 (+0.193 to +0.352) |
| **Pacific, 5 to 10 clicks, even** ([T-1427](weber.md)) | 6,391, 63 | Slope +0.26 (−0.14 to +0.44) as marked | Closer to ms as marked. Its planned verdict is **open** | With 2.8 ms of marking error taken out +0.71 (−0.37 to +1.25). One clan, Regular, gives 6,147 of the calls. Without it +0.63 (+0.12 to +1.17) as marked, and +.44 (−.10 to +1.10) once the coarsely timed rows are out too ([T-3399](../../experiments/pacific-steps/read.csv)) |
| **Dominica, 5 to 10 clicks, even** ([T-1427](weber.md)) | 1,288, 24 | Slope +0.28 (+0.08 to +0.40) as marked | Between, closer to ms as marked | With marking error taken out +0.58 (+0.15 to +0.90), between the two |
| **Pacific Regular clan, 5 to 10 clicks** ([T-1843](../failed/weber-all-clans.md)) | 6,288, 46 | Score +0.062 (+0.020 to +0.107) | Closer to ms | Mostly the same calls as the even Pacific row. Even ones alone +0.045 (−0.002 to +0.080) |
| **Six other Pacific clans, 5 to 10 clicks** ([T-1843](../failed/weber-all-clans.md)) | 4,293, 84 | Score +0.002 (−0.093 to +0.106) | Undecided | The clans split three to three. `RI` favours percent, −0.161 (−0.375 to −0.045), `FP` ms, +0.179 (+0.024 to +0.369) |
| **Mediterranean, 5 to 10 clicks** ([T-2124](weber-mediterranean.md)) | 606, 31 | Score −0.058 (−0.135 to +0.023) | Undecided | Few calls. The page says the advantage "reverses", but the range includes 0 |
| **Dominica tags, 5 to 10 clicks** ([T-3184](weber-4click-audit.md)) | 1,121, 13 | Score +0.059 (−0.080 to +0.153) | Undecided | Four-click codas there: 34 calls on 2 dates, too few |
| **Dominica, callers with a number, 4 to 10 clicks** ([T-1130](coda-1130.md)) | 14 callers, 11 test dates | *Percent* ahead by .218 (−.031 to .507) | Passed its plan, still undecided | It turns round for the type `1+1+3` alone (−.017) and when both rules get the same total scatter (−.210 and −.037, added after scoring) |
| **Galápagos 2023, 4 to 10 clicks** ([T-2841](../failed/weber-galapagos.md)) | 309, 21 | Score −0.153 (−0.532 to +0.095) | Undecided | Four clicks alone lean to percent, undecided: −0.168 (−0.475 to +0.099), 125 calls on 14 dates. For 4 to 10 clicks the sign turns without 2023-05-02 (+0.025), with a stricter grouping limit (+0.245, +0.084 to +0.445), with a looser one (+0.026) and with no grouping (+0.055). Only the stricter limit has a range above 0. The four-click split and the run without grouping were planned. The others were added after scoring |
| **Click groups found by a program** ([OpenWhale audit](weber-openwhale-audit.md)) | 426 groups, 218 files | Slope +.99 (+.88 to +1.10) | **Withdrawn**, no result | The filter that kept only even groups makes a slope above 0 by itself. It explains part of this slope at most. Nobody checked the groups by ear |

**Undecided is not failed.** Two of these pages lie in `theories/failed`. What did not hold is one tolerance in ms for all Pacific clans. Neither page shows an overall win for fixed percent, though the clan `RI` leans that way.

## Read this before you quote a row

- **"Closer to ms" does not mean fixed ms.** A slope fitted between the two rules gives 0.27 for four clicks in the Pacific ([T-3184](weber-4click-audit.md)), 0.36 in the Mediterranean ([T-2124](weber-mediterranean.md)) and 0.49 for the six clans ([T-1843](../failed/weber-all-clans.md)). Each fits better than both rules, but the pages give no range for that gain. For all codas of the Regular clan together it adds nothing ([T-1843](../failed/weber-all-clans.md)).
- **The rows mix rhythms.** Our four pages with a score (T-1843, T-2124, T-2841, T-3184) use one size of error for all groups of codas together. So a loose rhythm with short gaps beside a tight one with long gaps can look like a rule about gaps. [T-1130](coda-1130.md) turned round once this was evened out. None of our four pages did that for the score. In the four-click Pacific codas the six clans together score +0.230, more than any of them alone, at most +0.168 ([T-3184](weber-4click-audit.md)).
- **Inside one rhythm the pages disagree.**
  - In uneven Pacific codas of 5 to 10 clicks the longer gaps have more scatter, slope +0.528 (+0.451 to +0.613). That is neither rule ([T-1843](../failed/weber-all-clans.md)).
  - In uneven Mediterranean codas of 5 to 10 clicks the same slope is +1.0006, just what a fixed percentage gives ([T-2124](weber-mediterranean.md)). With four clicks it is +0.51 there and +0.39 in the Pacific ([T-3184](weber-4click-audit.md)). The pages give no range for these three.
  - Between faster and slower even codas of one group the slope as marked is +0.04 (−0.21 to +0.42) in the Pacific, near fixed ms, and −0.42 (−1.12 to +0.82) off Dominica, which tells nothing ([T-1427](weber.md)).
  - Off Dominica the shorter last gap of uneven codas is also the steadier one in percent. A fixed error in ms would do the opposite. On the tags this is not seen, but the range there is wide ([T-2953](cross-ocean-coda-opening-vs-closing-var.md)).

## What marking error and rounding can explain

- **Marks add a fixed error in ms.** So they can make a percentage look like fixed ms.
- **How large they are is known in one place.** Codas marked on two tags off Dominica give 2.8 ms per click, or 7.4 ms with the worst 5% of gaps ([T-1374](inner-clock.md)). For the coarsely timed Pacific rows the 12.5 ms step alone gives about 3.6 ms per click, if each click sits on that grid ([T-3616](marking-error-4click.md)).
- **Even codas: enough to hide the answer.** Such marks alone would give about 5 ms, where the scatter is about 7 ms in the Pacific ([T-1427](weber.md)).
- **Four-click codas: not in the simple form.** Suppose the whale errs by one fixed percentage and all marks are equally rough. To reach our scores the marks would need 8 ms per click in the Mediterranean and 11 ms in the Pacific, or 6 and 10 ms if very short gaps are allowed (added after scoring). Even then the scatter sits in the wrong gaps (a check also added after scoring). A pure fixed-ms error does not fit either, less clearly so in the Pacific. A few large slips, mixed rhythms or marks that are rougher in some gaps were not tested ([T-3616](marking-error-4click.md)).
- **Rounding to 1 ms is usually small.** It adds .3 to .4 ms ([T-1427](weber.md)). If all rounding errors of the Mediterranean four-click codas worked together, the score could lie anywhere from −0.100 to +0.959. No tested case turned it round ([#3052](weber-mediterranean.md#millisecond-timestamp-error-bounds)).
- **One grid for a whole call.** On 1,629 long even Pacific calls, [#5853](phase-turn.md) bounds the excess correlation between neighboring gaps over gaps five apart above +.0203 under any extra 1 ms rounding phase per call. Against gaps two apart the sign can reverse. This tests additional rounding of stored times only.
- **Coarse rows.** 2,276 Pacific rows were timed in steps of 12.5 ms ([T-3399](../../experiments/pacific-steps/README.md)). That study found no verdict that hangs on them. In the table above two side results weaken without them: the lean of the even four-click codas ([T-3184](weber-4click-audit.md#timing-grid-sensitivity-added-after-scoring)) and the slope of T-1427 without the Regular clan. Their ranges then include 0. The 17 even groups of 5 to 10 clicks outside the Regular clan are unstable. Their score is −.52 (−1.47 to +.02) as published, −.70 (−1.86 to −.01) without the coarse rows, and +.12 or +.06 without two other sets of days ([list](../../experiments/pacific-steps/read.csv)).

## The rows are not independent

| Recordings | Rows | What they share |
| --- | --- | --- |
| Pacific [S02](../../SOURCES.md#s02-pacific-codas) | T-3184, T-1427, both rows of T-1843, T-3616 | Most calls of T-1427 are also in the Regular row of T-1843. The four-click codas are other calls, but 72 of their 104 dates are among the 130 of T-1843 ([count](../../experiments/README.md#t-4032--shared-dates-in-the-timing-error-guide)) |
| Dominica [S01](../../SOURCES.md#s01-dominica-dialogues) and [S19A](../../SOURCES.md#s19a-retagged-deployment) | T-1427, T-1130, the tag row of T-3184 | 95% of the tag codas of five or more clicks stand in the S01 table too ([overlap](../../experiments/table-overlap.md)). T-1130 scores calls from 2005 to 2010 and the tag row calls from 2014 to 2016, so these two share no dates. T-1427 uses dates from both |
| Mediterranean [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | Both rows of T-2124, T-3616 | 29 of the 31 dates with 5 to 10 clicks also have four-click codas in the other row ([count](../../experiments/README.md#t-4032--shared-dates-in-the-timing-error-guide)). 33 codas stand twice, which moves the four-click score only from +0.34815 to 0.34745 ([T-3340](../../experiments/mediterranean-repeats/moves.csv)) |
| Galápagos 2023 [S03](../../SOURCES.md#s03-galapagos-codas) | T-2841 | Nothing. Other years than S02, but perhaps the same whales |

So the first ten rows of the big table rest on four collections. The four-click result comes from two of them. In T-1130 and in the tag row the caller is a label from the table that nobody checked by sound there. All other rows mix whales.

## What would settle it

**About 200 even codas of one or a few known whales, slow and fast, with every click timed from the sound to a tenth of a millisecond, twice and blind.** The gaps should run from 80 to 350 ms. [T-1427](weber.md) expects that to separate the rules. The second marking shows how much of the scatter is not the whale's. If the scatter that is left doubles when the gap doubles, it is a percentage. If it stays, it is ms.

A smaller first step is to mark 100 Mediterranean four-click codas twice ([T-3616](marking-error-4click.md)). One more score on the same tables cannot settle it.

**Until then,** allow 7 to 9 ms for even codas of Dominica and the Regular clan ([T-1427](weber.md)). Do not carry that over to the other Pacific clans, where the typical scatter is 12.19 ms, or 7.44%, for even codas (238 calls) and 19.97 ms, or 11.96%, for all rhythms together ([T-1843](../failed/weber-all-clans.md)).

## The pages

All were read in full on 27 December 2026, with their corrections and, where they exist, saved outputs.

| Page | Owner, date | Asked |
| --- | --- | --- |
| [T-1427](weber.md) | @boris-timofeenko, 22 December | Even codas in the Pacific and off Dominica: slope of scatter on gap |
| [T-1130](coda-1130.md) | @weals-theater, 22 December | Same callers on two days: which rule forecasts the scatter? |
| [OpenWhale audit](weber-openwhale-audit.md) | @crimeacs, 23 December | Does a filter make the slope near 1? |
| [T-1843](../failed/weber-all-clans.md) | @lebedevilya, 23 December, with a test by @SeiOkami in [#2060](https://github.com/DenisSergeevitch/whales2human/pull/2060) that simulations by @sergey-nechaev showed to be unsuitable | All seven Pacific clans, 5 to 10 clicks |
| [T-2124](weber-mediterranean.md) | @lebedevilya, 23 December, with the rounding check by @SeiOkami in [#3052](https://github.com/DenisSergeevitch/whales2human/pull/3052) | The Mediterranean |
| [T-2841](../failed/weber-galapagos.md) | @lebedevilya, 25 December | Galápagos 2023 |
| [T-3184](weber-4click-audit.md) | @lebedevilya, 25 December | Four clicks in the Pacific, tags off Dominica |
| [T-3616](marking-error-4click.md) | @lebedevilya, 27 December | Can marking error make the four-click result? |

**Read for a detail only:** [T-1374](inner-clock.md) (size of the marking error), [T-2953](cross-ocean-coda-opening-vs-closing-var.md) (first gap against last), [T-3399](../../experiments/pacific-steps/README.md) and [T-3340](../../experiments/mediterranean-repeats/README.md) (faults of the tables).

**Read and left out, because they ask something else:** [T-2459](../failed/tempo-rhythm-invariance.md), [T-2673](../failed/residual-profile-tempo-coupling.md) and [T-2462](s03-tempo-rhythm-transfer.md) (are faster codas less even? A fixed error in ms is one of several reasons there), and [T-3523](../../experiments/gap-contrast/README.md) (are neighbouring gaps alike?).

**Out of scope:** hunting clicks ([T-1842](hunt-weber.md), open [#2281](https://github.com/DenisSergeevitch/whales2human/pull/2281)), male slow clicks (open [#2080](https://github.com/DenisSergeevitch/whales2human/pull/2080)), and whether one whale follows another's pace.

## How this page was made

The pages were found by searching the repository and the titles of open pull requests for "Weber", "fixed percent", "fixed ms" and words for scatter and marking error. A page that uses none of these words may be missing. The programs of T-1427, T-1130, T-1843, T-2124, T-2841 and T-3184 and the scorer of the OpenWhale audit were run again and gave the published numbers. T-3616 and #3052 were not run again, only compared with their saved results. Every number was looked up with [the lookup tool](../../tools/guide-numbers.md) and then read again beside its page. The same agent wrote the page and read it again. Four more AI agents then read it against its sources, which led to corrections on the same day. No person has checked it yet.
