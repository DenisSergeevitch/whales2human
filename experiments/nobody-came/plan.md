# Do our "visit" tests see a loss when nobody came?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before the score.

## Question

Seven recent pages of this contributor ask the same kind of question. Something comes (pilot whales, killer whales, a ship, a boat, a gale). Are whales heard or met less in the hours or days after than at like times on other days? Five pages print small losses of 7 to 12%, one prints 24%.

**Test.** We move all arrivals to dates when nobody came and run the published programs unchanged. How often, and by how much, does each still print a loss or a gain?

Two answers are possible and they predict different numbers.

- **The design itself gives a loss.** It picks arrivals with whales in the hours before, so it picks a high point. Afterwards numbers fall by themselves. Then moved arrivals show a loss too, and small printed losses mean nothing.
- **The design is sound.** The comparison times are picked by the same condition, so they fall in the same way. Then moved arrivals show about 0.

## The pages

| Page | What comes, and who may react | Arrivals scored | Printed loss (95% range) | Printed answer | State |
| --- | --- | ---: | --- | --- | --- |
| [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752) | pilot whales, sperm whales, Gulf of Mexico | 122 | 12.4% (3.0 to 22.0) | no change by a quarter | open |
| [T-2769](https://github.com/DenisSergeevitch/whales2human/pull/2769) | pilot whales, goose-beaked whales, Cape Hatteras | 752 | 23.8% (15.0 to 32.7) | quiet after pilot whales | open |
| [T-2672](../../theories/failed/killer-whale-visits.md) | killer whales, sperm whales, Alaska | 85 | 6.7% (−11.3 to 23.4) | no, by a hair; the page says "cannot tell" | merged |
| [T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) | ships, sperm whales, Gulf | 757 | 0.8% (−14.4 to 14.0) | no loss of a fifth | open |
| [T-2757](https://github.com/DenisSergeevitch/whales2human/pull/2757) | boats, goose-beaked whales, Guadalupe | 106 | 6.8% (−5.3 to 17.8) | no loss of a fifth | open |
| [T-2774](https://github.com/DenisSergeevitch/whales2human/pull/2774) | gales, sperm whales, US east coast | 516 | −0.9% (−11.0 to 9.3) | no loss of a fifth | open |
| [T-2777](https://github.com/DenisSergeevitch/whales2human/pull/2777) | pilot and false killer whales, sperm whales, Azores | 160 | 8.6% (1.8 to 15.4) | no change by a fifth | open |

An eighth study, a repeat of T-2752 in the Atlantic, had no score when this was written and is left out.

## Closest work, and what was already seen

The list from which this question was taken said that none of these programs had been run on wrong dates. **That is not so.** Each plan or page has such a trial, each made in its own way:

| Page | How its own trial moved the arrivals | Mean loss | False answers "loss" / "gain" |
| --- | --- | ---: | --- |
| T-2752 | each visit alone, up to 60 days, to times without pilot whales | +0.2% (another run −0.1%) | 3% / 2% |
| T-2769 | the whole table by 14 to 1,081 days round the end. Real visits do not count | −2.4% | 0% / 1% |
| T-2672 | weeks of visits, 3 to 60 days | −2% | 0% / not in its rule |
| T-2706 | each ship alone, up to 40 days | −0.9 and −2.5% | 1% / not in its rule |
| T-2757 | each boat alone, up to 40 days | −0.1% | 1% / not in its rule |
| T-2774 | the whale record against the wind, 14 to 60 days or whole years | +0.2% | 1.5% / 2% |
| T-2777 | each arrival to one of its own comparison days | −0.6% | 0% / 0% |

So a large bias is not expected, and I know that. **What these trials leave open:**

1. **Clusters.** Real arrivals come in bunches. In four trials each arrival moved alone, which breaks the bunches and can make chance look too small.
2. **Season.** Only two trials could move by a year.
3. **Real visitors at the wrong date.** T-2769 first withdrew its "yes" because visits pretended one to three days off also showed a loss (15.2%). They had hit real pilot whales. The ones that hit none showed −3.3%.
4. **Honest ranges.** Does the printed 95% range leave out 0 in 5% of the tables where nothing happened?
5. **The suspected cause** was never shown. What would a program print that does not match the hours before?
6. **One table** with the same rule for all pages.

[T-1674](../../tools/null-bench.md) by @yesetsissenov did the same for eight comparisons used on *exchanges of calls* and found that seven said "found" too often. This is its idea on another design. Outside whales, moving events to dates without one is known as a placebo test. For example, [Coglianese and Fang](https://www.federalreserve.gov/econres/feds/an-evaluation-of-difference-in-differences-methods-using-placebo-event-studies.htm) ran 134,000 such event studies on methods for economic data (known to me from the summary only). A search with two engines found none for click records.

All printed results were known when this was written. So this is an audit of finished pages, with no unseen recordings.

**One number of this study was seen too early.** A slip in the program ran the *naive* count for T-2752 on the real whale table instead of a made-up one, with 20 moved tables: 37% more than at all free times, 12% fewer than in the hour before. It is reported without a verdict and decides nothing. The slip is mended. No other line was run on real whales with moved arrivals.

## Data and programs

The programs at these commits. [bench.py](bench.py) checks their SHA-256 and stops if one differs.

| Page | File | Commit |
| --- | --- | --- |
| T-2752 | experiments/pilot-whale-visits/arrivals.py | 0cbf79c8c |
| T-2769 | experiments/quiet-for-pilot-whales/quiet.py | 01a189d22 |
| T-2672 | experiments/killer-whale-visits/visits.py | main, d0d2231da |
| T-2706 | experiments/ship-passes/ships.py, passes_2015.csv, passes_2016.csv | 5309d7d58 |
| T-2757 | experiments/boat-starts/boats.py | 66bf77928 |
| T-2774 | experiments/gale-leave/gale.py | 57dcc351a |
| T-2777 | experiments/azores-visitors/visitors.py | 27750d179 |

The tables are those of the seven pages, with their checksums in each page's `inputs.sha256`. Nothing new was downloaded. With the real arrivals the set-up prints the seven published losses to a tenth of a point ([real.txt](results/real.txt)). Ranges differ by up to 0.6 points, because 1,000 draws are used instead of 2,000 or 4,000.

**Changes to the programs: none in any rule.** `boats.py` is loaded without its last line, which starts it. For gales the program gets a wind table with the moved gales written in, and only these are scored.

## How arrivals are moved

- **All arrivals of a page move together by the same number of whole days.** So bunches, lengths, hours of the day and, for gales and killer whales, the order of the recorders stay.
- **Those that cannot land** try the next number of days, again all together, up to 60 times. What still finds no place is left out and counted.
- **Where one may land.** Only at a time that meets the condition the page itself sets for its comparison times, so clear of real arrivals: 3 h either side (T-2752), 75 minutes (T-2769), 12 h (T-2672), 2 h (T-2706), 4 h, also from the hum of ships' hull cleaning (T-2757), 72 h (T-2774), a day with trips, no visitor on it and on the three days before (T-2777). Two moved arrivals keep the distance that makes two real ones separate.
- **Comparison times** stay clear of the *real* arrivals, as on the pages. On T-2672, T-2757, T-2774 and T-2777 they are also clear of the moved ones, because the program needs them in its table.
- **All arrivals move, with or without whales before.** The program then picks those with whales, as it does with real ones.
- **Two sets of dates.** *Days*: 14 to 60 days earlier or later. *Year*: one or more whole years earlier or later, give or take 30 days, so the season stays. T-2706 has no *year*: its recordings last four to twelve months.
- **The other visitor.** T-2769 compares with visits of common dolphins. They are moved in the same way.

**400 tables per page and set, 5,200 in all**, seeds fixed in the program. Places found, counted without looking at whales ([count.txt](results/count.txt)):

| Page | Arrivals in the table | New dates found, *days* | *Year* |
| --- | ---: | ---: | ---: |
| T-2752 | 298 | 298 | 298 |
| T-2769 | 1,552 | 1,298 to 1,322 | 1,402 to 1,419 |
| T-2672 | 252 | 248 | 211 to 231 |
| T-2706 | 2,224 | 1,544 to 1,585 | |
| T-2757 | 194 | 189 to 194 | 169 to 171 |
| T-2774 | 588 | 538 to 559 | 498 to 507 |
| T-2777 | 263 | 256 to 258 | 258 to 262 |

## Decision

**A page is "biased"** if in *days* or in *year*

- the mean loss is off 0 by the limit of the page or more, or
- it prints "loss" or "gain" in more than 5% of the tables, and the lower end of the 95% range (Wilson) of that share is above 5% too.

The limit is 3 points. It is higher where one single record can lean that much by chance (next section): 3.5 for T-2774, 5 for T-2777, 8.5 for T-2757.

**A page is "clean"** if neither holds in any set and the share of false answers is at most 5% in each. Otherwise it is "in between".

| Answer to the question | Condition |
| --- | --- |
| **The design misleads** | two pages or more are biased |
| **The design is sound on these tables** | no page is biased and at least five are clean |
| **Mixed** | anything else. Then only the single pages are read |

All conditions that a page counts as a loss count here: "yes" and "fewer, perhaps hidden" (T-2757), the four kinds of "fewer" (T-2774), "pilot" and "both" (T-2769).

**Beside each printed loss** stand the mean of its moved tables and what remains: printed loss minus that mean, plus or minus 1.96 times the scatter of the moved tables. The moved tables often hold another number of scored arrivals, so the scatter is multiplied by the root of (scored in the moved tables / scored on the page). Then the share of moved tables that stray as far from their mean as the printed loss does. At or below .05 in every set: "more than when nobody came". Else: "no more than when nobody came can give". With seven pages one such word in twenty comes by chance, so Holm's correction over the seven larger shares is given too.

**No page gets a corrected loss or a new verdict out of this.** I report the size and set the numbers side by side. If a page is biased, its printed loss is said to be unusable until its rule is changed and tried on new data.

**Reported without a verdict:** the mirror (the same with time turned round), its mean and scatter; the share of ranges that leave out 0 (above 10% I call the range too narrow); and

- **hit:** 200 tables as in *days*, but arrivals may land on real ones. The error of T-2769. Not for gales, where two gales would melt into one.
- **naive:** 100 tables for T-2752 and T-2769, without the matching of the hours before. Loss against all free times at that hour, and against the hour before the arrival.
- **plant:** 100 tables as in *days*, with one tenth of the pieces, minutes, clicks or days taken away after each moved arrival. The bench must find about 10 points.

## Can this bench be fooled? Trials on made-up whales

Before the plan the bench ran only on made-up whale records. Each keeps the true calendar, all gaps in the record and the true arrivals. The whales come in random bouts, longer or shorter for weeks at a time, with no link to anything ([made.txt](results/made.txt), [made2.txt](results/made2.txt)). 40 moved tables each.

| Page | Mean loss in 8 records, *days* | *Year* | Twice the lean of one record | Limit |
| --- | --- | --- | ---: | ---: |
| T-2752 | −2.5 to +0.8% | −1.8 to +1.1% | 2.8 | 3 |
| T-2769 | −1.7 to +1.2% | −1.0 to +1.6% | 2.6 | 3 |
| T-2672 | −2.1 to +1.1% | −1.6 to +0.8% | 2.2 | 3 |
| T-2706 | −0.6 to +1.2% | | 1.4 | 3 |
| T-2757 | −4.9 to +9.4% | −1.5 to +8.6% | 8.6 | 8.5 |
| T-2774 | −2.3 to +2.8% | −1.5 to +3.0% | 3.4 | 3.5 |
| T-2777 | 0.1 to 4.5% | −0.2 to +5.0% | 5.0 | 5 |

- **One record can lean.** All moved tables of a page use the same whale record. Their mean is then not exactly 0 even with a perfect design. "Lean" is the root mean square of the means of the 8 records.
- **False alarms of the rule above.** The limits come from the 8 records above. On 6 fresh records with the same number of moved tables the rule was run again: of 78 sets 76 were clean, one "biased" (T-2769, −5.1%) and one "in between". So five of the six records would have been called sound, one mixed and none misleading.
- **T-2777 has a hand-set factor.** Its program raises all expected numbers by 3.5%, because its own trials gave that much more on busy weeks. In made-up records, where whales have no link to the number of trips, this factor makes a loss of 3.5% by itself. So it was set to 1 for the made-up records only. The planned score keeps it.
- **Planted loss of one tenth,** two records each: found 9.0 and 9.1 (T-2752), 10.4 and 9.2 (T-2672), 9.4 and 8.8 (T-2706), 8.8 and 8.0 (T-2757), 7.8 and 12.3 (T-2774), 10.4 and 13.4 (T-2777). T-2769 showed only 5.4 and 4.5, because its many moved visits spoil each other's comparison times. In *plant* they now count as visits there: 9.6 on one record, with 291 instead of 498 visits scored.
- **Planted fault: no matching.** On two made-up records the naive count shows 30 to 36% *more* whales than at all free times and 18 to 22% *fewer* than in the hour before, though nobody came. So the bench sees the fault that we look for ([controls.txt](results/controls.txt)).

## Predictions

| Page | Mean loss | False "loss" or "gain" | Printed loss against moved tables |
| --- | --- | --- | --- |
| T-2752 | within 1 point of 0 | 3 to 6% | more than when nobody came |
| T-2769 | −3 to 0% | under 2% | more |
| T-2672 | −3 to 0% | under 2% | no more |
| T-2706 | −3 to 0% | under 3% | no more |
| T-2757 | within 3 points of 0 | under 3% | no more |
| T-2774 | within 1.5 points of 0 | 2 to 5% | no more |
| T-2777 | within 2 points of 0 in *days*. *Year* open: its factor of 3.5% was set on nearby days only | under 3% | on the edge |

My expected answer is "sound". *hit*: 10 to 18% for T-2769, within 5 points of 0 elsewhere. *naive*: a gain of 25 to 45% against all free times, a loss of 8 to 25% against the hour before.

**What would count against me:** a mean loss of 3 points or more on two pages, or false answers clearly above 5%.

## What this cannot show

- **Visitors that choose their time.** Moved arrivals fall on days that have nothing to do with whales. If pilot whales come in poor weeks, or just as sperm whales leave, a real table shows a loss that no moved table shows. The mirror looks for the first. Nothing here looks for the second.
- **That a printed loss is a reaction.** "More than when nobody came" says that the loss belongs to the arrivals, not why.
- **That a "no" is right.** The power of each page is on the page.
- **Independent proof.** Same tables, same programs, same author. One whale record per page.
- **Other designs.** It says nothing about tests of codas or tags.

## Notes added after the score

25 December 2026. Nothing above was changed.

- **Bunches do not all stay.** "All arrivals move together, so bunches stay" is true of the first try only. Those that cannot land try other moves, so a table holds 5 to 50 different moves and on five of seven pages fewer than half of the neighbours keep one move in *days*. Found by @DenisSergeevitch. [Counts](results/corrections.txt).
- **400 tables are not 400 independent tries.** *Days* has 94 possible first moves. Also his point.
- **The gales did not get the condition of their page.** They landed only where no real gale followed within 72 hours. The page's comparison hours do not ask for that. And about 550 moved gales were written in beside 588 real ones, which changed the comparison hours.
- **"A search found none for click records" was too broad.** See the sources of the [result page](../../theories/failed/nobody-came.md#sources).
- **Holm's correction** was missing in `bench.py`. It is in `after_review.py`.
