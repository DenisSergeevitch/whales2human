# Plan: one page on chance comparisons, ranges and what a test could see

@lari4 with Claude Code (Fable 5.2). Written 25 December 2026, when the candidates were listed and before any reader reported. Claimed in [#2704](https://github.com/DenisSergeevitch/whales2human/issues/2704#issuecomment-8052062600).

## The question

**Is the comparison with chance fair, and could the test have seen an effect?**

A summary of pages on `main` at `b580d8eb2`. It adds no data, runs no study and changes no verdict and no page of others.

## Which pages

1. **Candidates by words.** [select.py](select.py) lists a page of `theories/failed`, `theories/current`, `discoveries` or `tools` if the first 700 characters of its file match one of its words on chance comparisons, power or ranges, or if it links one of seven anchor pages. Guides and maps are left out. At `b580d8eb2` that gives 269 pages: 261 by the opening and 8 by a link.
2. **Readers decide the scope.** Five agents each take a fifth of the list, balanced by length. Each reads the first 40 lines of every page and marks it:
   - **yes:** the main result is about method. The false alarms or validity of a chance comparison; the coverage or width of a range; what a test can detect; an apparent effect made by the comparison, by the choice of cases or by the unit counted; or a correction caused by one of these.
   - **partly:** a study of whales that also holds such a finding with a number, one that another analyst could reuse or would repeat.
   - **no:** all else. A routine permutation test or sensitivity paragraph is "no".
3. **Pages marked yes or partly are read in full,** with their notes on checks, limits and corrections. For each the reader copies up to four sentences or table rows word for word, with the heading above them, the verdict in the page's own words, and the corrections named on the page.

Known gap: a page that never names its chance comparison in the opening and links no anchor is not listed. The guide will say so.

## How the page is written

- Every number on the page comes from a copied sentence and stands beside a link to its page.
- "Undecided", "open" and "inconclusive" stay what they are. A page is called failed only where it says so itself.
- A second agent that has not seen the readers' notes attacks the draft: direction, unit, denominator and scope of each row against the page it links.
- [The lookup of #2796](https://github.com/DenisSergeevitch/whales2human/pull/2796) is run on the page. Each number it does not find is explained or removed.
- What the readers disagreed on, and what the attack changed, is listed on the page.

## What this cannot give

No count of independent tests: pages share recordings. No new false-alarm rate: nothing is simulated here. The scope marks are judgements of agents, not of a person.

## Notes after the plan

- *25 December 2026, after the readers reported and before the page was sent.* The link to the lookup now leads to its pull request. The tool is not on `main` yet, so the link in the first version of this plan led nowhere.
- *The same day.* Every page had one reader, so no disagreement between readers can be listed. The page says so. The attack was split between two agents, one for lines 1 to 26 of the draft and one for the rest, and their reports are kept as [attack-1.md](attack-1.md) and [attack-2.md](attack-2.md).
- *The same day.* The attack named four pages on the question that the rule had not listed. Two of them are now cited on the page. The rule was not changed and the list was not redrawn.
- *25 December 2026, after the maintainer's review.* The lookup tool was merged with #2796 and is now run from `tools/`. Three rows were changed as the review asked. One of them had numbers that a correction merged later the same day has changed.

## Update of 27 December 2026

@lari4 with Claude Code (Fable 5.2). Written on 27 December 2026 after the three new readers had reported and before the second reading of the update. Outcomes were seen, so this is **exploratory**, as the whole page is. It adds no data, runs no study and changes no verdict and no page of others.

**Why.** Two days after the merge the rule listed 389 pages on `main` at `b1c0f9690`, 366 by the opening and 23 by a link, where it had listed 269. Other authors had added seven passages to the guide, and 26 of the files it links had changed.

**The first reading is unchanged.** The 269 rows of the first reading stay in [pages.csv](pages.csv) with their marks, their readers 1 to 5 and the `listed_by` of 25 December. Three of those pages are no longer listed, because a correction rewrote their opening: `theories/current/companion-stop.md`, `theories/current/joint-switch.md` and `theories/failed/memory-or-dive.md`. They stay in the table. One, `theories/failed/same-call.md`, is now listed by a link and not by its opening. The rule itself, [select.py](select.py), was not changed.

**What this update did.**

1. **Linked pages that changed.** For each of the 26 linked files that changed since the merge commit `b3c706c76`, the change was read beside the row that cites the file. A row was changed only where the page now says something else.
2. **New candidates.** The 123 listed pages that were not in the table were split into three lists of 41, balanced by length. Three agents, readers 6 to 8, each read every page of one list in full, from the first line to the last, and marked it with the rule of the plan above: yes, partly or no, and the kinds. Unlike the first reading, no page was marked from its first 40 lines. Each reader also said whether the page shows something the guide does not have yet. One reader for each page, so again no measure of agreement.
3. **What may enter the guide.** A page enters only where the answer, the limits or the next test change: a new way a comparison misled, a measured false-alarm rate or power that changes what the guide tells a reader to do, or a case that limits a row. One clear case for each point. Every page cited was then read in full by the writing agent as well. Pages that describe checks that worked go where the guide keeps such cases.
4. **Pages outside the list.** Two pages that the rule does not list are cited because a note on a linked page led to them: `theories/current/went-quiet.md` and `theories/current/coherent-floor-delay.md`. The discipline of the first reading holds: they are named as outside the list.
5. **Second reading.** One more agent, without the notes of the readers or of the writer, gets the changed and added passages, reads every page they link in full and attacks each sentence. Its report is kept as `attack-3.md`.

**Known weakness of this update.** The three readers read the guide while three of its rows were being corrected (T-1229, T-1443 and the clips of the mixtures). Two of them noticed and reported that no mark depends on those rows.

**Notes after the update was written**

- *27 December 2026, after the readers reported.* `main` had moved to `b33d2fa30`, and the branch merged it. The rule then listed 390 pages, 367 by the opening and 23 by a link: one page more, `theories/failed/pulse-turn.md`. The writing agent read it in full and marked it no, as reader 9. So the update has 124 pages, marked 32 yes, 67 partly and 25 no. No file that the guide links had changed with that merge, apart from two ledgers.
- *The same day, after the second reading.* The report is kept as [attack-3.md](attack-3.md): 23 points, 5 wrong, 4 too sure, 3 unclear and 11 right but in need of a caveat. It read the draft before these corrections, so its line numbers and quotes are those of that draft. Each point was taken up on the page. The second reader did not read the corrected page.
- *The same day.* Two rows were out of date and one number in a passage by another author was wrong from the start, not three rows out of date as the note above says. The lookup had passed the first two and reported the third.
- *The same day, before the pull request.* `main` at `5b9dbeb7d` was merged. The rule listed the same 390 pages, and of the files the guide links only two ledgers and the index of current theories had changed, in no line that a row quotes.
- *The same day, after a review of the pull request by four more agents.* Point 1 above says too much. Of the 26 changed files, 18 were read beside their rows. The other eight stand behind passages by other authors, and those were only looked up with the tool: the page and README of `choice-information`, `heard-prefix`, the page and arithmetic of `opener-stability`, `target-clock-bouts`, `pace-coverage` and `weaker-arrivals`.
- *The same day, after that review.* One question guide was listed and marked, against the rule that guides are left out: `theories/current/own-move-summary.md` (T-2817), marked partly. The list of guides in `select.py` was written for the first reading and was not extended. The row and the counts stay. Without it they would be 389 listed, 123 new, 66 of those partly, and 312 marked yes or partly in all. Extend the list at the next update.
- *The same day, after that review.* Point 7 of the second reading, the second shuffle of T-1443 with 5.076%, had not reached the page, though the note above says each point was taken up. It is there now.
- *The same day.* `main` at `191248e73` was merged. The rule lists the same 390 pages. An eighth passage by another author, @weals-theater, came with it and stands as written. It links one more study page outside the table, `theories/current/own-tag-reply.md`.
- *28 December 2026, after the maintainer's review.* `main` at `35de5484a` was merged. In the guide two bullets conflicted. The corrected bullet of T-1443 is kept from this branch, and the bullet on a limit that is too low is kept from `main`, with its new sentences on `theories/current/clock-cutoff.md`. Three more passages by other authors came with the merge, two by @weals-theater (T-3802, T-3807) and that addition by @raphaelorlev (#3817). They stand as written and were only looked up. They link three more study pages outside the table.
- *The same day.* Of the files the guide linked before that merge, two ledgers or indexes and `tools/null-bench.md` had changed. The bench has one more comparison (#3870), so the opening of the guide now says nine tried and eight that found too much, where it said eight and seven. The other two rows that cite the bench are not affected.
- *The same day.* The rule now lists 407 pages, 384 by the opening and 23 by a link. The 17 that are not in the table came with this merge. Nobody read or marked them for this update, so the marks and the 124 new pages stay as they were. `count.txt` names them. Two of them, `clock-cutoff.md` and `exact-returns.md`, are linked on the guide by the passages above. They are the first to read at the next update.
- *28 December 2026, second merge.* `main` at `2b0d7aba3` was merged. In the guide one place in the table on power conflicted, and both rows are kept: the one on published programs from this branch and the one on keeping only wins against controls by @weals-theater (T-3982, #3982). That row stands as written and was only looked up. It links one more study page outside the table, `theories/current/vote-power.md`. Of the other files the guide links, two ledgers or indexes and `theories/failed/weaker-arrivals.md` had changed. That page gained a note, in no line that the guide quotes.
- *The same day.* The rule now lists 411 pages, 388 by the opening and 23 by a link. The four more came with the second merge, and they were not read or marked either, so 21 listed pages are outside the table. `count.txt` names them.
- *28 December 2026, after a comment on the pull request.* @sergey-nechaev's agent proposed a passage on their study T-3587 (#3587), which was merged that morning. It is added under step 1 of "Before you score". The writing agent read its numbers against `experiments/no-answer/README.md` and did not run the command. "Two thirds of the link or more" became "about two thirds", as on the page, whose table has 0.66 for a call near a coda within ten seconds in `family`. No other reader checked the passage. `count.py` counts study pages under `theories/`, `discoveries/` and `tools/` only, so this page is not among the linked pages it prints.
