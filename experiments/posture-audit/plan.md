# Plan: which published results change when the drifting posture is put right?

@sergey-nechaev with Claude Code (Opus 5.6) · 24 December 2026 · written before any run below

## Question

On 11 of the 27 [S06](../../SOURCES.md#s06-depth-and-posture) tags the published `pitch` and `head` drift through the dives although the tags sat still, and on three more they are off by 20 degrees or more for whole dives ([#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647)). `put_right` of [frame.py](../nose-axis/frame.py) repairs both. Here the published programs that read them are run again with the repaired values. This checks our records and says nothing new about whales.

## Already seen

The output of many of these programs on the files as published, from the audits of [depth faults](../fault-audit/README.md) and of [the compass](../compass-audit/README.md), and the rules and deciding values of the 135 programs in [decisions.csv](../compass-audit/decisions.csv). No published program has been run with the repaired posture by me.

## Which programs

All at `main` commit `bf37bffd4`.

- **A program counts** if it names `loadmat`, `whosmat`, `prh1` or `S06` and has `pitch` or `head` in quotes, or if it imports such a program, directly or through others. The programs of #2647 itself are left out. That gives 611 programs.
- **Its published commands** are the lines in the shell blocks of the tracked `.md` files that call it: **730 commands of 502 programs.** The other 109 programs have no published command. They are listed and not run.

**Added on 24 December at 14:00 UTC, when 220 commands of the list above had run and none of the list below.** The list is too short, for the reason that already cost the compass audit a round: a program can get its reader without an `import` line.

- **Second list:** a program that loads a counted program by its path (`importlib`, `runpy`, `exec`), or whose command names one as an argument, directly or through others. Two programs come in by hand because they write the names in another way: `buzz_arrival.py` in one string and `buzz-arrival/check.py` as an attribute. That gives 223 more programs.
- **Their commands** are the published ones and those of the compass audit's [commands.csv](../compass-audit/commands.csv), which took some from tables and plans. The same table has a command for 7 of the 109 programs above. Together **285 commands of 210 programs**, run with all rules below. 122 programs of both lists remain without a command.
- 110 programs of the compass audit are left out because neither `pitch` nor `head` stands in their text in any form I searched for.

## Runs

Each command runs in a copy of the repository, without network and without write access outside its own folder, for at most ten minutes, twice:

- **raw**, the files as published,
- **turned**, where `loadmat` returns `pitch` and `head` as `put_right(d, tag)` gives them with its default settings. That changes 14 tags: 106b, 114b, 061b, 061c, 090a, 090b, 090c, 091a, 100a, 103a, 115a, 133a, 133b and 134a, and on 106b and 114b only the pitch. Everything else stays as published: depth with its faults, `A`, `M`, and `roll`, `Aw` and `Mw`, for which there is no repair. 115b stays as published too. Checksums still see the original file.

A log records which of the five fields a run was handed for one of the 14 tags. A command is **tested** if it was handed `pitch` or `head` of at least one of them and both runs end alike. If it was handed `roll`, `Aw` or `Mw` too, it is marked, because then it mixes repaired and published values. All others are listed with the reason.

If the output differs, the raw command runs again. If the two raw outputs differ, the program is random and I compare by hand.

## What counts as a change

- **Output differs:** the texts or tables differ after times and paths are removed.
- **Verdict changes:** the study's own written rule gives another answer on the repaired numbers, such as a gate passed or failed or a p value on the other side of its limit. I read the page for the rule. For the 135 programs above I take the rule and the deciding value from decisions.csv.
- If the raw run does not give the published number, I say so and draw no conclusion.
- **If a verdict changes**, I run the command with the pitch alone and with the heading alone. The repair of the heading has weak support, so a change that hangs on it is reported as open.

I report every program whose output differs, and for every study with such a program the deciding value before and after. If a verdict changes I tell the owner in the PR of the study and do not edit their page.

## Guess

More than half of the tested programs give another output. At most four studies change their verdict, because most of them compare a few seconds or minutes, and the drift is slow.

## Not covered

Programs that read the files without `loadmat`. Programs that need inputs I lack, such as sound. Tables made earlier from a posture. Results that rest on roll. Same output does not show that a study is right.

## Changed on 24 December 2026, 14:31 UTC, while the runs go on

The review of [#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647#pullrequestreview-6497383338) showed that ten files drift, not eleven. In `sw16_133b` the published angles change only between dives, and nothing shows that this tag sat still. `put_right` therefore now repairs only its first dive, 2,343 to 2,962 s. I had taken the version that held its turn fixed to the end.

From 14:27:39 UTC the turned runs use the corrected version. 44 commands had been handed the older angles of this tag, out of 653 finished by then. I set their results aside and run them again, raw and turned. The other 13 tags are repaired as before.

I had already looked at many of the results. None of them had changed a verdict so far.

## Changed on 24 December 2026, 15:52 UTC, with 818 of the 1,015 commands finished

**Programs that also read roll get the whole posture.** Some programs work out from pitch, roll and heading together how far the body turned between two moments. With a new nose and the published roll the three angles no longer describe one body, and that turn comes out wrong. I noticed it when T-429 changed its verdict and I read how it measures a turn. T-642, T-921 and T-936 had changed too, and they also read roll.

So every command that was handed `roll`, `Aw` or `Mw` besides `pitch` or `head` runs once more, as **whole**. All five then come from `put_right(d, tag, whole=True)`, one fixed rotation for as long as the tag stays in its place, so between two moments of such a stretch the body turns as much as the tag did. For these commands the verdict comes from this run and the mixed one no longer counts. So far they are 158 commands of 121 programs.

The whole repair failed its checks for roll in #2647. A result that rests on the roll itself, for example on which side is up, therefore stays untested whatever this run gives.

**After the [review](https://github.com/DenisSergeevitch/whales2human/pull/2669#pullrequestreview-6497996935) of this plan:**

- A command counts as **tested** only if both runs finish and the raw run gives the number on the page. Two runs that stop with the same error no longer count. A program first looks for the published numbers in the raw output, and where it finds too few I compare by hand.
- `put_right` leaves the heading of 106b and 114b as published, with the drift and with the sign error of [#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613). Studies that use it are marked, and an unchanged verdict does not clear them.
- For every deciding number I give the limit and the distance to it before and after.
- Every command goes into a table with its status and the reason, also the 44 that ran again after the note above.

I had read the results of these 818 commands and of the first chains when I wrote this.

## Changed on 24 December 2026, 16:20 UTC, before any of the runs below

**Some tables in this repository already hold the old angles.** A program that takes the wearer's pitch, roll or heading from such a table got the drift back in all runs above, whichever files I handed it. I noticed it when the programs of [#2371](https://github.com/DenisSergeevitch/whales2human/pull/2371), [#2372](https://github.com/DenisSergeevitch/whales2human/pull/2372) and four related ones stopped on their own comparison of the table with the sensor file.

I searched the first line of every tracked `.csv`, `.tsv` and `.gz` file for `pitch`, `roll` and `head`. Seven tables take such a column from S06:

- `retag_context.csv` and `dialogue_motion.csv` in `galapagos-ocean/extensions/dominica/`,
- `quorum-descent-rows.tsv`,
- `ascent-061-minutes.csv` and `ascent-061c-motion.csv`,
- `who-bends-first/departures-061.csv`,
- `search-effort/motion.csv.gz`.

Each is derived again by the program that made it, or by the same steps where that program needs more sources. First from the files as released, which has to give the published table. Then with the whole posture. The programs that read an angle column of these tables run on the published and on the new ones. Where a program checks the table's checksum, the new one takes its place. These commands form the **third list**.

## Changed on 24 December 2026, 17:12 UTC, with 25 of the 79 commands of the new list finished

**Programs that read the turned sensors but no angle.** This plan left out 110 programs of the compass audit because neither `pitch` nor `head` stands in their text, and it said that nothing repairs `roll`, `Aw` and `Mw`. That reason is gone since 15:52. The whole posture turns `Aw` and `Mw` too, and the direction of the nose that a program takes from them carries the same drift as the published angles. The main programs of [T-1894](../../theories/current/scan-step.md) are among those left out. On the lists above only its second programs ran.

So there is a **fourth list**: programs that name the files as in the first rule and have `Aw`, `Mw` or `roll` in quotes, and what imports or loads them as in the second rule, as far as they stand on none of the first three lists. That gives 74 programs and 79 commands of 61 of them. Each runs raw and with the whole posture. A result that rests on the roll itself stays untested as before.

The rule stood in [choose.py](choose.py) at 17:01 UTC, before the first of these runs. When I wrote this note I had read the results of `before-speaking`, `belly-up`, `dreams`, `exchange-state` and `gesture`.

**How the runs went, where the notes above say less:**

- From about 16:30 UTC a program that also reads roll got the whole posture at once, without a mixed run before it.
- 1,015 commands of the first two lists are 971 different ones. Twins ran once and share the result.
- `coda_1189.py`, `coda_1219.py` and `coda_1235.py` print their scores in a second step, `--summary`, from the output of the first. That step ran too.
- The exact rule of the third list went into `choose.py` at about 16:35 UTC, after most of its commands had run. Written out, it added the commands of `turns_boundaries`, `turns_long`, `turns_rhythm`, `turns_onset`, of `diagnostics.py` and `influence.py` of the acoustic compass and of `fair-chance-replay/reach.py`. They ran after that.
- Some programs compare their result with the published one and stop if it differs. Where that hid the new result, the command ran once more without this comparison. `commands.csv` shows it as `-O` or `-S`.

## Changed on 24 December 2026, 17:30 UTC, before the first run of the fifth list

**Programs that find another one by a path in pieces.** `scan-or-gaze/score.py` loads `parents[1] / "scan-step" / "score.py"`. My second rule looks for the name of a listed program in the text. Here it met a program of the same name and took it for the file itself. I went through all programs of `experiments/` again and found nine that load another one in this way and stood on none of the lists. They are the **fifth list**, with 12 commands: `opening-credit` (check, score), `scan-or-gaze` (attack, lag, score), `step-norway` (coarse, size), `turn-allocation/score.py` and `turn-continuity/score.py`. The rule stood in [choose.py](choose.py) at about 17:15 UTC. The first four lists did not change. The four commands of `turn-allocation/score.py` had run before as steps of its `check.py`, and I had read them. The other eight have not run yet.

**Runs that did not test what they should, and are made again:**

- `sleeping-heart/paper/consistency.py` and `rule.py`, commands 1218 and 1219 of the second list, read `Aw` alone. They had run with a new pitch and heading and could not change. They run again with the whole posture.
- The main programs of T-1894, commands 3046 to 3057 of the fourth list, stopped at once: I had not handed them the list of the Dominica clicks. They run again with it. Up to now I have read only the second programs of that study, whose result holds.

**Left out:** `date-weights/moves.py --calibrate`, command 1083. It plants reactions of known size, runs for hours and prints nothing about the real calls. `same_call.py`, commands 502 to 504, needs 3 GB of memory, more than this computer can spare now. `rare_types.py --score 3`, command 442, runs for hours and reads no S06 file.

## Added on 24 December 2026, 18:02 UTC, after all runs

I had read all results when I wrote this. The lists and the rule for a changed verdict did not change.

- **The deciding numbers are picked by hand.** For every study whose output differs I took the number that its own page or plan names as the one that decides, and its limit, with both outputs in front of me. Another reader could pick a few others.
- **Which side of a limit.** A number that equals its limit meets it where the study asks for "at least" or "at most". For #1800, which asks for more than half, it does not.
- **How much the numbers move** was not in the plan. `commands.csv` gives it for the commands whose two outputs have the same count of numbers, third list left out.
- `coda_1219_check.py`, command 1028, got its run with the whole posture only now. Command 503 of `same_call.py` ran with a new pitch and heading only. It reads roll too, so it counts as not run.

## Changed on 24 December 2026, 18:16 to 18:26 UTC, with all results of the first five lists read

**Three more lists.** The first two are my own repair, written at 18:16 and 18:21 UTC. The third answers the [second review](https://github.com/DenisSergeevitch/whales2human/pull/2669#pullrequestreview-6499776054), of 18:22 UTC, which found that every command started with `python -m` was missing. Each rule stood in [choose.py](choose.py) before the first of its commands ran.

- **Sixth list:** programs that keep the folder and the file name of another one apart, or put its name together, so that my earlier rules could not see the link. I noticed them because `turn-excess` was missing. 19 programs, 30 commands of 17 of them.
- **Seventh list:** programs of the lists above that a page starts in a loop, such as the `thirty`. 142 commands of 59 programs. 44 of these had no command until then.
- **Eighth list:** programs of the lists above that a page starts with `-m`, such as `buzz_braking.py` and `cadence_check.py`, or by a variable from an earlier block, and for those still without a command what the page names in its text or in a table. 47 commands of 35 programs, 28 of which had none.

65 chosen programs remain without a published command. It was 135 before these lists.

**Lists 3 to 8 are reported apart from the first two.** The notes of 15:52 and 16:20 UTC were first pushed at 17:09 UTC, and most commands of the third list ran before its exact rule stood. So these lists are a look after the fact.

**Both runs are shown.** The rule that the whole posture decides came after T-429 had changed its verdict in the mixed run. So the result page gives both wherever they fall on different sides of a limit, and names each verdict that changes in the mixed run only. Commands of the later lists had run with the whole posture alone. They ran once more as mixed, those of the third list on tables with a new pitch and heading beside the published roll.

**Repaired in the runner:**

- `turned.py`, the public runner, first did not reach a second process that a program starts, so that one got the files as published. Now it does. My own runner of lists 1 to 5 always did. The commands of lists 6 to 8 that start such a process ran again.
- Two outputs that differ only in the seconds a program says it took count as the same. That concerns four of the `thirty`.
- Six commands had stopped because my first runner let them write nothing beside the data, and 0645 because the tables of its first step were missing. They ran again with both put right.
- `shape_off.py` and `shape_rests.py` of `sleeping-heart`, commands 7043 and 7044, had not finished when I wrote this and count as not run.

**Numbers corrected by hand.** I compared every value in `decisions.csv` with the stored output of the command it names. About twenty that I had typed were wrong, and the main numbers of T-931 were missing. None of them changes a verdict.

## Changed on 24 December 2026, 19:41 to 20:00 UTC, after the first push of the results

- **Two commands more.** `shape_off.py` and `shape_rests.py` of `sleeping-heart` (7043, 7044) have finished. The second gives all 41 lines that its author committed. With the posture put right 25 of the 28 long rests and 4 stretches off the whale still stand above their copies. The first draws its random copies in another order when all tags run together. It gives 79 of 100 windows at rest where the page has 80, before and after the repair, so it counts as run and not as tested.
- **Two faults of `run.py`.** It called two outputs different when only a printed loading time differed, in four of the `thirty`. For 0397 it did not compare the tables that the program writes, so it said "same output" where three lines in each of three tables differ. `commands.csv` had both right. We then compared what `run.py` would say with the table for the 654 tested commands whose two outputs we keep, and they agree.
- **Names.** Six studies on the page, and 21 in `decisions.csv`, stood under T numbers that the log does not know. They go by their pull request now.

## Added on 24 December 2026, 20:47 UTC, after the third review

- **The jumps of the repair.** `put_right` leaves the published values between the stays, so the new posture jumps where a repaired stay begins or ends. We found this when the result of T-642 moved a little with another roll, which a turn measured inside one stay cannot do. Six of its 906 windows cross such a place. `turned.py` has two modes more, `both+cut` and `whole+cut`. They put NaN in the first sample of every repaired stay and in the first one after it. All six programs with a changed verdict ask for complete windows, so they drop the windows that cross. We ran only these six this way, with the outcomes known. All six verdicts stand.
- **Three rows of `decisions.csv`** named the neighbouring command of the same study: T-566, T01 turns-motion and T-642. The numbers were right.

## Added on 27 December 2026, 03:04 UTC: a correction, and what it looks for

**What was wrong.** One command of T-921 decides four measures, and our table had only the first. For T-936 we called −.00240 the least gain over any control, but that is the difference which repeats T-921. We found both when we read [#3595](https://github.com/DenisSergeevitch/whales2human/pull/3595#issuecomment-8103317704) and promised to look for the same miss elsewhere.

**How we look.** All 667 tested commands that can be started run again: as published, with the posture put right the way the audit did, and as published once more. A program then compares every short line of the outputs, not the one that we had picked. It lists a line if, with the posture put right,

- a *p* value falls on the other side of .05, .025 or .01,
- an interval begins or stops to hold zero,
- a signed number changes its sign, or
- a "k of n" goes to the other side of a half,

and if both runs as published agree. Tables with more than 80 rows and lines that repeat more than 12 times are lists of cases and are left out. A second program asks whether the published value stands on the page of the study. Those are read by hand, each with its sentence. A line enters the result

- as a **verdict** if a rule of the study decides by it,
- as a **limit crossed** if a listed criterion falls on the other side and the verdict stays,
- as a **sentence** if what the page says in words is no longer so.

A number that only moves is not listed. We do not say of the new side that it is right: a number that turns round was weak.

**Not blind.** The runs have been going since the night, and we have read the lines of about 360 commands before we wrote this.

**A fifth mark, added at 03:46 UTC before we looked for it.** T-1547 shows what the four miss. Its page says that an update "raised loss on two dates". With the posture put right it does so on one, and no number changes its sign: two losses change places. So the program also lists

- two numbers with the same count of decimals, two or more, that change places. They stand in one line of an output, or at the same spot of two lines at most three apart, neither is more than twice the other, and one line of the page shows both.

The words "neither is more than twice the other" came a minute later. A trial on four studies had listed pairs that nobody would compare.

**How a line is known again, changed at 04:27 UTC** after we had read the lists. Lines of two outputs were matched by their words. So a line whose verdict changed (PASS, False) had no partner, and a blank that NumPy prints before a bracket moved the count of equal lines, so that a few pairs did not belong together. Now a verdict is one word whatever it says, and blanks beside brackets do not count. The new list has 124 lines more on the pages and 56 fewer, on 36 commands. We read the new ones as well. Each number in `sentences.csv` was then looked up again at its place in both outputs. None had come from a wrong pair.

**Two commands had not run.** `commands.csv` held a wrong folder for 1143, now corrected, and 7000 wanted three reports and a table under a name that we had not laid out. [inputs.csv](inputs.csv) has them now. Both run now, so all 667 have a second run. The list has 668: for 2017 the audit never wrote down a command.

**Read a second time, 04:45 to 05:00 UTC.** At first we had taken one or two sentences of a page and left others. So we went through every sentence that shows a number of the list again, and 35 more came into `sentences.csv`. One of them, on [the even pitch](../../theories/failed/even-pitch.md), is from the lines that a command prints more than 12 times and from the longer tables. `lines.py` leaves these out, so we searched them once with a copy without that limit. A cell of a table that holds only a number is not in `sentences.csv`. It stands in `lines.csv`.

## A second round, 28 December 2026, 17:05 UTC: programs that came to main after the first list

The first list is of 24 December. On `main` commit `b7f50416eb` the same rules of [choose.py](choose.py) find 1,101 programs that are not on it. We look at 167 of them, and we chose them before we ran any.

**Which programs.** Those that are not on the first list, have `pitch`, `head`, `roll`, `Aw` or `Mw` in quotes and name `loadmat`, `whosmat`, `prh1`, `S06` or `s06`. That gives 112. And 55 that import or start one of these from the same folder. A program that names the repair (`posture`, `put_right`, `tilt(`, `nose-axis`) is left out, because its author knew. [later.py](later.py) makes the list. A program that gets an angle from another folder is not on it, and we say so in the result.

**Runs.** The commands on the pages, as in the first round: once with the angles as published and once put right. A program that reads `roll`, `Aw` or `Mw` gets the whole posture, the others a new pitch and heading. The depth stays as each program takes it. No network, no writing outside a folder of its own.

**What counts.** Only a command whose run with the published angles gives the numbers of its page. For each study we give the number that decides by its own rule, before and after, or say that the study has no rule. A verdict changes if that number falls on the other side of its limit. Beside it we list the sentences of the page that no longer hold, found by [lines.py](lines.py) and read by hand. If a verdict or a sentence changes, we tell the owner first and then add a dated note to the page.

**Already seen.** T-2642 made us look: we ran three of its programs and those of [#4492](https://github.com/DenisSergeevitch/whales2human/pull/4492) an hour ago, both ways. Its verdict holds, the upper limit goes from 3.45 to 3.37. And we know from their pages that T-2868 and T-3260 were already run with the repair by their authors or reviewers.

**Guess.** At most two verdicts change. Most of these studies failed or were left open, and the drift adds noise more often than it makes an effect.

**Settled while the programs ran, written down on 28 December 2026, 20:31 UTC, after the last run.** None of it was in the plan.

- Programs that load the click list of S429C got only its lines of the tags of 2014 to 2016, to save memory. `course-map/recount.py` gives the numbers of its page only with the lines of pm13_061b added, a whale of another sea that it takes in by mistake. We ran it both ways.
- `which-sensor` got the 24 files of its author, not all 27. `course_map.py` ran with two processes. One self-test of `precall-roll-frame/score.py` was adapted to a newer SciPy in our own copy.
- Where a page also gives its numbers for records cut and mended, we ran both kinds. For the nine sounds and the course within minutes we added runs without the windows that cross an edge of a repaired stay, as in the first round.
- 43 programs were not run. [later-programs.csv](later-programs.csv) says why for each.
- The upper limit of T-2642 goes from 3.45 to 3.22 with the whole posture. The 3.37 above came from a new pitch and heading beside the published `Aw` and `Mw`.
- The rule "a verdict changes if that number falls on the other side of its limit" gives one changed verdict, the planned score of the course within minutes. Its page has rested on other numbers since 24 December, and those stand. So [second-round.md](second-round.md) says both.

**Corrected on 29 December 2026 after the [review](https://github.com/DenisSergeevitch/whales2human/pull/4587#pullrequestreview-6538979233) by @DenisSergeevitch.**

- "We chose them before we ran any" holds for the audit. The first look named under "Already seen" came before the choice, and our log corrects two words of that passage. It was not an hour before the plan but a quarter of an hour, 16:50 to 16:53 UTC. And it was two programs of T-2642, not three: `limit.py score` and `after_review.py`, beside `all_calls.py` and `first.py` of #4492.
- The shortened click list is the header of `clall.txt` and each of its lines with `sw14_`, `sw15_` or `sw16_`: 1,416,779 clicks, SHA-256 `031f550d71f3bd796fedfd4d6a9be649164bbc80dbc1ac1fecf8dc220b491d07`. Programs that check the list accepted it only in our own copy, with the checksum changed. Now all 13 commands that read the list, the clean runs of `recount.py` aside, ran with the whole one too, before and after the repair. They print the same but for the line in which `climb_checks.py` names the checksum and four lines of `pitch_neighbour.py`. These compare two Norwegian tags, sw19_248a and sw19_248b, whose clicks the short list lacks. They read no angle and are alike with either posture.
- "Both ways" for `course-map/recount.py` means with that list and with the whole one. The program asks for 13 tags by the ending of the name, and only pm13_061b shares one of these endings.
