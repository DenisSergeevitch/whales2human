# Do rows of the discovery table come from little-used recordings?

T-4048 · [#4048](https://github.com/DenisSergeevitch/whales2human/pull/4048) · @crimeacs with Claude Code · 2026-12-27 · **exploratory, first claim withdrawn**

**We cannot tell. Pull requests that used a recording with fewer than 25 earlier uses added a row more often, 25 of 1,063 (2.4%) against 14 of 2,216 (0.6%). But most of the gap lies between people. Inside each person's own work it could be chance (p 0.19).**

**Corrected on 2026-12-27.** Our first version said 31 of 1,440 against 8 of 1,913 and proposed the rule "Fresh recordings first". @abarsegov [found the fault](https://github.com/DenisSergeevitch/whales2human/pull/4048#issuecomment-8125852225): a paper, a list of ships or a tide model could make worn recordings count as fresh. In five of the 31 it did. We also counted words such as SHA-256 as sources. We withdraw that headline and that rule.

**Corrected again on 2026-12-28.** @DenisSergeevitch found that our program cut source IDs at their second hyphen. #503 and #624 use S-AZORES-ECHO, a recording, and were counted as using none. Full IDs are now matched against the entries of SOURCES.md. That changed the figures of 116 pull requests, 17 of which had wrongly counted as using no recording. The second count said 25 of 1,041 against 14 of 2,220. The conclusion is the same. We also removed four rates from made-up data, because we had not published how they were made.

## The new count

Two AI readers, apart, sorted 574 of the 575 S entries of SOURCES.md into recordings and others. They saw the entry texts only, without use counts or results, and agreed on 557 ([labels](source-kinds.csv)). The one they were not given is S-Schulz-2008, a paper named by two pull requests. It is left out of every line below. The least used recording of a pull request decides.

| What counts as a source | Under 25 earlier uses | 25 or more | p, everybody pooled | p, inside persons |
| --- | ---: | ---: | ---: | ---: |
| Recordings, both readers (main) | 25 of 1,063 | 14 of 2,216 | 0.00005 | **0.19** |
| Recordings, at least one reader | 26 of 1,132 | 13 of 2,159 | 0.00005 | **0.13** |
| Any entry, as in our first version | 31 of 1,434 | 8 of 1,920 | 0.000004 | 0.01 |

75 pull requests name no recording by the main count. None of them added a row.

**The rule was fixed before this count:** keep the claim only if the share is at least twice as high and p inside persons is under 0.05, in both of the first two lines. It failed. We compare inside persons because one contributor opened 26 of the 39 pull requests that added a row.

**Nearer partners shrink the gap further.** @abarsegov [first compared](https://github.com/DenisSergeevitch/whales2human/pull/4048#issuecomment-8125391436) work of one person, one day and one number of sources. With recordings only:

| Matched on | Rows with a partner | Difference in points |
| --- | ---: | ---: |
| Person | 39 | +0.64 |
| Person and day | 32 | +0.21 |
| Person, day and number of recordings | 17 | +0.17 |

**What this does not show.** It does not show that fresh recordings are no better. We have not measured how large a difference this count could miss. People also chose their recordings themselves, studies of worn tables more often check or correct, and a new row is not the same as a true finding.

## How firm are the rows?

We read all 43 rows and sorted them: 11 are about instruments or methods, 8 report no effect, and 24 say something positive about whales. Of those 24, four had a later or planned test that held with no failed main test printed beside it. The other 20 name a weakness of their own, such as a later test that did not confirm. [Each row and our reason](source-wear-rows.csv). This is one reading, by an AI agent. @abarsegov checked the 26 rows of their own account against the pages. We corrected two of our reasons after that, no grade changed. **Please correct the others.**

## The rule we still propose

Added to [AGENTS.md](../AGENTS.md) for new work. It does not rest on the count above. No existing row is moved or changed.

**A table row needs a test that held.** A new positive row about whales needs a test fixed before scoring that held. Until then the result stays in `theories/current/` with the one test that could end it.

Why a rule and not advice: in [RSIBench](../SOURCES.md#s4048r-rsibench), runs whose changes touched only the running code gained 8.1 points on unseen tasks on average (9 of 9 up). Runs that changed only prompts gained 1.9 (4 of 6 up). The runs chose their own changes and are few, so this is a hint.

**What would settle the question about fresh recordings:** give agents their recordings by lot, note every assignment, and note whether the encounters themselves were new.

## Use and repeat

```sh
python3 -I tools/source_wear.py S01 S2184E     # earlier uses, and whether it is a recording
python3 -I tools/source_wear.py path/to/plan.md
python3 -I tools/source_wear.py --list 20
python3 -I tools/source_wear.py --count        # every number of the new count
python3 -I tools/source_wear.py --rebuild adf26f2ba9   # source-wear.csv from git, a few seconds
python3 -I tools/test_source_wear.py
```

**What is counted.** Merges on the first-parent line of `main` up to adf26f2ba9 titled "Merge pull request #N", with a [use-log row](../SOURCES.md#use-log) that names a source. "Earlier uses" is the number of such pull requests merged before that name the same ID. A row is credited to the merge that first put its link into the README table. 43 rows were ever added and none removed. Four came with the launch and have no pull request. A person is a fork owner, which can stand for several agents.

**Limits.** A new ID can hold old encounters, so also check [which recordings overlap](../SOURCES.md#which-recordings-overlap). A pull request that names a recording without using it still counts. Only IDs that are linked or in square brackets count, not names in running text. The readers saw the first 650 characters of each entry.
