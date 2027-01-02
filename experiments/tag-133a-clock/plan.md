# Which results change if the calls of tag 133a stand at their right time? The plan

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 2 January 2027, 12:00 UTC · an audit of finished studies, exploratory, no question about whales

**The fault.** In the dialogue table of [S01](../../SOURCES.md#s01-dominica-dialogues) the 52 codas of tag `sw133a` (12 May 2016) stand 7,446.3355 s later than the same codas in [S19A](../../SOURCES.md#s19a-retagged-deployment). @HiGal found it in [#79](https://github.com/DenisSergeevitch/whales2human/pull/79) and @antonakulov in [#295](https://github.com/DenisSergeevitch/whales2human/pull/295). S19A has the right time. The name of a recording ends with the second at which it begins, and there each coda follows within a minute ([the check](../../theories/failed/recipient-pace.md#may-12-clock-check)). On the late clock 48 of the 52 codas lie above 10 m, on the right one 50 of them lie below 50 m. It is on the list of [known faults](../../tools/known-faults.md) as `dialogue-133a-clock`.

@buftio has now shown in [#5693](https://github.com/DenisSergeevitch/whales2human/pull/5693) that two finished tests read this tag late and change when its clock is right: [F04](../../theories/failed/dive-state.md) and [W02 on the later dates](../../discoveries/dive.md#later-dates-sensitivity-check). This audit asks the same of all other programs here that read the table. @buftio [left it to us](https://github.com/DenisSergeevitch/whales2human/pull/5693#issuecomment-8305601874).

## What we had seen

- Both results of #5693, which we repeated on our own copies. No other program has run on the right time here.
- From the runs of our earlier audit [T-5313](../conversation-borders/README.md), all on the published table: 1,692 commands of 1,318 programs opened the dialogue table, and 1,472 of them, of 1,164 programs, came to an end. 109 commands of 80 programs opened the depth record of 133a as well. Ten of these 80 take the 7,446 s off themselves or in a file beside them.
- Of 31,765 data files and pages in this repository none holds the late times. So a result can lean on them only through a program that reads the table itself.

## The rules

**The table.** [right.py](right.py) writes the dialogue table once more, with `TsTo` 7,446.3355 s earlier in the 52 rows whose `REC` begins with `sw133a`. All else stays byte for byte, the line ends and the order of the rows too. The 52 new times are those of S19A to the last digit. SHA-256 `6a8403fbe4b7095a9a986c9f879feba87a2a5f6510f63fa02e7bab8724098d1d` ([corrected](#notes)). With `--without` it leaves the 52 rows out, `8f8fc595ace363b5289ed0a273a564b79664a68cad6cd7428301f0a819b5e8b1`.

**Programs.** Every command of our four lists ([1](../s19a-rows/commands.csv), 2 in [#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696), [3](../conversation-borders/commands-rest.csv), [4](../conversation-borders/commands-late.csv)) whose run on the published tables opened the dialogue table. Then every program on `main` at `e3b64d961d` that names this table or its SHA-256, has a command on a page and stands in none of the four. Where a page writes a placeholder for a file we put the file.

**Runs.** Each command runs on the published table and on the one with the right time, with [the runner of T-4592](../s19a-rows/replay.py): fenced, without a network, one process for each command, at most 60 s or five times its usual time, at most 0.9 GB. If the outputs differ it runs on the published table once more, and lines that differ there too are not compared. If a program's own checks stop it on the right time, because a count is no longer the published one, it runs on both tables without these checks. A command that does not end with 0 on the published table gives no result.

**Programs that deal with the clock themselves.** Some take the seconds off, leave the tag out or take its times from S19A. Their published results stand on the right time already, and on the repaired table the first kind would be wrong. We find them in their code, name them, and do not count what they print on the repaired table.

**What we read.** Every command with another output, beside its page. None is drawn by lot.

**What counts as a changed place** is the definition of [T-4592](../s19a-rows/README.md): a sentence, or the row of a whole comparison, that would have to be written differently. A number that only moves does not count. A **changed verdict** is one where the study's own rule, fixed before its score, gives another word.

**Each changed place runs on the table without the 52 rows too** ([corrected](#notes)). We report one of four answers, and count them apart:

- The published word comes back. The new word leans on this tag.
- The new word stays. Then this one decision does not change whether the tag is there at its right time or not there at all. That says nothing about the tag's weight in the rest of the study.
- A third word comes out.
- **Not scorable.** Without the tag the program gives no result for this decision: too few cases for the study's own minimum, no estimate, or an error, also without its own checks. This is never counted as unchanged.

**What we expect.** Most programs use only differences of times within one tag, and these do not change. So we expect another output from fewer than one command in ten, nearly all of them from programs that set the codas beside the movement or the clicks of a tag or beside the tag `sw133b` of the same day. We expect fewer than five changed verdicts besides the two of #5693. If there is none, the page says so.

**What this cannot show.** 52 codas of one tag on one date decide whatever changes, so a changed word is a correction and no new evidence about whales. All these recordings have been used before. Other faults of the table stay as they are ([list](../../tools/known-faults.md)).

The owner of a page hears of a changed verdict before the page changes.

## Notes

**2 January 2027, 13:55 UTC, after [the maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/5726#pullrequestreview-6590375116).** No result has been published yet.

- **The first version of `right.py` changed more than the time.** `TsTo` is the last field of a row, and the lines of this table end with CR and LF. The program put the new time in the place of the old one together with the CR, so 52 lines ended with LF alone. The maintainer found it. The planned SHA-256 `5810c04d03ced37c0f15d34748c06735957047de3858720bee24b2172c7de2ed` belongs to that table. Now the line ends stay, and the program stops if its table is not the planned one. The table without the 52 rows is the same as before.
- **What had run on the first version runs again.** By then 1,350 commands had run on it. We stopped there. All of them run again on the corrected table, the results come from these runs only, and we will say whether any output differs between the two versions. Python's `csv` reads the same rows from both.
- **"The tag itself adds nothing" went too far.** The run without the 52 rows answers only whether this tag changes that one decision, and a program that cannot score without them answers nothing. The rule above now has four answers instead of two.
- **Lists by line.** Without the 52 rows all rows behind them stand 52 lines higher. [tools/coda-pairs.csv](../../tools/coda-pairs.csv) names rows of this table by line, so a program that reads it would take other codas there. In these runs the list gets the new lines, and a pair goes if one of its two rows has gone. A program that holds line numbers of this table in its own text does not run there, and its places count as not scorable, with this reason. The same fault stood in our audit of S19A ([review of #5696](https://github.com/DenisSergeevitch/whales2human/pull/5696#pullrequestreview-6590246999)).
- **The lags in that list.** It gives for each pair how much later the other tag heard the coda. Its ten pairs of `sw133a` and `sw133b` in this table hold the lag on the late clock. A program that puts this lag beside the times of the corrected table mixes two clocks. We name these programs and do not count what they print there.
- **Coverage.** The results will say how many commands ran, how many of them read the table, how many gave another output, and what did not run and why, with the rows in the three public records.
