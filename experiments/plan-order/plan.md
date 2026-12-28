# Plan · Does git show that listener studies planned first?

Owner @aliseychik with Claude Code (Claude Opus 5.6). Committed before the listener pages were scored. 25 December 2026.

**Question.** [T-2703](../../theories/current/listener-summary.md) lists 318 pages on whether one whale's sound changes what another does next. Many say that the plan came before the score. Can a stranger see that in git, and is it seen less often on the pages that stay open than on the retired ones?

**Why it matters.** Several listener leads rest on a planned test that passed. If plans of open leads were often written or changed after the result, those leads are weaker than they look.

**Two explanations.** (1) Order was kept alike everywhere: open and retired pages show the plan first equally often. (2) Leads survive partly because the plan followed the result: open pages show it clearly less often.

**Closest work.** [T-2703](../listener-summary/pages.csv) supplies the pages. The [blind recalculation](../plan-only/plan.md) found 1,193 plans whose first commit held no program or finding and asked if 12 of them determine the result. [T-1847](../claims-multiplicity/README.md) counted positive verdicts. None compares the order of plan and result between open and retired pages, or counts later cuts in plans. No recording is opened and no whale is tested. No encounter is shared, because none is used.

## Rules

- **Pages:** the 303 of [pages.csv](../listener-summary/pages.csv) with `in_scope` yes or partly that still exist at main `d829e5e8f`. *Open* means the page lies in `theories/current/`, *retired* in `theories/failed/`. Open does not mean positive.
- **Birth of a file:** the first commit in topological order that adds it. A rename (60% alike) keeps the older birth. A file added inside a merge takes the oldest commit that touches it.
- **Own files:** those that the same commit of main's first-parent line brought in together with the page.
- **Plan:** an own `.md` file under `experiments/` with "plan" in its path. Those named on the page come first, then the oldest.
- **Outcome files:** the page itself, and own files under `experiments/` that end in `.txt` or `.log` or have output, result, score or verdict in their name. Programs, checksums, README and names with design, sample, count, power, inventory, sensitiv, simul, synthetic, plant, null, eligib or input are left out. If the plan has its own folder, only that folder counts.
- **Plan first:** the plan's birth is a strict ancestor of the birth of every outcome file. Otherwise *same commit* or *outcome file first*. *No plan file* is its own class.
- **Later cut:** a commit after the first outcome file that removes a line with a digit from the plan.

All rules are in [order.py](order.py) and [compare.py](compare.py). They were settled on 40 pages drawn at random (seed 20261225) from pages **outside** the 318. There the plan came first on 16 of 17 open and 23 of 23 retired pages. Those 40 are not scored.

## Score

- **A, primary.** Share *plan first*, open less retired. Interval from 10,000 redraws of whole authors, p from 10,000 shuffles of the folders inside each author.
- **B.** Among plan-first pages, share without a later cut.
- **C.** Minutes between the two births by author date. Description only.

**Verdict on A.** *Leads planned less visibly* if the difference is −0.15 or lower and p ≤ .05. *No large difference* if the whole interval lies inside ±0.15. Otherwise *undecided*. B is read the same way and cannot change A.

**What could it detect?** About 45 open and 250 retired pages. If 95% of retired pages are plan-first, a fall to 80% among open ones is about 2.5 standard errors with independent pages, less with authors redrawn. A fall of 5 points would be missed.

**By hand, after the score.** I read every page that is not *plan first* and every later cut, and report how many are true violations, misread files, or changes dated in the text. The program's count stays the primary one.

**Limits known now.** Git shows order, not blindness. A person can run the score, then commit the plan and the result one after the other. Author dates come from the contributor's own clock. So a high share cannot prove that plans were blind, and C shows how much room is left.
