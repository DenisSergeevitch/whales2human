# T-5512 · Plan: which results change if the Norwegian click trains are read as their authors read them?

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 1 January 2027 · written before any published command of main ran on a changed table

**This checks our records. It says nothing new about whales.**

## What is misread

[S299R](../../SOURCES.md#s299r-regular-search-trains) lists 9,391 click trains of 15 tagged whales off Norway: 7,466 regular ones (`RC`), 1,924 buzzes and one doubtful buzz. Many studies here rest on it. Four things in it are easy to take for something else.

1. **`Focal` does not say whose clicks a train holds.** It is `FALSE` in all 1,600 rows of `sw17_182a` and `sw17_186a`, and in no other row. These two were the second whales of the two pairs of 2017. The ship worked on their partners, and the cruise report calls those "focal" (S101T, quoted in [norway-pair-separation.md](../../theories/failed/norway-pair-separation.md)). In the sessions that both whales of a pair heard, `SELmax` reached 125 to 128 dB at these two and 153 to 167 dB at their partners. The authors' scripts use the mark once, to pick rows of an exposure for a picture ([1_visualization.R, line 161](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/1_visualization.R#L161)). Some pages had this right, such as [paired-foraging-four.md](../../theories/failed/paired-foraging-four.md). But 27 pages ask for `Focal == TRUE` and so lose two whales. Seven more name `Focal = False` as a limit on whose clicks these are.
2. **One regular train in five is none that the authors would count.** They keep those with more than 5 clicks and at most 5 a second ([2_GAMM_analysis.R, lines 94 to 96](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/2_GAMM_analysis.R#L94-L96)). That leaves out 1,478 of 7,466. Their median length is 0.21 s, against 53 s for the others. 899 of them come straight after a buzz, and they are 47% of all regular trains that do. With this rule and the authors' three dive states we get the 5,963 regular trains and 1,910 buzzes that the script notes. [T-2980](../../theories/current/s299r-rc-odba-vs-click-level.md) found in review that its result does not stand without these rows.
3. **`BP` does not mean "before any sonar".** 3,018 of the 8,087 rows with this type come after the first sonar of their tag. This is [known since #2002](../../SOURCES.md#s299r-regular-search-trains), and most later studies cut each tag there.
4. **37 rows repeat the tag, the start and the label of an earlier row.** Most later studies keep the first one only.

## Copies

[copies.py](copies.py) writes them from the pinned table, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`. Nothing else changes.

| Copy | What differs | Rows | SHA-256 |
| --- | --- | ---: | --- |
| `whales` | `Focal` is `TRUE` everywhere | 1,600 | `8ffdf70ec4292b9c393c780ded3bb99270a192c2d6b00cd7efada252a7846937` |
| `trains` | The trains that the authors leave out are called `weak` in place of `RC` | 1,478 | `a16efbf7beeb918ccaf119e4943d51999e4e6b83509ee5826d9a790ff43590dc` |
| `gone` | The same trains are left out, so the next row is the next train that counts | 1,478 | `7918330294c0b998c9554c0e994e52c446d07185bb457d9bca0f8371fa2ac0a9` |
| `before` | `BP` after the first `CAS`, `HPS` or `MPS` row of the tag is called `after` | 3,018 | `9c019527a81882db2d05468969224320b7c2c4e7306f64082eff9a14d0db269f` |
| `single` | The second rows are left out | 37 | `d3dab3b5ddc67063d486ab044cff8f81bd2c696cb4dd095a4cb1cf7b147a4f74` |
| `all` | `whales`, `trains`, `before` and `single` together | 5,042 | `eb431d438d082e22c07c6ae929c6d90f43d40beea4365124ae27c2ac615ed799` |

The authors also leave out 76 rows in which the dive state is missing, 1, 5 or 6. That is a choice for their question and no fault, so no copy does it. Their paper, as T-2980 quotes it, says fewer than 5 clicks where the script says 5 or fewer. That is 1,450 trains in place of 1,478. We take the script, because its counts come out. Some studies here leave out short trains by the paper's rule already. On `trains` and `gone` they lose 28 more at most.

`pausedur` and `nextLabel` keep their published values in every copy. The authors leave rows out too and do not join the pauses ([lines 64 and 75](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/2_GAMM_analysis.R#L64-L76)).

## What runs

- All commands that `tools/rerun.py list --reads 'Supplement_data|s299r_supplement|S299R'` finds on the pages of main at `f85e0a44b8`, 430 by a first count. A command whose program does not open the table drops out.
- The [shared runner](../../tools/rerun.md) by @Danikanik runs them on the published table and on the six copies, one at a time, fenced and without network, 120 s for each command. What takes longer runs once more with 900 s.
- A copy counts as the published table in the programs' checksum tests. If another check of its own stops a program on a copy, because a count or a name is not one that it knows, it runs without that check on both tables. We compare it only if it then still gives its published output on the published table. What cannot run is listed.

## How we read it

- The runner marks a command if a word of verdict changes in its output, a p crosses .05, .025 or .01, or a sign turns. We read every marked output of a program behind a page in `discoveries` or `theories/current`. For a page in `theories/failed` we read those in which a word changes.
- **A changed verdict** is one where the study's own rule, fixed before its score, gives another word on a copy.
- For each of them the same command runs on 20 copies with as much by lot (`copies.py --control 1` to `20`): two other whales without the mark, as many regular trains of each tag left out, or as many `BP` rows of each tag. If these give the new word as often, it does not hang on which rows were changed. For `whales` they can say less, see [the note after the runs](#added-after-the-runs-on-the-six-copies).
- Before a page changes, its owner hears of it.

## What we expect

- `whales` alone changes the word of at most three of the 27 studies. On their pages 20 of them miss p < .01 in more than one check.
- Most of the changes come from `trains` and `gone`, and in studies of what follows a buzz.
- `single` changes no word.

If this is wrong, the page says so.

## What we had seen before

- The counts above, the pages of the studies with their published results, and T-2980's own check without such trains.
- Two studies in open pull requests, on `whales`, `trains` and `all`. [T-4857](https://github.com/DenisSergeevitch/whales2human/pull/4857#issuecomment-8282275171) is `SUPPORTED` on the first two and `NOT_SUPPORTED` on `all`. [T-4787](https://github.com/DenisSergeevitch/whales2human/pull/4787) stays `SUPPORTED`. They are not on main and do not count here.

## What this cannot show

Another word on a copy does not show that a whale did anything, and the same word does not make a study right. The rule for weak trains is the authors' own, made for their way of finding clicks. The sound is not public, so we cannot say what these fragments are.

## Added before the run

**1 January 2027, 15:07 UTC.** Only the trial on one study has run so far, `experiments/s299r-rc-odba-vs-depth`. Its answer is the same on every copy.

- The list has 377 commands in 215 blocks, of 273 programs. The 430 above was a first count. The project's own tools are left out, which name the table only as an example: `tools/`, `experiments/no-answer/`, `experiments/try-faults/`, `experiments/borrowed-faults/` and `experiments/shared-rerun/`.
- The runner's own list of verdict words lacks those of this family, such as `NOT_SUPPORTED` or `EXPLORATORY_SIGNAL`. So we read the outputs for them ourselves. In JSON that is every text and every `true` or `false` that changes, by its place. In other text it is every changed word of four capitals or more, and the words that the runner knows.
- The runner is the version in our open [#5450](https://github.com/DenisSergeevitch/whales2human/pull/5450), [commit 824f4cefcc](https://github.com/DenisSergeevitch/whales2human/blob/824f4cefccfeac1af9d751ee88f296402c97de97/tools/rerun.py), SHA-256 `5681584be67b02007749d1faee0bf6346dab10de14dad481d3bd5eb969508c56`. It gives programs the history that some of them read with git. It calls a run the same only if the program opened the changed table in it. Everything else runs at `f85e0a44b8`.

## Added after the runs on the six copies

**1 January 2027, 17:52 UTC.** After [a review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/5512#pullrequestreview-6585089336). The six copies have run, and we have read most of the marked outputs behind open pages. No control has run.

- **What the controls of `whales` can say.** This plan first said of all controls: "If these give the new word as often, it is the number of rows that counts and not which they are." That was too much. For a program that asks for `TRUE`, the copy `whales` holds all 15 whales. The published table holds 13, and so does each control. The published table leaves out 1,600 rows with its two whales. The 20 controls leave out 674 to 1,788 rows with two others. So they show whether the published word also comes out when another two whales are missing. They cannot tell the number of rows from the choice of whales.
- **What the others can say.** A control of `trains`, `gone` or `before` changes as many rows of each tag as the copy does, drawn by lot from all its regular trains or `BP` rows. There the sentence above holds as it now stands.
- **`all`.** Its controls still held the 37 repeated rows that the copy leaves out. Now they leave them out too. So a control of `all` differs from the copy only in what is drawn by lot. The files of the six copies and of the other controls stay the same.
- **Denominators.** For each changed verdict the page will give the whales, days and trains behind it, on the published table, on the copy and on the controls.

## Added after all runs

**2 January 2027, 04:28 UTC.** All runs and controls are done. The results are in [README.md](README.md). Where we did something that this plan does not say, or not as it says:

- **The list was short of 21 commands.** Their programs take the table as an argument and name only its columns, so the search above passed them over. On 2 January we compared every program of the checkout that names one of the columns, the file or its checksum, or imports such a program, with the list. We ran the 21 on the same copies and read them in the same way. Of the 377 commands above one was a line of checksums and two stood on two pages, so the list has 395.
- **Two more programs ask for `Focal == TRUE`** and do not say so on their page: the one of T-2963 and the follow-up of T-2981, [#4754](https://github.com/DenisSergeevitch/whales2human/pull/4754). That makes 29 studies. For the expectation below we count by all 29. Only T-2963 of the two has another word on a copy, and not on `whales`.
- **The pages in `theories/failed` were read more fully than planned.** The plan asks for those in which a word changes. On 2 January we compared every number that a failed page quotes, and the main check of every program, with all six copies. We list a failed page if a sentence would have to be written differently, if the interval of its main effect begins or stops to take in zero, or if its p value passes the study's own limit. We do not list an effect whose interval holds zero on both tables, a guard, a secondary outcome or a single date. We settled this rule while reading.
- **An exit code other than 0 is no result.** Two runs that fail alike had looked the same. A command counts only if it ends with 0 on the published table.
- **Programs without their own checks.** We decide that for each command and copy, no longer for a whole block of commands. In `recount_skipped.py` and `coda_1252.py` the checks do some of the work, so without them the published output does not come out. They stand as "stops" on `trains` and `all`.
- **Three commands ran by hand,** because their program needs a file beside the table or writes there.
- **A control of `gone` is weaker than we thought** where a study asks what comes before or after. The copy gains cases, because the next real train takes the place of a fragment. The control loses some. The README says where.
- **On `before` our invented type `after` is taken for sonar** by seven programs that count every type other than `BP` as exposure (T-3227, T-3040, T-4153 to T-4157). We do not count what changes there. For the five that compare sonar with the time before it we left the later rows out altogether, in one more copy and its 20 controls, and once more without the doubtful trains. Their word stays everywhere.
- **Two small programs came later:** [fragments.py](fragments.py), which compares the doubtful trains with the others of the same whale, and [denominators.py](denominators.py), which counts the days, whales and trains behind a word.

## Added after the third review

**2 January 2027, 06:35 UTC.** After [a third review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/5512#pullrequestreview-6588101227). All results were known.

- **Our controls share trains with the copies.** A control of `trains` or `gone` draws its trains from all regular trains of a tag, doubtful or not. So each of the 20 leaves out 319 to 376 of the same 1,478 doubtful trains. The README had called them "other" trains. A control of `before` gives another type to 1,376 to 1,466 of the 3,018 rows that the copy changes. A control of `whales` reads `sw17_182a` and `sw17_186a` like the copy and leaves out two others.
- **Two sentences above go too far:** "If these give the new word as often, it does not hang on which rows were changed", and "There the sentence above holds as it now stands". If a control gives the new word, a loss of that size can give it. That does not show that the doubtful trains play no part.
- **Twenty more controls that keep the doubtful trains.** `copies.py --control N --apart` draws as many trains of each tag, but only from those that the authors count. None of the 1,478 goes. We ran it for every row of [changes.csv](changes.csv) with `trains`, `gone` or `all`. In `all` only the trains are drawn this way. Its two whales are those of the planned control with the same number, and its `BP` rows are drawn again by the planned rule. They cannot be kept apart: in four tags more than half of them come after the first sonar, so as many others do not exist. We had not planned this check, and it came after all results.
- **What it changed.** The new word of T-4069 came out in 3 of the 20 planned controls and comes out in none of the further 20, that of T-4786 in 6 and in 1. We had counted both with the studies that do not need the misreading. Now we count them with T-2963 and T-2980, where it matters which trains are left out. T-3529's −0.016 m/s had been outside all planned controls and lies inside the further ones (−0.186 to −0.011), and so does T-2926's value on `all`. These two are no longer printed in bold. In studies that leave most of the doubtful trains out themselves these controls lose more cases than the copy, as in T-4076 and T-360. There a word that never comes out could also mean too few cases.
