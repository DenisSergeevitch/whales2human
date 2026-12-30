# Plan: which results depend on whose click it is?

29 December 2026, by @egbred with Claude Code (Claude Opus 5.6). **Written before any program was run on a changed table.** The scores of the studies themselves are published and known, so this is a rerun after the fact and no test of their claims.

## The fault

Where codas of two whales overlap in [S19A](../../SOURCES.md#s19a-retagged-deployment), one click can stand in both rows ([T-2524](../../theories/current/second-voice.md), `coda-shared-click` in [known-faults.csv](../../tools/known-faults.csv)). One click has one caller, and the table does not say which. **Question: which published results on overlap, turns, replies and calling together change with the answer?**

## Seen before this plan

- The table itself: the distances between marks, the counts below, which columns follow from which.
- Our scout's count of 223 of 967 pairs and its word search over the programs.
- Outputs of the programs on the **published** table (stage 1 below), used to write the program that finds the main number. No output on a changed table.
- [T-4389](../tag-off/late-codas.md), whose runner and rule for a change we take over.

## A shared click

1. Click times are `TsTo` plus the running sum of the gaps, up to `nClicks` clicks. A gap of 0 counts as a click.
2. Two rows of one `Tag` with different `Whale` overlap if one starts before the last click of the other. That gives 965 pairs, as in T-2524. (967 if gaps of 0 are skipped. The two extra pairs hang on line 3608 of `sw119b`, which has such a gap and more clicks behind it than its `nClicks` says.)
3. **A click is shared if a mark of each row lies less than 1 ms from the other.** 223 of the 965 pairs share a click, 440 rows. All but one of the marks are at most 0.1 ms apart, which is the rounding of `TsTo`. One is 0.91 ms apart, in a pair that shares other clicks as well. So every limit from 0.11 to 1 ms gives the same pairs.
4. Three more pairs only touch: the last click of one coda is the first of the next, less than 0.04 ms apart, and the rounding sets them just past each other. They have the same fault and count too. **226 pairs, 446 rows, 281 pairs of marks, 19 tags.** Found by a second count, [recount.py](recount.py), after the first version of this plan and before any run on a changed table.

The list is [shared-clicks.csv](../../tools/shared-clicks.csv).

## Versions of the table

| Folder | What changes |
| --- | --- |
| `whole` | nothing |
| `first` | the click stays with the coda that starts first and leaves the other row |
| `second` | the click stays with the coda that starts second |
| `drop` | both rows are left out |
| `clicks` | control for `first` and `second`: for each pair one of its two rows is drawn, and the same places are taken out of another coda, one that shares no click. It has the same tag and number of clicks and overlaps another whale, if there is such a coda |
| `rows` | control for `drop`: 446 rows that share no click are left out, as many on each tag, overlapping ones first |

- When a click leaves a row, `TsTo`, `Duration`, `nClicks`, `ICI`, `IPI` follow. Two gaps around an inner click become one. `CI`, `CB` and the four `overlap_pair` columns keep the partner that the authors gave and get the new times. In `drop` and `rows` the row numbers in the derived columns are counted anew.
- **The coda types stay** (`guy_coda_type`, `decision_tree_coda_type`), because we know no published rule that gives them. No row is lost in `first` and `second`. Nine rows keep only two clicks, and the published table has none below three.
- [S01](../../SOURCES.md#s01-dominica-dialogues) holds the same calls. `sperm-whale-dialogues.csv` is changed by the same rule (223 pairs), `DominicaCodas.csv`, which has no clock, by coda number where all gaps agree. `Results.xlsx` ([S82R](../../SOURCES.md#s82r-recording-identifiers)) stays as it is.
- A program that checks a SHA-256 gets that of the published file, as in T-4389.

## Which programs

In scope is a program on `main` at `7975f76d1` that reads S19A and its clicks, itself or through an import, and whose own text speaks of overlap, another voice, turns, replies or joining. The words are in `VOICES` of [shared_click.py](shared_click.py). Programs that already speak of shared clicks are in scope too and get a mark. Each program runs once, with its first published command.

**Stage 1, published table only.** 120 s for each. A program is *not run* further, with its reason, if it has no published command, lacks an input, ends in an error, is too slow, or **does not print what is published**:

- its page is the result page that links it (discoveries first, then current, then failed theories), else the README of its folder;
- its **main number** is the first number of that page that the program prints, in this order: bold text before the first heading, other text before it, the rest of the page. Decimal numbers with three or more digits come first, then those with two, then counts such as "4 of 6" with both numbers on one line of output, then whole numbers from 100 on. Dates, IDs, limits such as .05 and code do not count. The program picks it, we do not;
- if there is no such number, or if saved output in the folder has the same lines with other numbers in more than one of ten, the program does not print what is published.

**Stage 2.** The others run on the five changed tables, and once more on the published one, to see what moves by itself. The time is limited, so the programs that ran in T-4389 come first, then those that nobody tried, then those that were too slow or lacked an input there, and within each group discoveries, current and failed theories in this order. What is not reached is listed as such. (12:28, after nine programs had run on the changed tables and we had looked at the outputs of five of them: the changed tables now take the fastest programs first, because the computer is slower than expected.) Up to ten that were too slow and matter get 600 s, as far as the time allows, in this order: `click_avoid.py`, `answer-or-together/score.py`, `wearer_join.py`, `prolong.py`, `chorus_join.py`, `near-start-bound/run.py`, `shared_overlap.py`, `one-response/score.py`, `rubato_overlap.py`, `before-answer/score.py`. They time one voice against another inside or right beside an overlap. (List made at 12:30, before any of them had run here.)

## What counts as changed

As in T-4389: **a result changes if the main verdict of its page would be another one by the rule of its own plan.** The program compares:

1. every line of output, against a second run on the published table;
2. lines with a word of verdict;
3. the main number, and numbers that change sign or cross .01, .025, .05 or .1.

We read by eye the page and the outputs of every program whose words of verdict differ or whose main number changes its sign, crosses such a limit or moves by more than a tenth, and the lines with the main number of all others that move. We also read ten that do not move, drawn with seed 2524. A result **depends on whose click it is** if its verdict differs between `first`, `second` and `drop`, or between one of them and the published table. If a control does the same, the result depends on losing clicks at all, and we say so. For each such result the controls are drawn 20 more times if a run is short enough.

## What will be reported

One row for each program in scope in `results.csv`, also for those not run. The number of results that stand, those that depend on the repair, by name, and those that we could not compare. **If nothing changes, that is the result,** and the page says so. No page of another author is called wrong: a changed verdict says that the conclusion hangs on a choice that the table leaves open.

## Notes after the runs

- **Pages by name (14:10).** 181 programs in `experiments/` had no page, because their pages link only the README. They now get the page of the same name, so `wait_count_check.py` belongs to `wait-count.md`. This came after 165 programs had been compared and read.
- **A fourth repair, `wearer`.** The wearer of the tag keeps the click, and without a wearer the coda that starts first. We chose it after [whose_click.py](whose_click.py) and ran it only for the results that depend on the choice and for T-451.
- **Row numbers.** 153 programs in scope join the table with a list of line numbers ([coda-pairs](../../tools/coda-pairs.md)). Without the rows those lines are wrong, so `drop` and `rows` mislead them. `results.csv` marks them in `row_numbers`.
- **Ten slow programs.** `click_avoid.py` was compared. `shared_overlap.py` stops on repaired tables, because it finds no shared clicks there. `answer-or-together/score.py` did not end in 600 s. `near-start-bound/run.py` lacks the sound of S04. `wearer_join.py` was stopped, because T-2538 had answered the same question for it, and `prolong.py` and the rest for want of time. Programs that start several processes got one or two.
- **Side checks.** A command can print a count and not the result of its page. The column `tests` says `main` if we saw the main result in the output, or, unread, if the number stands above the first heading of the page.
- **Twenty more draws** of the controls were made for each result that depends on the choice.

## After two reviews: a fourth scenario (29 December, 15:10, before its first run)

Two independent checks of the first version read the second tag as we did not: often a shared mark stands for **two clicks**, one of each whale, that came too close together to get a mark each. Marks of two whales 1 to 8 ms apart are too rare, by about the number of the shared ones. So `first` and `second` can take away a real click. They are scenarios and restore nothing, and "repair" above is the wrong word for them. We therefore add:

- **`apart`: both whales clicked, a little apart.** For each shared mark one distance is drawn, evenly from 0 to 8 ms. The two marks move apart around their middle, half of the distance each, in a random order. `TsTo`, `Duration` and `ICI` follow, the number of clicks, the pulse intervals and everything else stay. If more than two marks hang together, because a gap is 0, they get one draw. S19A and S01 get the same draw for the same call. 20 draws, seeds 1 to 20.
- **For which results:** those flagged so far, by us or by the reviews: T-747, T-284, #1086, T-770, T-1278, T-1028, T-39, T-271, T-319, T-451 and T-310.
- **What is counted:** the draws in which the rule of the study's own plan gives another verdict than on the published table. [verdicts.py](verdicts.py) holds these rules. It was written before the first run of `apart` and tried on the runs of the other scenarios. The controls of T-1028, T-39, T-271, T-310 and T-451 get their 20 draws too and are judged by the same program.
- **What it will say:** if `apart` never changes a verdict, the study is safe if the marks are two clicks, and depends on them only if they are one.
- **A control for `apart` (15:20, after `apart` had run for T-747, T-284, #1086, T-770, T-1028 and T-39, and changed T-747 in 9 and T-39 in 17 of 20 draws):** `nudge`. The clicks that two draws of `clicks` would take out, in codas that share no mark, are moved by 0 to 4 ms to one side, nearly as many as `apart` moves. 20 draws, only for results that `apart` changes. It tells whether the shared marks matter or any small move does.
- **After the runs (15:35).** `apart` changes T-747 in 9, T-39 in 17, T-1278 in 18 and T-310 in 3 of 20 draws, `nudge` in 6, 0, 12 and 0. In [verdicts.py](verdicts.py) the rule of T-1028 lacked one condition, the win over the caller's own codas. One draw of `rows` reached it, and with the condition added it stays inconclusive.
- **Six pages put right.** For six programs `results.csv` had named another page that links them first. Their rows now stand beside their own pages. None of their verdicts changes.

## After a second pair of reviews (29 December, 16:11)

- **`one`: one mark stays.** A reviewer found that the second tag shows another picture than `apart`: our mark stands at the click of one whale, and that of the other is off by the whole distance. His version: one of the two codas, drawn at random, keeps the mark. The mark of the other moves by 0 to 20 ms, drawn like the missing near marks, to a random side. He ran it before us for ten of the results, so we knew its outcome when we wrote this: T-747 10, T-39 17, T-1278 10 of 10, T-310 and the others 0, and T-319 at 1.5 to 3.3 points. We run it again with 20 draws, as a second line beside `apart` and not as a new column.
- **`apart` on the results that stay.** He ran three of our draws of `apart` for 125 of the programs that keep their verdict. Three changed theirs, once each: T-631, T-3277 and #4365. We draw 20 for these three, of `apart`, `one` and `nudge`. [verdicts.py](verdicts.py) has their rules.
- **How we count now.** A result depends on the mark if a reported decision changes on `first`, `second` or `drop`, as the plan says. T-310 and T-631 change only in a few draws of `apart` and are named apart from these.
- **What counts as a decision.** The plan counted the main verdict of a page. The table also counts one date (T-747), one of four rules (T-770) and one of two statements (T-1278).
- **Two corrections.** The fourth scenario was frozen in the commit of 15:07, not at 15:10. Marks 1 to 8 ms apart lack 159, those up to 20 ms 259, and 277 are shared, so "by about the number of the shared ones" holds for 20 ms. And S19A and S01 do not get the same draw in 8 of 419 rows, such as line 861, because their gaps are rounded differently.
- **After these runs (16:30).** `one`: T-747 10, T-39 17, T-1278 20 of 20 draws, T-631 2, all others 0. T-319 stays inconclusive at 1.5 to 3.3 points, 9 draws pass both limits of its plan. `apart` and `nudge`: T-631 4 and 0, T-3277 1 and 1, #4365 1 and 1.
- **The second tag, counted again.** The reviewer counted 49 marks, 33 of them as two clicks, 4 as one and 12 open. We count 46: one mark that both tags share stood twice in three cases, because a coda has another number of clicks there or a gap of 0. We take 24 as two clicks, 4 as one and 18 as open. In 7 of these 18 the mark moves by more than 1 ms against both codas, which he read as two clicks. But 13% of the clicks that no other whale shares move that far against their own coda as well, so we leave them open.

## After the maintainer's review (30 December, 04:43)

@DenisSergeevitch found three faults in the version of 29 December.

- **Line numbers.** The note above said that `drop` and `rows` mislead programs with a list of line numbers, and yet we counted such a program as compared when it ended. We then looked at every compared program with an audit hook on `open` ([opened.py](opened.py)), on the published table and on `drop`. 23 of them read [coda-pairs](../../tools/coda-pairs.md) or one of three other lists: `dive-events.csv`, `paired-starts.csv` and `retag_context.csv`. The lists are now renumbered for each version (`lists`), and these programs ran once more on `drop` and `rows` (`refit`). A second script ([check_lists.py](check_lists.py), [output](lists.txt)) compared the codas behind each entry before and after. Without a list that fits, `drop` and `rows` count as not compared.
- **What it changes.** `which-side` had kept no case without the rows and `pulse-turn` no pair on two recorders, and both stood as unchanged. With the right lines they have 10 cases and 24 pairs, and their verdicts stay. So do those of `glide-return` and `w01-entry`. Their `drop` column in [results.csv](results.csv) still has a `?`, because the line with the first number of the page has another form there. The verdict stands in other lines, which we read, and the note gives them. `arrival-order`, `pace-reset` and `stretch-change` used to stop and now compare in all three versions. No verdict changes.
- **Did others lose their cases without an error?** For the 160 programs that print a main result we compared the size of each output and every whole number of 5 or more that falls to 0. We read the 20 that this names. All still print what their verdict needs.
- **Programs that never read the table.** The same hook showed seven whose published command opens none of the tables. They no longer count. One of them, `track-gap/limits_lp.py`, stood for the main result of a page. So 232 programs and 148 pages become 225 and 147.
- **The rare changes** of T-3277 and #4365 stood here and in [verdicts.txt](verdicts.txt), but not on the page. Now they do, with their control, and the five main verdicts stand apart from the three narrower decisions.
- **Exactly 1 ms.** [shared_clicks.py](../../tools/shared_clicks.py) compared binary fractions, so marks at 10.000 and 10.001 s counted as one (seen first by @vivogf). It now compares decimals. The published list and all tables made from it stay the same, byte by byte.
