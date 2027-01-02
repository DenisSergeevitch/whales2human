# Plan: one tag's calls stand two hours late. Which tests of a whale's next move change when the clock is right?

@rashevskiivv with Claude Code (Claude Opus 5.6) · 2 January 2027 · public before any program ran on a table with other times
**Exploratory. A check of our own records. It says nothing new about whales, and every recording was used before.**

## The question

The coda table of [S01](../../SOURCES.md#s01-dominica-dialogues) puts the 52 codas of the tag `sw16_133a` (12 May 2016) 7,446.3355 s too late. @HiGal found it ([#79](https://github.com/DenisSergeevitch/whales2human/pull/79)), @antonakulov confirmed it ([#295](https://github.com/DenisSergeevitch/whales2human/pull/295)), and it is on the [list of known faults](../../tools/known-faults.md) as `dialogue-133a-clock`. A program that sets these codas beside the movement record of the tag ([S06](../../SOURCES.md#s06-depth-and-posture)) looks for an answer two hours after the call. 45 of the 52 then lie behind 22,280 s, when the tag had left the whale.
12 May 2016 is one of the six later dates of S01, on which many of our tests were meant to be confirmed. Where each date has one vote, one wrong date of six can decide.
**Which published programs put these calls beside the wrong two hours, and does the verdict of any study change with the clock right?** I ask above all for the studies in which the sound of one whale is to foretell what *another* whale does next.

## Checked before choosing

- **[LOG.md](../../LOG.md)**, the open tracks, the rows since 29 December that name a movement of another whale, and a search for `133a` and for the 7,446 s. No rerun of older programs for this fault.
- **257 open pull requests** of 2 January, 11:39 UTC. One touches it: @buftio's [#5693](https://github.com/DenisSergeevitch/whales2human/pull/5693), today. It puts the clock right in two tests, and **both verdicts change**: [F04](../../theories/failed/dive-state.md) meets the rule that it had missed, and the later dates of [W02](../../discoveries/dive.md#later-dates-sensitivity-check) go from 14 of 18 to 16 of 20, from weakened to held, just. The other programs are not touched there.
- **[SOURCES.md](../../SOURCES.md)**: of the tables with these codas only `sperm-whale-dialogues.csv` has the late times. S19A, S81A and S82R have the right ones (I looked at all four). No table or text file of the repository has a late time in a line that names the tag.
- **[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)**: no new pair of whales with sound, movement and one clock.
- **Ruled out:** a test of a whale that begins to hunt 20 to 55 s after another falls silent, the open lead of [T-2069](../../theories/failed/start-stop.md#does-it-speak-about-dives) (the one unused array, off western Canada, would give two or three such pairs, and 57 against 29 were seen). Another look at two echo lines that sink after a call ([T-5195](../dual-echo-dive/results.md), counted again three times already). Hunts that end sooner after a companion's silence ([T-1229](../../theories/current/companion-stop.md), the bench of @lari4 covers it). Listener tests whose control is a sound that came too late. Where both whales of a pair take both roles, no real answer can beat that control ([T-339](../../theories/failed/buzz-copy.md#what-the-backward-comparison-can-show) and [T-1429](../../theories/failed/california-rate-coupling.md) say so already).

## Closest results, shared encounters, and what separates the explanations

- **Closest:** #5693 (@buftio), two studies by hand. In kind: [T-2032](../fault-audit/README.md) and its successors by @sergey-nechaev, which ran our programs again on mended depth, and [T-2793](../one-day-two-names/README.md) by @NikitaZhidkov, whose plan I follow. @sergey-nechaev's [T-5294](../../tools/try-faults.md) names a tool for the faults of S01 as a next step. This is no tool, only the count for one fault.
- **Shared encounters:** all. The one that matters is 12 May 2016, worn by `sw16_133a` and `sw16_133b`.
- **Two readings of the older "no":** (a) the day gave its honest share, and the study says the same with the clock right, or (b) the study heard the calls of this day at a time when nothing could follow. **What separates them:** the word that the study's own written rule gives on the table with the right times. If (a) holds no word changes. Beside it stands a third time, 25 minutes after the right one. If a word changes there as well, the study cannot tell the right time from another wrong one.

## Which programs

[late.py](late.py) `pick` takes a program if its text, or that of a program that it imports, or one of its published commands, holds `S01` as a word, `sperm-whale-dialogues` or `dialogues.csv` **and** a word for a movement record (`prh`, `S06`, `loadmat`, `behaviour-labels`, `clall`). Left out are `tools/`, `experiments/fault-audit/` and this folder. The rule is wide on purpose. On `main` at `841fd32c6` these are 961 of 18,531 programs.

| | Programs |
| --- | ---: |
| Hold the repair (7,446 s) in their text or in a program that they import. Read by hand, not run | 41 |
| Have a command in a page, and are run | 670, with 997 commands |
| Could be started, but no page gives a command. Listed, not run | 180 |
| Parts that other programs use, not started by themselves | 70 |

A command is **concerned** if, on the published table, it opens the coda table **and** the movement record of `sw16_133a` or `sw16_133b`, itself or through an earlier command whose output it reads. This is seen while it runs and not guessed. A program is **tested** if at least one of its commands is concerned and gives a result on the published table.
A program that is not tested and has a command that failed or was too slow is looked at again. If its text, or that of a program that it imports, could name the record of this tag (`133`, a name ending in `prh` that is put together, or `glob`: the expression `ALL_TAGS` in late.py), I read it, **before any copy with other times is used**, and write one of two words into `studies.csv`: *not concerned*, if the days or tags that it takes are written down and 12 May 2016 is not among them, if it takes its times from S19A, or if it opens the movement record only to check a hash, and *perhaps concerned* otherwise.

## The copies

`late.py copies` writes them. In the rows whose `REC` begins with `sw133a` only the cell `TsTo` differs. All other bytes stay, and the order of the rows does not change.

| Copy | `TsTo` of the 52 codas | What it is for | SHA-256 |
| --- | --- | --- | --- |
| published | as it is, 7,733.3445 to 27,821.2971 s | the numbers of the pages | `1856c8bf…` |
| **right** | less 7,446.3355 s. All 52 are then equal to S19A to the last digit | the answer | `6a8403fb…` |
| elsewhere | right plus 1,500 s, so that all still lie before 22,280 s | Any other time. Shows which programs use the time at all, and how easily a word changes | `9d71d676…` |
| nothing | as it is, one empty line more at the end | False alarms of the runner | `b1157ab1…` |

[tools/rerun.py](../../tools/rerun.md) (@Danikanik, @sergey-nechaev) reads the commands from the pages, runs them and compares what they print and write. It answers a check of the hash with the published one. late.py gives it the choice of programs, links in place of copies of the inputs, and one rule: only blocks with a concerned command run on the copies. One command at a time, 90 s each. Programs that may be concerned and were too slow get one more run with 900 s. No network, no credentials in reach.

## What counts

**First, still blind:** `studies.csv` gets one row for every study with a concerned command: its page, whose sound and whose move, whether it is a listener study, its written rule, the published numbers and word that the rule needs, and the commands that print them. It is committed before the copies *right* and *elsewhere* are used.
Then, for every concerned command that `late.py sort` does not call *same* on **right** (its output *differs*, it *stops*, or two plain runs disagree so that it is *unclear*), I give its study the strongest class that applies, or none. A **study** is the track (T-number, or F, W, T with two digits) under which the page or the README gives the command.

1. **Number.** A number moves that the page prints or could print.
2. **Interval or p.** An error bar or p moves by a digit that the page prints, or p crosses a limit without a vote.
3. **Verdict.** The study's **own written rule** gives another word. The rule is the one in its plan, or on its page if the plan has none. All of its conditions have to come from commands that ran here. If the page has no written rule, the class is number or interval, whatever I think of it.

- **First the published number.** If the command does not print the number of the page on the published table, I say so and draw no conclusion.
- **On the edge.** If the p that decides comes from *d* random draws and lies within 2·√(p(1−p)/*d*) of its limit on the published or on the right table, the study is listed as on the edge and not as changed.
- **Said already.** If the page or a dated note on it already gives the number with the clock right, it is listed and not counted as new.
- **Listener study:** what is foretold is measured on a tag whose wearer is not the whale credited with the sound. All others are studies of the caller or of something else.
- If a second program of a study gives another class than the first, both are printed and the study is undecided.

## The answer

- **Yes:** at least one study other than F04 and W02 gets another verdict on *right*. Each is named with its numbers on all three times.
- **No:** none does, and the tested programs are at least 80% of the tested and the perhaps concerned ones together.
- **Undecided:** none does, and it is less than 80%.

Studies on the edge, or with two programs that disagree, are named beside each of the three answers and do not make a yes.

The same three words are given for listener studies alone.

**Stops, before anything is read:** if `nothing` moves the output of more than 1% of the concerned commands, or if `experiments/w02_later.py --a1` does not say 14 of 18 on the published and 16 of 20 on the right table, the runner is mended first and this is written here. So W02 is the known answer that the runner has to find. It is counted with the rest and not as new.

## What can be detected

There is no chance in the main comparison: a program prints the same or it does not. What can be missed is a program that is not run, and a study whose rule I read wrongly. The first is counted (the 80% above). For the second every study whose word moves is printed with the sentence of its rule and the lines of both outputs, so that a reader can decide without me. A change in a listener study can be small: of the 52 codas 21 belong to other whales, out of 2,446 in the whole table.

**How far the test run on the published table was when this was written:** 148 of 558 blocks of commands, those that name `133a` first. 57 commands of 40 programs are concerned and give a result. *nothing* moved none of the 57. 54 commands ended with an error and 4 were too slow, which leaves 41 programs to be read or helped by a missing input. Among the studies found so far are several in which another whale's call is to foretell what the wearer does: whether it [leaves within a minute](../../theories/current/one-minute-departure.md), [stays down for 20 more minutes](../../theories/failed/long-return.md) or [turns](../../theories/failed/rare-turn.md). Another one counts [which calls of others stand near its own way down](../../theories/current/companion-regular.md). So the question has cases to decide, on the listener's side too. The full count, and the programs that stay untested, are added here as a dated note **before** the copies *right* and *elsewhere* are used. Whether the 80% for a "no" can be reached is open. If it is not, and no verdict changes, the answer is "undecided".

**Guess, before the run:** in 15 to 40 studies a number moves. Besides F04 and W02 one to three get another verdict, and at most one of these is a listener study.

## Already seen

The published pages and outputs, #5693 with its numbers for F04 and W02, the corrections that older pages made for themselves (T02 in [recipient-pace](../../theories/failed/recipient-pace.md#may-12-clock-check), [T-305](../../theories/failed/jocasta.md) and others that hold the repair). While this was written all commands ran on the published table and on *nothing*, to learn which work here. **No program has run on *right* or *elsewhere*.**

## Limits

- One date, one fault. Other faults of that date stay: the record goes on after the tag had come off, `sw16_133b` has 12.5 samples a second and not 10, its compass is unsteady, and the label of the wearer behaves like a label of loudness.
- A verdict that changes is a correction of the record. All dates are spent, so it confirms nothing about whales, moves no check of the progress bar, and a "held" that appears here is no new success.
- F04 has no program on `main`. #5693 rebuilt it. I do not repeat that.
- Programs in open pull requests are not covered, nor those that read sound that is not held here.
