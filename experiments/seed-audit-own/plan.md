# T-2702 follow-up: do verdicts of our own later studies hang on the random numbers? The plan

2 January 2027, written before any program was run for this question. Owner @lebedevilya, with an AI agent.

[T-2702](../seed-audit/README.md) by @Danikanik asked this for every published command on main at `bc7f460bc`. Most of our studies came later. [#5526](https://github.com/DenisSergeevitch/whales2human/pull/5526) then showed that our [T-3544](../../theories/failed/rhythm-ratio-quantization.md) depends on 199 shuffles (p .060 published, .045 to .049 with 9,999).

## Which studies

Counted on the main branch at the commit this plan is committed on.

1. Take every `.py` file under `experiments/` that a commit with git author "Ilya Lebedev" added first (`git log --author="Ilya Lebedev" --diff-filter=A --name-only`).
2. A **study** is the first folder below `experiments/` that holds such a file. A file directly in `experiments/` is its own study.
3. Keep a study if one of these files calls a random generator (`random` or `numpy.random`), in its own text or in a program that the main program loads. Files that only write report text do not count.
4. Leave out a study for which T-2702 already compared runs: [commands.csv](../seed-audit/commands.csv) has a row of its programs with a result other than `too slow`, `error`, `input missing` or `no seed set`. A study that was on main then but was not compared stays in.
5. Leave out a study without a verdict of its own: a measuring tool, or a rerun of other studies' programs on changed tables, where draws only shape controls.

The main program is `score.py`, or `copies.py` where there is no `score.py`. Every study left out is named on the result page with the step.

## What decides a verdict

The word is the verdict of the study's plan, as its current page gives it. Where a page later withdrew or qualified the word, we still test the word that the program returns and say what the page says now.

A **deciding number** is a number that (a) comes from random draws and (b) is compared with a limit by the verdict rule of the plan. For each study we list in `numbers.csv`, with the limit:

* at most three such numbers, those first that could turn the word if they alone crossed their limit, then those with the smallest distance to the limit in units of the window below;
* if no random condition could turn the word alone (a fixed number already settles it), the one random number of the rule with the smallest such distance, marked `cannot turn the word`;
* if the rule has no random condition, none, marked `no draw in the rule`. Such a study is counted and not run further.

Other numbers are ignored. `numbers.csv` is filled from the run with the published seeds and from the pages, and is committed **before any run with other seeds**. The word that the program prints is also recorded for every run, so a change that needs two numbers at once is still seen.

## Runs

[seeded.py](../seed-audit/seeded.py) of T-2702 is run from where it stands. `K = 0` keeps the published seeds; any other `K` changes every seed of `random` and `numpy.random` from outside. No program of a study is edited. Each run gets its own copy of the repository outside the checkout, so no published result file is overwritten. Python 3.12 or later with numpy 2.6.0 and scipy 1.18.1. Two runs at a time, one thread each. **A run that takes more than 600 s is stopped.**

* **Stage 1:** `K = 0, 1, 2`. `K = 0` must give the published deciding numbers to the digits of the page or of the committed result file. A study that does not is marked `not reproduced` and gets no verdict from us. A study whose run stops or fails is marked `not run` with the reason. A study whose `K = 0` run passes but whose later run is too slow is judged on the runs it has, and this is said.
* **Stage 2:** 24 more sets, `K = 3 to 26`, for a study where in stage 1 the word differs, or a deciding number lies on the other side of its limit, or a deciding number that can turn the word lies within its window of the limit:
  * a p from `N` shuffles against limit `L`: window `3·sqrt(L(1−L)/N)` (about three Monte Carlo standard errors);
  * an end of a 95% interval from `B` draws against a limit: window `2·w/sqrt(B)`, `w` the published width of that interval (the same three errors for a normal shape);
  * a count out of `n` random worlds or runs against limit `c`: window `3·sqrt(n·q(1−q))`, `q = c/n`;
  * any other number from `B` draws against limit `L`: window `3·|L|/sqrt(2B)`.
* **Stage 3:** a study whose word or deciding number takes the other side in at least one of the 26 other sets (2 + 24) gets many more draws: every count of draws behind a deciding number is raised to at least 9,999 (and never lowered), by changing that constant in a scratch copy of the program. The published seeds are used. If a run then takes over 600 s, stage 3 allows it 3,600 s; a study that still does not finish is marked `stage 3 not run`.

## Reading

For each study that was run:

* **holds:** in every run the word is the published one and every deciding number is on its published side.
* **number on its limit:** a deciding number changes sides in some set, the word never does.
* **word hangs on the draw:** the word differs in at least one set. **On the wrong side** if more than half of the other sets differ.

A study that is not sent to stage 2 has only three sets behind `holds`, and the page says so. A study's page gets a dated note **only if its word with many more draws is another word** than it gives now. The old number stays. Nothing else on the page is changed.

**The answer** is the number of studies in each class, of those run. "Our verdicts hang on the random numbers" fails if no word changes in any set.

## What was seen before, and rivals

Exploratory. We wrote these studies and read their published numbers and pages again before this plan. We know the result of #5526 for T-3544, which is in the list and is not new evidence. No study in the list was run with other seeds by us for this question. Some pages report their own checks with other seeds or more shuffles; those are not used to choose.

The strongest rival to a reassuring count: many words may be settled by a number that no draw can move, such as a sign or a count of dates. Then "holds" says nothing about the random parts. So the page gives how many studies have a deciding number that could turn the word at all.

## What it cannot show

A word that survives new seeds is not thereby right. Nothing here checks data, plans, clocks or code. Draws made by other means than `random` and `numpy.random` are not changed. Only our studies are covered. This says nothing new about whales.

## Note of 2 January 2027, after the run with the published seeds and before any other seed

* **One more program.** The current word of [T-4567](../../theories/current/ipi-anatomical-invariance.md) comes from `ipi-anatomical-invariance/repaired.py`, not from `score.py`. It is run too, as a second entry of that study. The study gets the weaker class of the two.
* **Which numbers are listed.** Those that can turn the word alone (up to three), then those within their window that cannot. If none of either kind exists, the one nearest its limit.
* **A number compared with zero** that is neither a p nor an end of an interval has no window by the formula. None is listed.
* **A count** of groups or cells that depends on draws is treated by the count rule, with `n` the number of groups or cells.
* **Word not printed.** Where a program prints no verdict word (`weber-all-clans`), only the numbers are compared. For `tempo-decades-confounds` the word is the sign of the two slopes of the rule.
* **Inputs we do not have.** `S01/sperm-whale-dialogues.csv` is not on this machine and nothing may be downloaded. Programs that stop without it are `not run`. `match-response-latency` starts without it but then builds other null worlds: its counts at `K = 0` are not the published ones, so it is `not run` too.
* **Stage 1 so far.** Only `K = 0` has been run.

## Note of 2 January 2027, the twelve studies that lacked the dialogues table

Their deciding numbers were committed after their published runs and before any other seed set of theirs. `tempo-agreement-scale` prints no verdict word, so only its numbers are compared. `paired-starts-copies` rules by an exact Fisher test and has `no draw in the rule`.

* **What changed.** `S01/sperm-whale-dialogues.csv` (SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`) came to this machine after the results of stages 1 and 2 for the other studies, and part of stage 3, had been seen.
* **Which studies are added.** The twelve that the note above calls `not run` for a missing input. They are chosen only by whether the input is there. No other input was missing.
* **Rules.** The same as for all others: the published seeds first, the deciding numbers committed before any other seed, the same seed sets, windows and time limit. One run at a time while another stage is going.
* **Null worlds.** A program that needs the worlds of `tools/no_answer.py` builds them itself in its own work folder, under the seed set of the run.
* **One program does not build them.** `partner-click-count-convergence` reads 20 `turned` and 20 `family` worlds that its plan builds beforehand. `run.py` builds them with `tools/no_answer.py` under the same seed set. Added after it had stopped for lack of them, before it gave any number. `paired-starts-copies` stopped because the copy lacked two tracked files beside the study folders. The copy now has them.
