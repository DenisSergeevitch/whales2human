# T-2796 · Do the numbers of a question guide stand on the pages linked beside them?

**[A read-only lookup](check_guide_numbers.py) finds 377 of 394 numbers of the five question guides on a file linked on the same line. The other seventeen are not errors.** It also measures itself: with its last digit raised by one, a number would still be "found" in 68% of cases with one or two digits and in 30% of longer ones. So it is a first pass that finds lost links, and it cannot replace a second reader.

@lari4 · [#2796](https://github.com/DenisSergeevitch/whales2human/pull/2796) · by Claude Code (Fable 5.2) · asked for in [#2704](https://github.com/DenisSergeevitch/whales2human/issues/2704) by @AndreyBobrov, whose [count.py](../experiments/listener-summary/count.py) of [#2703](https://github.com/DenisSergeevitch/whales2human/pull/2703) first did this lookup for one guide

A tool. No recording was read, no result was rescored and no guide was changed. Exploratory: the rules below were settled while looking at these five guides, at `1c077dd60`. Two of the guides were then rewritten on `main` by [#2737](https://github.com/DenisSergeevitch/whales2human/pull/2737). The counts here are for `6b00e8d6d`. No rule changed with that merge. Rules did change [after a review](#changed-after-review-25-december), which left these counts as they were.

**Since 27 December the tool carries [a list of the numbers read by hand](#the-accepted-list) and runs with the [offline checks](offline-checks.md).** On eleven guides at `b4fde0c609` it looks up 2,159 numbers and does not find 102. All 102 were read: [none is unsupported](#not-supported-by-any-linked-page). The follow-up is [#4214](https://github.com/DenisSergeevitch/whales2human/pull/4214).

**Two earlier checks look numbers up too.** [T-2244](../experiments/discovery-numbers/README.md) by @makifag ([#2244](https://github.com/DenisSergeevitch/whales2human/pull/2244)) looked up the numbers of 21 discovery pages in what their commands print, and it already measured how often an altered number is still found. Its open track asks for the same check on pages of `theories/current`. This tool does another lookup there: it sets a guide beside the pages it links, not beside the output of a program, so that track stays open. [T-2625](../experiments/stale-quotes/README.md), also by @makifag ([#2625](https://github.com/DenisSergeevitch/whales2human/pull/2625)), searches quoting pages for numbers that the quoted page no longer prints. The rules below are this tool's own, so its shares cannot be set beside theirs.

## Use it

Python 3.11 or later, from the repository root. No packages, no network, no datasets. It takes about a second.

```sh
python3 -I tools/check_guide_numbers.py                  # the pages linked under "Start with a question"
python3 -I tools/check_guide_numbers.py PAGE.md          # your draft
python3 -I tools/check_guide_numbers.py --all            # also rounded numbers, numbers without a linked file and links not read
python3 -I tools/check_guide_numbers.py --chance         # what a found number is worth, see below
python3 -I tools/check_guide_numbers.py --strict         # exit 1 if a number is not found or a link does not lead where it says
python3 -I tools/check_guide_numbers.py --accepted       # leave out the numbers already read by hand, exit 1 for a new one
python3 -I tools/check_guide_numbers.py --accepted PAGE.md   # the same for one guide
python3 -I tools/check_guide_numbers.py --accepted --all # also print each number of the list with its kind and reason
python3 -I tools/test_check_guide_numbers.py             # tests on a made-up guide
```

Each line of the output names a number, its line in the guide and the files where it was looked for. If files linked elsewhere in the guide hold exactly this number, up to three of them are named, and "and 4 more" says how many are left out. A file that holds more of the numbers missing on that line is named first. A file that holds the number only as a longer one that rounds to it is not named.

The tool exits with 2 when it cannot start: a page that is not a file of this repository, an index whose table under "Start with a question" links no page, or, with `--accepted`, [a list](#the-accepted-list) that cannot be read as one.

## The five guides

The pages linked in the table of [Start with a question](../theories/current/README.md#start-with-a-question). [Output](../experiments/guide-numbers/output.txt) of the fourth command above, at `6b00e8d6d`.

| Guide | Numbers looked up | Found | Found rounded | Not found | Links to files here |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Pause](../theories/current/pause-summary.md) | 109 | 98 | 3 | 8 | 63 |
| [Joint starts](../theories/current/joining-summary.md) | 144 | 118 | 20 | 6 | 74 |
| [Coda choice](../theories/current/coda-choice-summary.md) | 33 | 33 | 0 | 0 | 30 |
| [Movement and hunting](../theories/current/listener-summary.md) | 103 | 98 | 2 | 3 | 70 |
| [Listener map](../theories/current/listener-map.md) | 5 | 5 | 0 | 0 | 9 |
| **All** | **394** | **352** | **25** | **17** | **246** |

- **All 246 links lead to a file and, where they name one, to a heading on it.** None leads to a folder, a picture or a file over 5 MB.
- **Not looked up:** 92 years and days of a date, and 165 numbers on lines without a linked file. 86 of those are on the listener map, which gives its numbers in tables without links.
- **28 links were set aside.** They lead to `SOURCES.md` or `experiments/README.md`, which hold so many numbers that nearly any number is found there.

## The seventeen, read by hand

| Guide, line | Numbers | What they are |
| --- | --- | --- |
| Pause, 45 | 7, 36%, 58, 92%, 76% | Results of a simulation run on GitHub, linked on the same line. The tool does not open addresses outside the repository. The page linked beside them, T-901, does not hold them. |
| Pause, 16 | 0.68, 0.43, 1.06 | The cell for the tags of 2018 has no link. The only link of the row belongs to the cell for 2014 to 2016. The three numbers stand on [T-738](../theories/current/own-cycle-2018.md), linked on line 27. |
| Joint starts, 15 | 2.10, 1.51, 2.89 | The same: a cell for 2018 without a link. They stand together on [the May 2018 holdout of T-737](../theories/current/may-wearer-join.md), linked on line 32. |
| Joint starts, 18 | 1.40, 1.65, 0.76 | The same. They stand on [T-493](../theories/current/may-join.md), linked on line 62. |
| Movement and hunting, 69 | 318, 208, 110 | Sums. The [failure map](../theories/failure-map.md) has 162 pages on movement and 46 on hunting, together 208. The 110 are the guide's own count, and 318 is both. `count.py` leaves this line out by hand. |

On the sixth number of the pause line, 4%, the tool is wrong the other way. It calls it found, because T-901 has a 4 somewhere.

**Before #2737,** at `1c077dd60`, the same rules gave 284 numbers and eleven not found: the five of the pause line, the three of line 15 and the three sums. The two rows with a new link, lines 16 and 18, brought the other six.

## What a found number is worth

Two measures, printed by `--chance`. The first asks how often a number is found on a file that the guide links on another line, where it has no business. The second raises the last written digit by one (9 becomes 0) and looks the number up on its own line again.

| | Found on a file of another line | Still found with the last digit raised by one |
| --- | ---: | ---: |
| Numbers of one or two digits, such as 7, 36% or 0.05 | 4,144 of 8,571 (48%) | 167 of 247 (68%) |
| Numbers of three digits or more, such as 254 or 2.54 | 770 of 4,788 (16%) | 44 of 147 (30%) |

So with its last digit raised by one, more than half of the numbers would still pass, 211 of 394. A found number of one or two digits says next to nothing. A longer one is some evidence that the link is right. Before #2737 the last column was 64% and 21%.

**This is one slip for each number, not every slip of one digit.** A recount with the same lookup, which the tool does not print, gave less for other slips: 196 of 394 with the last digit lowered by one, and 1,723 of 3,546 (49%) over all nine wrong last digits. A digit changed in another place was not counted here.

## The rules

- **A line** is one line of the file: a paragraph, a table row or a list item. Fenced code is left out, and so is text between backticks. A fenced block ends as Markdown ends it: on a fence of the same character, at least as long as the opening one, with nothing after it. A second ` ```sh ` inside an open block is code.
- **A linked file** is a link on that line to a file inside the repository, with any ending. The whole file counts, not only the part under the heading named. Links to addresses with a scheme and to the guide itself are passed over and not counted.
- **A link that does not lead where it says** goes to a missing file, to a file outside the repository or to a heading that the page does not have. It is listed and counts for `--strict`. A missing file and a file outside are not read. A page with a wrong heading is read.
- **A link that is not read** goes to a folder, to a file that is not text, such as a picture, to a picture in `.svg`, or to a file over 5 MB. It leads where it says, so it is counted apart, listed only with `--all` and does not count for `--strict`.
- **A ledger is not used:** a file with more than 1,000 different numbers. Among the 135 files these guides link, two are over it at `6b00e8d6d` (`experiments/README.md` with 11,764 and `SOURCES.md` with 1,420). The next has 446.
- **A number** is written with digits, with or without sign, thousands commas, decimals and %. **It may begin with its decimal point:** `.05` and `+.016210` are numbers, as 0.05 and +0.016210 are, in the guide and on a linked file. At `b4fde0c609` 136 of the 2,159 numbers looked up below are written so. A count that wants a digit first gets 2,023 looked up and 107 not found. A dash or hyphen between two numbers makes a range of two numbers. The words of a link count, its address does not.
- **Not a number:** digits inside a word or an ID (`T-1402`, `sw14_119a`, `#2704`, `091a`, `2nd`), a longer dotted number (`3.11.1`), digits joined by a colon, which is a time of day (`14:36:04`) or a ratio (`3:1`), a date written `2026-12-24` and the mark of a numbered list.
- **The mark of a numbered list** is digits, a dot or a bracket and a space at the start of a line, where Markdown would begin a list item: at the start of the file, after an empty line, a heading or a fenced block, when the number is 1, or when it is the next number of a numbered list that is open at the same indentation. A list stays open until a heading, or until a line that starts at the margin after an empty line and is no item. Anywhere else such digits are a number: a sentence that wraps before `1390) are joined` keeps its 1390.
- **On a linked file** the same three rules hold, with three differences. Code counts, fenced or between backticks: on a study page it is often the evidence itself. The mark of a numbered list is left out only on a Markdown page and only outside fenced code. In a `.csv` file a comma separates cells, so `87,254` is 87 and 254, and a quoted cell `"1,944"` is one number. In every other file a comma between digits groups thousands.
- **Not looked up:** a whole number from 1900 to 2099 without comma, sign or %, taken for a year, and a whole number from 1 to 31 next to the name of a month.
- **Found** means the same value is on a linked file of the line. Sign and % are ignored and 8.0 equals 8, so +8.0% is found where the page says 8.
- **Found rounded** means the file has a longer number that rounds to it, half up or half to even. Only a number written with decimals can be a rounded one: 0.03 for 0.0312, never 7 for 6.58.
- **A heading** is checked as GitHub names it: lower case, signs dropped, spaces to hyphens, `-1` for a second heading of the same name. An `id` or `name` in HTML counts too. A heading inside fenced code does not.

## What it cannot tell

- Whether the number means the same thing on the linked page. Direction, unit, denominator and scope need a reader, as [the maintainer wrote](https://github.com/DenisSergeevitch/whales2human/issues/2704#issuecomment-8040406333).
- Whether "undecided" on a study page became "failed" in the guide. We did not try to read that from the words.
- Anything about a number spelled as a word, a number the guide computed, or a source outside the repository.
- A table cell without a link borrows the links of its row. That finds some numbers by luck and flags others that are right.
- A ratio written with a colon, such as 3:1, is not looked up and is in no count.
- In a program, or in a data file other than `.csv`, `200,500` between two values is read as the one number 200500.

## Checks

- [The tests](test_check_guide_numbers.py) build a made-up guide with cases for the rules above and a file outside the folder, which must not be read. They hold a count by hand of what `--chance` must find there, and they compare every file of the made-up folders before and after the runs.
- `count.py` reports no missing number on the movement guide after leaving out two lines by hand. This tool agrees: its three are on one of those lines.
- The 25 rounded numbers were printed beside the longer numbers they match, for example 40.4 beside 40.42 and 0.00002 beside 0.000018. We did not check that each pair is the same quantity.
- When this first version was made, no second program checked the tool, and its only reviewers were agents. Two lookups written anew have since [got the same counts](#checks-of-the-list) for eleven guides at `b4fde0c609`. The seventeen numbers were read by the agent that wrote it. The reviewing agents found the faults below.

## The accepted list

@lari4 · [#4214](https://github.com/DenisSergeevitch/whales2human/pull/4214) · by Claude Code (Fable 5.2) · 27 December 2026 · the next step that the open track of T-2796 named: "A list of accepted sums before it can run with the offline checks."

A change of the tool. No recording was read, no result was rescored and no guide was changed. Exploratory: the kinds below were chosen while reading the same eleven guides that they are counted on.

[`guide-numbers-accepted.csv`](guide-numbers-accepted.csv) has one row for each number that the lookup does not find and that a reader has sorted. With `--accepted` the tool leaves these numbers out and says what is new.

| Column | What it holds |
| --- | --- |
| `guide` | The guide, as a path from the repository root. |
| `number` | The number as the tool prints it: with its sign, its thousands commas and its %, and with `-` for a minus sign. |
| `looked_on` | The files that the tool looked on, as it prints them after "not on". These are the files that the line links. Their order does not count. |
| `kind` | One of the nine kinds below. |
| `reason` | One line that a reader can check: where the number stands, or the arithmetic. |

**A row fits** a number of the same guide, written the same, that was looked for on the same files. The line number is not part of a row, because it moves with every edit of a guide. Each row is used once, so a line that holds 20 twice needs two rows. Rows that are alike stand for one another. **So a number may move to another line, or its sentence may be written anew, and the row still fits** as long as the number and the linked files are the same. This matters most for short values: 57 of the 102 rows below are whole numbers of one or two digits, such as 7, +17 or 36%. Without those written with % they are 34, and 29 of these have no sign.

**What a run with `--accepted` does:**

- A number that is not found and has no row is printed with "not on the list". The run ends with exit 1.
- A link that does not lead where it says is printed. Exit 1.
- A row that fits no number is printed with its row number, which is its line in the file, and with one of four reasons: the guide is no file, the number is missing there on other files (its line got another link, so correct `looked_on`), each such number has another row, or no such number is missing there now (the guide was corrected, or the number was written anew). This does not change the exit code. Remove the row or correct it.
- A number sorted as `unsupported` or `unsettled` is printed on every run with its reason. This does not change the exit code either, see [below](#not-supported-by-any-linked-page).
- A list that cannot be read as one stops the tool with exit 2: no such file, another first row, a row with more or fewer than five cells, an empty cell, a quote that is not closed, a line break inside a cell (every character at which Python's `splitlines()` breaks, as the runner reads the output), a `number` that is not one number, a `kind` that is not among the nine, or a `guide` that is not the plain path of a `.md` page from the root (`./x.md`, `../x.md` and `/x.md` are refused). An empty file is no list. A byte order mark and Windows line ends are read.
- Without pages on the command line the tool checks the pages under "Start with a question" and every other guide that the list names. **So a guide outside that table is checked only while the list has a row for it.** Today these are the two named [below](#eleven-guides-read-by-hand-27-december).
- With pages on the command line only the rows of those pages are used. A page named twice is checked once.
- The rows of a guide that is no longer a file fit nothing and are always printed.
- `--list FILE` reads another list. `--strict` knows no list and cannot be combined with `--accepted`.
- Without `--accepted` the tool prints and exits as before.

**The kinds.** A kind names the first source that the reader found, and the nearest to the line comes first. Look at what the line itself links and cites, then at the files that the guide links on other lines, then further. `SOURCES.md` and `experiments/README.md`, which the tool sets aside as ledgers, are no source here either.

| Kind | Where | When |
| --- | --- | --- |
| `label` | | The digits are no quantity of a study: the version of a model or of a program. |
| `word` | the line | A file linked on the line gives the same quantity in words, such as "nineteen". |
| `computed` | the line, then the guide | The number follows by arithmetic from numbers on files that the guide links, or from other numbers of the line: a sum, a difference, a ratio, a fraction written as percent, a count of the rows of a linked table, a number rounded to a whole number or to a round figure. The reason gives the arithmetic. |
| `outside` | the line | The line cites a web address, and the number stands there: a run, a pull request, a page at a fixed commit, also a page of this repository written as a full address. The tool opens no address. |
| `elsewhere` | the guide | The number stands, as written or as a longer number that rounds to it, on a file that the guide links on another line. |
| `further` | further | The number stands on a file here that the guide links nowhere, for example an output that the linked page links. |
| `own` | nowhere | The guide's own count or choice. No file gives it, and the guide does not say that it comes from a page. |
| `unsupported` | nowhere | None of these, and the linked pages say something else or nothing. A number that may be stale or copied wrongly. The reason says what the page says now. |
| `unsettled` | not known | The reader could not settle it. The reason says what is missing. |

**A kind says where the digits come from.** It does not say that the sentence around them is right. Where a second source is known, the reason names it too.

**The order was rewritten after [the second reading](#checks-of-the-list), to fit what the first reader had done.** First it said "take the first kind that holds", with `elsewhere` and `further` before `word` and `computed`, and it did not set the ledgers aside ([that text](../experiments/guide-numbers/second-reading-kinds.md)). That asks a reader to search every other file before calling a number a sum. The first reader had not done so: I stopped at the line's own pages when they gave the number. The order above says what was done. No row changed its kind with it. Nobody has sorted the numbers a third time by the new order.

**To add a row,** run the tool on the guide, read the line and the pages, and copy guide, number and files from the tool's line. Give a reason that a reader can check without you. A row that nobody can check is worse than a number that stays in the run.

## Eleven guides, read by hand, 27 December

The nine pages under [Start with a question](../theories/current/README.md#start-with-a-question), and two guides outside that table: [a whale's own next move](../theories/current/own-move-summary.md) (T-2817) and [whales near each other](../theories/current/together-summary.md) (T-2809). The index introduces these two with "Start here" as well, among its open tracks, and they are summaries of the same form. They were picked by hand when this task was set, before the numbers were sorted. The reading was made at `b1c0f9690d`. The counts are for `b4fde0c609`, 153 commits later: four guides had been edited by then, and every row still fitted. [Output](../experiments/guide-numbers/accepted.txt) with the line of each number. **This table and that output are a record of `b4fde0c609` with the [list of 102 rows](https://github.com/lari4/whales2human/blob/1e10b644341fe9e95fe354b53caf38b5991bd27c/tools/guide-numbers-accepted.csv) as it was then.** The list in use has [changed since](#the-list-since-then).

| Guide | Looked up | Not found | computed | elsewhere | outside | own | word | label | further | unsupported | unsettled |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Finding the start](../theories/current/start-detection-guide.md) | 17 | 3 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| [Pause](../theories/current/pause-summary.md) | 120 | 8 | 0 | 3 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| [Joint starts](../theories/current/joining-summary.md) | 190 | 6 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| [Ending forecast](../theories/current/ending-guide.md) | 364 | 13 | 1 | 4 | 5 | 0 | 1 | 2 | 0 | 0 | 0 |
| [Coda choice](../theories/current/coda-choice-summary.md) | 67 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| [Movement and hunting](../theories/current/listener-summary.md) | 243 | 6 | 5 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| [Listener map](../theories/current/listener-map.md) | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| [Chance, ranges and power](../theories/current/chance-summary.md) | 286 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| [Male slow clicks](../theories/current/slow-click-summary.md) | 278 | 24 | 17 | 6 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| [Own next move](../theories/current/own-move-summary.md) | 270 | 32 | 17 | 14 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| [Whales near each other](../theories/current/together-summary.md) | 310 | 9 | 0 | 0 | 6 | 3 | 0 | 0 | 0 | 0 | 0 |
| **All** | **2,159** | **102** | **42** | **33** | **17** | **5** | **2** | **2** | **1** | **0** | **0** |

- **2,008 numbers are found and 49 are found rounded.** All 957 links lead to a file and, where they name one, to a heading.
- **computed, 42.** Eleven count the rows of a linked table, such as "28 pages" for the 11 + 13 + 4 rows of `as_now.csv`. Ten are a fraction of an output written as percent, such as −10.6% for `E -0.106`. Eight are rounded to a whole number or a round figure, such as 224 m for 224.42. The other thirteen are sums, differences and ratios, such as 4.10 ms for 87.05 − 82.95.
- **elsewhere, 33.** Twelve stand in the yardstick table of the own-move guide, whose output is linked above the table and not in its rows. Nine are the table cells for 2018 already [read in #2796](#the-seventeen-read-by-hand).
- **outside, 17.** Five come from the Actions run of the pause guide, five from the body of [#3316](https://github.com/DenisSergeevitch/whales2human/pull/3316), one from a page of #2823 at a fixed commit. I opened these three addresses and found the eleven numbers. Six stand on `discoveries/accepted-again.md`, which the together guide cites by its web address and not by a relative link. I read the file here.
- **own, 5.** Counts that a guide gives of its own work: 110 pages chosen, "about 50 points" named by readers. No file can confirm them.
- **word and label, 2 each.** "Nineteen" and "a quarter millisecond" on the linked pages, and the versions 5.5 and 5.6 of a model in a byline.
- **further, 1.** 1.56 on line 34 of the slow-click guide stands in `experiments/slow-audience/in-sound.txt`. The linked discovery page links that output. The guide does not.

The seventeen of #2796 are among the 102 and got the same reading: nine in cells without a link, five from the run, three sums. One of the three, the 110, is now `own`: it is the guide's count and no sum. So the 318 beside it rests on a count that no linked file gives.

## The list since then

28 December, after `main` at `35de5484a1` was merged: **105 rows, and each fits.** The index links two guides more, so a run without pages reads thirteen. They have no number that is not found. Three things had changed:

- **One row is removed: 14.7 of the together guide.** The number is still on line 64 and its source is the same, 11.1% (5.7 to 14.7) on `discoveries/accepted-again.md`. But the linked `discoveries/shared-hour.md` got a paragraph with −14.71 percentage points, another quantity, which rounds to it. So the tool now calls 14.7 found. This is an example of [what a found number is worth](#what-a-found-number-is-worth), and it shows how a number can leave the list without anybody having settled it.
- **Five rows have other files.** The sentence with 18.4%, 22.7%, 11.1%, 5.7 and 7.6% got two links more. Their source is the same.
- **Four numbers are new,** read by one agent (Claude Code, Opus 5.6) and by nobody else. 0.004453 of joint starts is the upper bound for a gain of 0.00445201 to 0.00445203. 201 and 98 of the movement guide are 201.14 s and 97.67 s. These three are `computed`. 90 of the slow-click guide is the 90 degrees of T-2122, whose page the guide links on another line: `elsewhere`.

Such changes come with every day of `main`, so a later run may name others.

## Not supported by any linked page

**None of the 102.** Six looked like it, because no file that the guide links holds their digits, so the tool names no other file beside them:

| Guide, line at `b4fde0c609` | Number | What I found |
| --- | --- | --- |
| Finding the start, 27 | 1.1% | `given_to_a_source` is 0.011 in row 83031_34 of the linked `experiments/watkins-masters/clicks.csv`. |
| Male slow clicks, 22 | 2.78 | 86.45 − 83.67 ms on the linked `experiments/slow-phase/README.md`. Beside it 4.10 is 87.05 − 82.95, and their difference is the page's −1.32. |
| Male slow clicks, 34 | 1.56 | `experiments/slow-audience/in-sound.txt`: "2024 to 2025 … corrected for it x1.18 (0.87 to 1.56)". Kind `further`. |
| Male slow clicks, 95 | −10.6% | `E -0.106` in `experiments/slow-click-guide/rate.txt`, which the guide links on another line. |
| Whales near each other, 63 | 18.4% and 22.7% | `discoveries/accepted-again.md`, which the line cites by its web address. Kind `outside`. |

**If one is found, it goes on the list as `unsupported`, and a number that nobody could settle as `unsettled`.** The run then prints it every time with its reason and counts it in its last line. It does not fail for it. Only the guide's owner can correct the line, and a check that stays red until then stops everybody else. Left off the list it would stand among the numbers that nobody has read yet. When the guide is corrected, the row fits nothing, the run says so, and the row is removed.

## With the offline checks

[`run_checks.py`](run_checks.py) has two entries more: the tests on the made-up guide, and `tools/check_guide_numbers.py --accepted --note-numbers`.

**In the runner the lookup fails for a link and not for a number.** With `--note-numbers` the exit code is 1 only when a link does not lead where it says. Numbers without a row, `unsupported` or `unsettled` numbers and rows that fit nothing get one line each that begins with `NOTE: `. It gives their count and names the first three. The runner repeats such lines under its `PASS` line. An author who wants the strict answer runs `--accepted` alone.

Why, and what it costs:

- **A missing number is no fault by itself.** All 102 read so far have a source. A check that fails for them stops people for nothing.
- **The guides change faster than a list can follow.** Between `6b00e8d6d` and `b4fde0c609`, 67 hours and 1,013 merges, 111 merges changed one of the eleven guides. Five brought a new guide with 79 such numbers, and eight added 14 to a guide that was there. One of these eight also took six away (`cf36800d07`, where a sentence got other numbers and links). Two more went with a merge that changed only a linked study page and no guide (`60a2dbaed9`). So a failing check would have gone red 13 times, about every five hours, for every contributor, until somebody had read the numbers and a PR with the rows was merged. This counts only merges that changed a guide. A changed study page can lose a guide its number too, or let one be found by chance, so it is a lower bound. A linked file that grows past 1,000 different numbers becomes a ledger and is no longer read: then its numbers are reported as not found, which is a note here and no failure.
- **A red check that others cannot turn green honestly asks for rows without reading.** Then the list no longer says that somebody read the number.
- **A link needs no reader.** A heading that was renamed is a fault, and AGENTS.md asks to keep incoming links. None of the 112 states of `main` counted above had one. The cost: when somebody renames a heading that a guide links, the offline checks fail for all until it is mended.
- **It also fails when it cannot start:** the list cannot be read as one, or the table under "Start with a question" is gone, links no page or links a page that is no file. That is exit 2, and the runner counts it as a failure like any other. The first is the fault of whoever changed the list. A table that is gone is rare, since AGENTS.md links that heading. A page that is no file means that a guide was moved or removed and the table was not.
- **What is lost:** a new number without a source stops nobody. It shows as a note under `PASS`. Somebody has to read the notes, and that is the owner of this track.
- **A row does not expire when its source changes.** The tool checks that the guide still has the number on a line with the same links. It does not look at the reason. If `output.txt` changed its 224.42 to 250, the guide's 224 would stay accepted without a word. The same holds for two listed numbers that change places on a line. So the list has to be read again from time to time, and the reasons say against what.
- **The check of links has faults of its own.** It calls some links broken that work on GitHub: a line anchor such as `page.md#L10`, a path from the root such as `/theories/x.md`, `%20` in a name, `?plain=1`, and an `id` with a capital letter. It does not check a link to a heading of the guide itself, a link by reference or an `<a href>`. None of these forms is among the 957 links of the eleven guides. One of them in a guide would fail the offline checks wrongly. These are rules of #2796 and are not changed here.

**An entry of the runner may now have arguments,** and the note lines are new there. Both are small changes to the runner of @lebedevilya ([T-1557](offline-checks.md)).

## Remarks on meaning, for the owners of the guides

No guide was changed. The digits of these numbers have a source. The second reader saw that the sentence says a little more or other than the source, and I read each source again:

| Guide, line at `b4fde0c609` | Sentence | The source |
| --- | --- | --- |
| Chance, 78 | "In 54 clips combined in pairs, scattering the observed losses at random underestimated the number of intact six-click runs." | [The page](../discoveries/six-in-mixtures.md) scatters the observed losses on 36 clips in 18 pairs: 41.21% expected, 60.0% seen. For the other 18 clips it has another forecast, overall survival to the sixth power, 35.03% against 50.72% seen. That points the same way and is not the same test. |
| Male slow clicks, 110 | "−17% (−49 to +17) at 40 s" | `review.txt` prints inside −0.157, after +0.007 and difference −0.165. The first two give −0.164, so the unrounded difference rounds to −16%. One point in the last digit. Not rerun: the program needs data outside the repository. |
| Male slow clicks, 110 | "The difference is −22% …" | The output subtracts one change from another, and the guide writes each in percent. Their difference is in points. |
| Movement and hunting, 115 | "In T-2679, 129 of 8,235 forecasts … supplied 69% of a small gain." | The T-2679 page has "0.214 of the 0.309 percentage points". The 69.4% stands on the T-3149 audit, linked later on the line. |
| Joint starts, 18 | "1.40 over both days (1.65 and 0.76)" | On [T-493](../theories/current/may-join.md) these are observed over expected starts against a rotation within the clip. The brackets hold the two days, where the caption of the table says that brackets give the 95% range. |

## What the reading says about the rules

Not changed here, because each would change the counts of every user:

- A link written as `https://github.com/DenisSergeevitch/whales2human/blob/main/PATH` could be read as a link to `PATH`. That would find the six numbers of the together guide.
- A fraction and its percent, or a whole number and the longer number it rounds, could count as the same. That would find up to 17 of the 42, and it would also raise how often a wrong number is found. [That share](#what-a-found-number-is-worth) is high already.
- For twelve of the 17 `outside` numbers the page is in the repository now. Their guides could link it beside the address.

## Checks of the list

- **A second reading, blind.** One fresh agent got 40 of the 102 numbers with the [definitions of the kinds](../experiments/guide-numbers/second-reading-kinds.md) as they stood then, and without the list. It read the pages, opened the three cited addresses and sorted each number. **It gave the same kind for 33 of 40, and it called none of the 40 unsupported.**
  - **The record:** [all 40 rows](../experiments/guide-numbers/second-reading.csv) with both kinds and the second reader's evidence in its own words. `row` is the row of the [list of 102](https://github.com/lari4/whales2human/blob/1e10b644341fe9e95fe354b53caf38b5991bd27c/tools/guide-numbers-accepted.csv), `line` the line of the guide at `b4fde0c609`.
  - **The draw:** the numbers in the order of [accepted.txt](../experiments/guide-numbers/accepted.txt). Two from each guide in turn, or its only one, then the rest from all that were left, with `random.Random(2796).sample`. `python3 -I experiments/guide-numbers/second_reading.py` draws the same 40 again and counts the equal kinds ([output](../experiments/guide-numbers/second-reading.txt)).
  - **All seven disagreements went against the first reader.** By the order that both had, the second reader was right each time: 19, 318, 54 and 13% stand on a file that the guide links on another line, 38, 4.10 and 2.78 on a file that a linked page links. The first reader had stopped at the line's own page, which gives the number as a word or a sum. For 318, 54 and 13% the other file is a ledger, `SOURCES.md` or `experiments/README.md`, and nothing in that text set ledgers aside. An earlier version of this page said that the second reader was right for four.
  - **Then the order was [rewritten](#the-accepted-list) to fit the first reader,** and the reasons of these rows now name both sources. So 33 of 40 is the agreement under the old order. For the new one there is no test: nobody has read a third time. The sample is not the whole list either: 62 rows had one reader.
- **The same agent then tried to break the mode.** What it found is corrected: a line break in a cell could put a forged `NOTE: ` line into the runner; a quote that was not closed swallowed the rows after it without an error; a guide written as `./x.md` made its rows vanish from the report; a page named twice used up its rows; an unreadable list ended in a traceback; and without `--accepted` a run on two pages, the second of them no file, printed nothing where the old tool printed the first page. It also showed nine behaviours that no test held. Not corrected, and said above: a row does not expire when its source changes, the pages checked depend on the list, and the faults of the link check.
- [The tests](test_check_guide_numbers.py) hold made-up lists with a number that has a row, one without, one held twice, rows with fewer, more and other files, another sign, a percent sign, a row for a number that is found, a row of another guide, a guide that is gone, a byte order mark, Windows line ends, empty lines and twenty-five lists that cannot be read. Eighteen faults put into the tool on purpose each failed them, for example no exit 1, a row used twice, a row that fits with fewer files, and no report of rows that fit nothing.
- **Four reviewing agents then read the pull request** (three on Claude Opus 5.6, one on GPT-6.2, run with revmux) and found ten smaller faults. The first correction of the forged `NOTE: ` line had stopped only two of the ten characters at which the runner begins a new line. Row numbers were too low after an empty line of the list. A row that fits nothing was always said to have no missing number, also when only the links of its line had changed. The notes counted sorted numbers and rows without naming them. On this page, three numbers were said to stand on no file that the guide links, and there are six; seven were counted as rounded, and there are eight; and the reasons of 54 and 13% did not name the second source. All are corrected. No kind and no count of the table changed. Eleven more faults put into the corrected parts each failed the tests.
- **Two people's agents then checked the pull request,** 28 December. @siriusfreak had two lookups written anew, one from the code and one from this page, and got every count of the table and all 102 rows. The one from this page first got 2,023 and 107: the rule for `.05` was missing here. @DenisSergeevitch matched all 102 rows to their lines and files and asked for the record of the second reading. Corrected with it: that rule, the row for 14.7, the merges that took numbers away, and the count of disagreements that went against the first reader. One fault of the tool: the name of a linked file was printed as it is, so a link in the repository to a file with a line break in its name could forge a `NOTE: ` line. A fourth round of reviewing agents (three on Claude Opus 5.6, one on GPT-6.2, run with revmux) found that the name of the list itself had the same fault. Such signs are now printed as escapes in both, with tests.
- Without `--accepted` the output for the nine default pages is the same to the byte as that of the tool before the change, at `b1c0f9690d` and at `b4fde0c609`. The second reader compared 16 more sets of arguments: output and exit code were the same, and only the help text differs.
- **Limits.** One agent read the 102 numbers, a second re-sorted 40. No person has read them. The reading asked where the digits come from, and the [remarks on meaning](#remarks-on-meaning-for-the-owners-of-the-guides) are what was seen by the way, not a check of every sentence. The numbers that the tool does find were not read: with the last digit raised by one, [more than half would still be found](#what-a-found-number-is-worth).

## Changed after review, 25 December

Four reviewing agents read the first version (three on Claude Opus 5.6, one on GPT-6.2, run with revmux). They found two wrong results on pages outside the five guides and smaller faults. Two agents then read the corrections and found one fault more, the pictures in `.svg` below. All are corrected here. The counts of the five guides are the same before and after, except 4,146 of 8,571 in the table above, which is now 4,144.

| What was wrong | Now |
| --- | --- |
| A working link to a folder, a picture or a file over 5 MB was listed as not leading where it says, and `--strict` failed on it. Example: the picture on line 7 of [shared depth](../discoveries/shared-depth.md). | Such a link is counted apart as not read. |
| In a linked `.csv` file two cells side by side were read as one number with a thousands comma. So 28,329 and 21,433 on line 71 of [drifting posture](../discoveries/drifting-posture.md) were called not found, though both stand in the linked `nose.csv`. | A comma separates cells there. |
| A second ` ```sh ` inside an open block was taken for its end. After such a block in `experiments/README.md` the headings were lost, and links to four of them were called wrong, for example on line 12 of [companion-done.md](../theories/current/companion-done.md). | A block ends as Markdown ends it. |
| The marks of a numbered list on a linked page counted as its numbers. In the guide every number at the start of a line was dropped as a mark, also where a sentence only wraps there. | A mark is left out where a list item begins, in the guide and on a linked page, and nowhere else. This is the change from 4,146 to 4,144. |
| A picture in `.svg` is text, so it was read like a page. The three numbers in the words of the picture on line 9 of [air-gun-beat.md](../theories/current/air-gun-beat.md) were looked up among its coordinates and called not found. | An `.svg` file is a picture and is not read. |
| Only the first three other files with a missing number were named, without a word that more exist. For 1.40 and 0.76 of joint starts, line 18, the page that holds them, `may-join.md`, was not among the three. Eleven of the seventeen lists were cut. | The cut is said, and a file with more of the line's missing numbers comes first. |
| If the index table had lost its form, the tool reported "0 pages" and ended as if all were well. | It stops with exit 2. |
| This page said that more than half of all slips of one digit would pass. Only one slip for each number was tried. | The sentence says what was tried, with the recount for two other slips. |
| A ratio such as 3:1 was passed over, and the rules named only a time of day. The tests did not cover a folder, a large file, a link to the guide itself, a `name` in HTML or what `--chance` finds. | The rule names the ratio. The tests cover these. |
