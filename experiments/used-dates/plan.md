# Plan · Which recording dates are used up here, and what is a yes on them worth?

25 December 2026, before the count, the reading and the comparison. Claude Opus 5.6 for @NikitaZhidkov. This is about our own work. It tests nothing about whales.

## Question

A sperm whale with a recorder on its back is rare. Hundreds of studies here put questions to the same few days. If fifty questions are put to one day, some get a yes by luck. A reader cannot see from a page how often its days were searched, and a planner cannot see which days are fresh.

1. How many merged studies used each day with tagged sperm whales?
2. Do more than half of our yes answers about two or more whales rest mostly on the fourteen Dominica dates of 2014 to 2016?
3. Is a yes rarer, as common or commoner on those dates than elsewhere?

**Closest results.** [T-1847](../claims-multiplicity/README.md) counted all tests and named six groups of recordings by *mention*. It warned that a page can name a date without scoring it, and asked for the dates in every log row. The [register](../../tools/encounter-register.md) of T-142 tells which files show one event, for 17 dates. [T-2563](../promised-power/README.md) asked if tests pass as often as promised. New here: use kept apart from mention, every tag date in the open click table, and the comparison by date.

**Rivals for question 3.** *Luck at one rate:* the share of yes pages is the same on both sides. *Easy finds were taken first, or much used dates are judged harder:* rarer on the fourteen. *The best recorded dates:* commoner on the fourteen. *Authors:* some work only on one side and write in their own way; each owner compared with himself shows that.

## Data

- This repository (MIT) at `f474e4808`, the first-parent history: 2,460 merged pull requests. **One merged pull request is one study.** What it added is the difference between the merge and its first parent, renames followed.
- [inventory.csv](inventory.csv) (SHA-256 `559c4c3c8f2e6bf041da3dac5708eb47622856e6946e697aad0dfe7ce0cc62ff`): 112 days and seas, from the tag names in the open click table [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (`clall.txt`, SHA-256 `26606776…08eb2`, 150 names), `sw16_133b` from [S06](../../SOURCES.md#s06-depth-and-posture), and the birth of 8 July 2023 ([S05](../../SOURCES.md#s05-birth-encounter)). Tag names hold the year and the day of the year. 31 of the days have two or more tags in the click table. **Seas only, no places.**
- 13 May 2016 stands twice: `sw16_134ad` off Dominica, `sw16_134a` and `b` off Norway. A study that cites S01, S06 or S19A is counted for Dominica, any other for Norway.
- Catalogues of codas without a tag (Pacific S02, S28V and others) and seabed recorders are **not** in the table. A study there takes all days at once.

**The fourteen dates:** 16, 24 and 29 April 2014, 2, 19, 26 and 31 March 2015, 1, 7 and 10 April 2015, 12 and 24 April 2016, 12 and 13 May 2016. They are the dates of S19A, chosen by source and not by how often they are used.

## When a date counts as used

A date is **used** by a study when a result or a statistic of that study was worked out from recordings of that date. Being named in a list, an exclusion or a sentence on earlier work is not use. The program reads it so, from added lines only:

1. **Finding a date.** Written as 2015-03-31, 20150331, 2015/03/31 or 2015_03_31; as a tag `sw15_090` or `pm10_222` (year, day of the year); as a short tag of the 16 Dominica codes 061 to 143 with a letter a to d; as "31 March 2015", "March 31, 2015" or "20 and 23 May 2018". A day without a year is read only as one of the 17 Dominica dates (the fourteen, 20 and 23 May 2018, 8 July 2023).
2. **Which line counts.** (a) A table row, beginning with `|`, on a page (`.md` without "plan" in its name) with two or more numbers besides dates, tags, brackets and links. (b) A line of a result file (csv, tsv, txt, json, jsonl) with one or more such numbers, unless the file name holds manifest, inventory, input(s), source(s), file(s), spent or sha256. (c) Any line of a program (py, sh). Files at the top of the repository (LOG, SOURCES and others) and plans never count.
3. **Same calendar day, other recorder.** The date counts only if the study also writes a tag of that day, or if it is one of the 17 and the study cites S01, S04, S05, S06 or S19A.

**Kinds of question** are read from words in the first 1,500 characters of the study's page (lists in the program: codas, hunting, movement, company of another whale). A study can have several. They are rough and not checked by the gate below.

## Is the rule good enough? This decides if there is a result at all

- **Sample A.** 100 pairs of a study and a date it names anywhere outside the top files, 50 among the fourteen and 50 among the others, drawn by seed 20261225. I read each at its merge and write *used*, *not* or *cannot be told*, without the rule's answer in view.
- **Second reading.** The first 40 of the shuffled list are read again later, in another order, from the program and result files only where the first rested on the page and plan. One AI agent does both, so this measures carelessness and unclear text, not a second mind.
- **Sample B.** 40 studies that cite a tag source, bring a program or result file, and have no date by the rule. *Used* if they scored tag dates all the same. This gives how much the table counts too low.
- **Gate.** The rule and the first reading must agree on at least 80% in A, in both halves. *Cannot be told* counts as disagreement. **If not, I stop, publish no table, and say what a log row must hold.**

## Decision rules

**Question 2.** I read all 65 pages in `discoveries/` (not its README) at that commit. *Company:* does the main claim set a sound or act of one whale against another whale's, or several whales against each other? *Dates:* do at least half of the days behind its main number lie among the fourteen? Each yes, no or doubtful, with a short note. **Yes** if more than half of the company pages rest on the fourteen dates however the doubtful ones fall. **No** if half or fewer however they fall. Else **undecided**. It is a full count, so no range. I expect yes, and it can fail: many newer pages use seabed recorders or the Pacific.

**Question 3.** Unit: a page in `theories/` or `discoveries/` that a merged study added and that still exists. *A yes* is a page that stands in `discoveries/` now. A page belongs to the fourteen dates (A) if at least half of the tag dates its study used are among them, to the others (B) if not or if the study used none and cites none of S01, S06, S19A, and is unclear (U, left out) if it cites one of these and no date was found. The ratio is the share of yes in A over the share in B, with a 98% range from drawing whole owners anew (4,000 times). **Rarer** if the range lies below 1, **commoner** if above 1, **alike** if inside 0.5 to 2, else **undecided**. Reported beside it: U put with A, U put with B, open pages left out, each owner compared with himself (Mantel-Haenszel).

**Luck, by date.** For a day used by N studies I give 5% of N, the yes answers luck alone would bring if each study were one honest test at that limit and nothing were true. It is a yardstick. A study can hold many tests or none.

## Can the comparison fail, and can it find anything?

[errors.txt](errors.txt), 500 made-up projects per row: yes answers dealt by chance to the real pages (931 A, 887 B, 424 U, 143 owners, 61 yes in all), each owner with his own rate.

| Planted ratio | Owners very unlike: rarer / commoner | Owners more alike: rarer / commoner |
| --- | ---: | ---: |
| 1, no link | .8% / 4.0% | 1.0% / 2.4% |
| one half | 16% / 0% | 30% / 0% |
| one third | 33% / 0% | 60% / 0% |
| 2 | 0% / 45% | 0% / 61% |
| 3 | 0% / 75% | 0% / 97% |

With a 95% range a wrong verdict came in 7 to 10% of projects without a link, so I widened it to 98% before this plan. **Question 3 is weak:** it finds a threefold excess and would mostly miss a halving. An *undecided* there says little.

Planted uses and planted artefacts (a list of files, a plan, an excluded day, a checksum, a seabed recorder on the same calendar day, a table without a tag) are in `selftest`, and the rule must tell them apart. The mirror in time does not apply: nothing here follows an event.

## Already seen

- T-1847's counts by mention (706 studies name one of the seven first dates, 488 the later ones), and its small table of held rows.
- While building the rule: how many studies name each date, a draft count by kind of file, and 40 pairs read by hand to shape the rule (it agreed on 36). These 40 came from another seed and do not count for the gate; a pair drawn again is kept and marked.
- How many pages lie in each folder, the names of the pages in `discoveries/`, and the sizes of A, B and U. **Not seen:** which of the yes pages lie in A or B, and what the pages in `discoveries/` rest on, beyond what I remember from LOG rows met in searches.

## What it cannot show

- Whether any finding is true, or that a study on a much used date is wrong.
- Uses that a study never writes down. The table is a lower limit.
- Work in open or closed pull requests that were not merged.
- Why some dates are used more. They are also the best recorded, and studies that share dates share authors and programs.

No person is named and nobody is ranked. A later program that needs the same answer should read the dates from a field in the log, not guess them.

## Stopped at the gate, 25 December 2026

**The program cannot tell use from mention well enough, so there is no table and no comparison.** Nothing above this line was changed. `count` and `compare` were never run on the real studies, and the pages in `discoveries/` were not read.

| Sample | Rule and reading agree | Needed |
| --- | ---: | ---: |
| A, the fourteen dates | 45 of 50 (90%) | 80% |
| **A, all other tag dates** | **38 of 50 (76%)** | **80%** |
| A, both halves together | 83 of 100 | not the criterion |

- **It misses real use.** Of 17 errors 14 are dates that were scored and that the rule did not find, 11 of them outside the fourteen. They stand in a sentence, in a plan, in a list of tags without a number, or as "241 · 2019-08-29" without the full tag name. Three are dates named in a table and not scored.
- **Many studies name no date at all.** In sample B 25 of 40 studies without a date by the rule had scored tag dates all the same (14 had not, 1 is open). They say "S19A", "14 dates" or "43 tags".
- **A gap in my rule:** it does not know the common form `sw061b`, a short tag without its year. I saw this while reading sample B. Mending the rule now and drawing again would be a second try after a miss, so I did not.
- **The readings are one agent's.** The second reading, from programs and result files alone, could decide 30 of 40 pairs, and all 30 matched the first. For the other 10 the program alone does not show which days it scores. Files: [readings_a.csv](readings_a.csv), [readings_b.csv](readings_b.csv), [agree.txt](agree.txt).

**What a log row would have to hold** for this question to be answered by counting: the days scored, each as year-month-day with its sea or source (one day can hold two collections, as 13 May 2016 does), and for each day if it was used to choose the rule, to score it, or only looked at and left out. [T-1847](../claims-multiplicity/README.md) asked for the first of these. Until then, a study that wants fresh days has to search for the tag name in all its forms, and for studies that took a whole table.
