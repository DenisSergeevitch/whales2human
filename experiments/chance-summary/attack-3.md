# Attack 3 on `theories/current/chance-summary.md`, the update of 27 December 2026

*A record of the second reading of the update for [T-2805](../../theories/current/chance-summary.md), written by an agent (Claude Fable 5.2) on 27 December 2026 and kept as it was. Line numbers and quoted phrases are those of the draft that was read: the working copy on the branch of the update, after its merge of `main` at `b33d2fa30`, with changes in the page, `pages.csv`, `count.txt` and `lookup.txt` that were not yet committed. The agent had no notes of the readers or of the writer. When the report was put in this folder, nine links inside quoted and suggested phrases were rewritten to lead from here and not from the page. No other character was changed.*

Method: the whole page was read first, then the diff against `main`. For every added or rewritten sentence each linked file was opened and read from the first line to the last: `more-than-luck.md`, `dive-trend.md`, `dive-memory.md`, `companion-stop.md`, `experiments/companion-stop/review.md`, `coherent-floor-delay.md`, `floor-holding.md`, `grunt-yardstick.md`, `bryde-wait.md`, `arrival-budget.md`, `paired-travel.md`, `experiments/interval-width/README.md`, `shared-pace.md`, `wearer-heard-type.md`, `one-scale.md`, `reply-power.md`, `went-quiet.md`, `planted-answer.md`, `which-no.md`, `nobody-came.md`, `six-in-mixtures.md`, `tools/guide-numbers.md`, and `plan.md`, `count.py`, `count.txt`, `select.py`, `lookup.txt` and `pages.csv` of `experiments/chance-summary/`. Where a page sends the reader to a file for the number, that file was opened too: `experiments/hunt-design/README.md` and `experiments/hunt-reference/README.md` (both in full), and the lines that hold the number in `dive-trend/calibration.txt`, `dive-trend/plan.md`, `grunt-yardstick/review_trap.txt`, `interval-width/fresh.txt`, `more-than-luck/output.txt`, `arrival-budget/result.txt`, `one-scale/without_420.txt`, `bryde-wait/after.txt` and `six-in-mixtures/README.md`. `select.py`, `count.py` and `tools/check_guide_numbers.py` were rerun read-only. Earlier versions of pages were read with `git show` and `git log`. To test one sentence, the files of `main` at `b33d2fa30` were written to a folder outside the repository and the lookup was run there on the page as it stood before the update. Nothing in the repository was changed by this reading. While it ran, the writer changed the entry of this study in `experiments/README.md`. That entry is not part of the diff and was not attacked.

**Overall:** no number in the new rows is copied wrongly from its page, and the two corrected rows that rest on changed pages (T-1229, T-1443) carry the current numbers. The faults are of three kinds. First, "How this page was made" says four things about itself that its own files contradict: the lookup did not pass all three stale rows, the third "stale" row was never out of date, rows come from seven outside pages and not nine, and thirteen of the new pages are linked and not eleven. Second, three rewritten cells say more or less than their page: T-1229 ("not measured", which a file linked from the page has measured since), T-1443 ("only if" at each call, where the page also names short runs) and T-2855 (a rate from another kind of test set beside the damage of T-1376). Third, most new passages drop the one caveat their page puts first. The page also grew long: the paragraph under "Could the test have seen it?" is now seventeen sentences, and the cell "A response known to exist" holds three cases.

Counts: WRONG 5 · OVERSTATED 4 · UNCLEAR 3 · OK-BUT 11 (23 findings).

Also verified: `select.py` gives 390 pages (367 by the opening, 23 by a link) on the files of `b33d2fa30` and 389 (366 and 23) on those of `b1c0f9690`. `count.py` prints `count.txt` as it stands. The lookup with `--all --chance` prints `lookup.txt` as it stands, apart from the three comment lines. The 269 rows of the first reading in `pages.csv` are the same, field by field, as at the merge of the page (`b3c706c76`). Of the 85 files that the page on `main` linked before the update, 26 differ between `b3c706c76` and `b33d2fa30`.

---

## Findings

### 1. WRONG · line 98 · "At the update it passed all three rows that were out of date."

It passed two and flagged the third. The lookup was run on the page as it stood on `main` at `b33d2fa30`, before the update, with the files of that commit. Its output:

> 286 numbers on 47 lines with a linked file: 285 found, 0 found rounded, 1 not found
> line 78: 54 not on discoveries/six-in-mixtures.md (but on tools/null-bench.md, linked on line 7; ...)

So the 0.3, 7.5% and 4% of T-1229 and the sentence on T-1443 passed, and "54 clips" was the one number the tool reported. The present `lookup.txt` says the same of the quoted 54 on line 93: "54 not on discoveries/six-in-mixtures.md".

This matters for what the bullet teaches. The sentence before it says that the lookup cannot show that a number is current. That holds for two of the three rows. The third is a case where the lookup did its work and would have caught the number before a reader did.

Suggested: "At the update it passed two of the three rows that were corrected, T-1229 and T-1443. The third it reported: 54 does not stand on the page of the mixtures."

### 2. WRONG · line 92 · "Three rows were wrong by then and are corrected" under "**Rows that were out of date.**"

Two rows were out of date. The third was not, and the reason given is not the reason.

- T-1229: at the merge of the guide (`b3c706c76`) the page read "the test still showed 0.3 minutes" and "7.5% of 2,000 such worlds. It passed all four steps in 4% of them". It now reads 0.5, 11.8% and 8.5%. Out of date, as said.
- T-1443: at the merge the page read "A direct limit now supports it". The section "When the decision lasts" came later. Out of date, as said.
- The mixtures: `discoveries/six-in-mixtures.md` has one commit (`376c210aab`, 26 December). The same commit added the passage with "54 clips combined in pairs" to the guide, and both are by the owner of the study. The page has read "Giving each of the 36 clips equal weight" and "Seventeen of 18 pairs" since that commit. It never changed. The file counts among the "26 had changed since its merge" only because it did not exist at the merge.

So "54" was not a number that a correction overtook. It is the size of the whole study: `experiments/six-in-mixtures/README.md` says "There are 27 pairs in 54 recording weeks". The owner named his study by all its clips, and the sentence then spoke of a result that 36 of them gave. The new number is right for the scatter: the retrospective table and "Seventeen of 18 pairs exceeded the uniform expectation" belong to the three sites. The earlier number is given rightly.

Two smaller points on line 93. "had no such scatter" is right for the scatter of the observed losses, but the fourth site has a near relative that points the same way: under "Could we predict the losses on another recorder?" the rule "Overall mark survival raised to the sixth power" predicts 35.03% intact where 50.72% were. And the passage was changed in the owner's own description of his study. The page says so openly ("with one number changed"). It does not say that @raphaelorlev was told.

Suggested, line 92: "Two rows were out of date and are corrected. [...] A third number was wrong from the day it was written, see the next point." Line 93: "'54 clips combined in pairs' now reads 36. The study has 54 clips in 27 pairs. [The page](../../discoveries/six-in-mixtures.md) scattered the observed losses on the 36 clips of its first three sites, in 18 pairs. At the fourth site, 18 clips, it tested a forecast."

### 3. WRONG · line 94 · "and from nine study pages outside it"

Rows come from seven. `count.txt` lists ten linked files outside the table. One is the lookup tool. Of the other nine, `injected-response.md` and `human-control.md` are linked on lines 94 and 95 only, where the page names them as pages that the rule misses. No row cites them. The merged page had this right: "from two pages outside the list that the second reading added". The plan agrees: "The attack named four pages on the question that the rule had not listed. Two of them are now cited on the page."

Outside pages with a row: `alike-control.md` (line 59), `date-weights.md` (line 73), `six-in-mixtures.md` (83), `opener-stability.md` (22), `pace-coverage.md` (67), `went-quiet.md` (58), `coherent-floor-delay.md` (21). That is two, three and two.

The 73 is sound: every one of the 73 table pages has a link above line 90.

Suggested: "Rows from 73 pages of the table, chosen as the clearest cases of a fault, and from seven study pages outside it ([counts](../../experiments/chance-summary/count.txt)). Of the seven, the second reading of 25 December added two, other authors cite three, and two were reached at the update through a note on a linked page [...]. Two more outside pages are only named below, as pages the rule misses."

### 4. WRONG · line 91 · "Eleven of them are cited now, and the writing agent read each of those in full as well."

`pages.csv` marks thirteen of the 124 new pages as `on_the_guide`. `count.txt` agrees: 73 table pages are linked where the merged page had 60, and the 60 are unchanged. The update added eleven: `more-than-luck`, `dive-trend`, `grunt-yardstick`, `bryde-wait`, `arrival-budget`, `paired-travel`, `shared-pace`, `one-scale`, `planted-answer`, `which-no`, `nobody-came`. The other two, `theories/failed/choice-information.md` (reader 6) and `theories/failed/weaker-arrivals.md` (reader 8), are cited in passages by other authors.

As written, a reader takes "eleven" for all new pages on the guide, and "read each of those in full as well" for all of them. Whether the writing agent read the two others in full is not said.

Suggested: "Thirteen of them are linked now: eleven that this update added, each read in full by the writing agent as well, and two that other authors cite in their passages."

### 5. UNCLEAR · line 91 · "the same rule listed 390 pages on `main` at `b33d2fa30` [...] The 124 new pages [...] marked 32 as mainly about method, 67 as partly and 25 as not ([note in the plan](../../experiments/chance-summary/plan.md#update-of-27-december-2026))"

The numbers are right by `count.txt` and by a rerun of the rule. The link given for them says something else. The note in the plan reads: "the rule listed 389 pages on `main` at `b1c0f9690`, 366 by the opening and 23 by a link", "The 123 listed pages that were not in the table were split into three lists of 41" and "Three agents, readers 6 to 8". It has no 390, no 124, no ninth reader, no `b33d2fa30` and no marks at all. Both counts are true for their commit (389 at `b1c0f9690`, 390 at `b33d2fa30`). The 124th page is `theories/failed/pulse-turn.md`, reader 9, marked no.

The page's own lookup reports this: "line 91: 390 not on experiments/chance-summary/plan.md", and the same for 124, 32 and 67. The plan says of the lookup: "Each number it does not find is explained or removed." These four are neither.

Suggested: add a dated note to the plan ("after the readers reported, `main` moved to `b33d2fa30`; the rule then listed one page more, which the writing agent read as reader 9"), and on the page link the marks to `count.txt`, which holds them.

### 6. WRONG · line 17 · "The false alarms of that were not measured."

"That" is now the comparison the page asks for, with the added clause "and to compare whole schedules that fit between its fixed starts". For this comparison a file that the page links has measured them.

`companion-stop.md`, "What would settle it": "With its starts held fixed, compare whole schedules that fit. [...] With [schedules that fit](../../experiments/hunt-design/README.md), the rule set before the runs recommends no count of usable dates for a 2.6-minute shift."

`experiments/hunt-design/README.md` (by @GusevV1987, 25 December) tests exactly this: "The proposed test on **hunt durations** compares 12 stops with the same listener's other hunts. Here we give that second statistic a physically spaced schedule comparison of its own." Under "What the test could detect" its table has a column "No change": 4.8%, 4.6%, 4.9% and 4.9%. Under "What changes the decision": "Null detection rates spanned 4.3–5.9%."

The same files also show why the first half of the proposal alone is not safe, which the cell does not say. `experiments/hunt-reference/README.md`: "the listener's hunts looked 9.07 minutes shorter than its other eligible hunts. Of that difference, 8.60 minutes came from comparisons with durations that could not fit before the listener's next start". In its built example without a response, the same-age comparison passes in "65,536 / 65,536" samples and with fitted schedules in "2,304 / 65,536 (3.52%)". It adds: "It gives no false-alarm rate for real field recordings."

What is still not measured: a world where the starts move. `hunt-design`: "The number of dates was not recalculated for moving starts."

Suggested: "The page proposes to score each listener against its own other dives at the same minute, and to compare only whole schedules that fit between its fixed starts. Without that fit, 8.6 of 9.1 minutes on one date came from dives that could not have happened ([check](../../experiments/hunt-reference/README.md)). With it, a design check on the seven old dates said yes in 4.3 to 5.9% of samples without a change ([T-1229 design](../../experiments/hunt-design/README.md)). Starts that move with the stop were not tried."

### 7. OVERSTATED · line 49 · "supports the sentence only if the whale decides afresh at each call"

The page does not say "only". `wearer-heard-type.md`, "When the decision lasts", table "One decision for":

> Each return | 0.288% | Yes
> Each run on a tag, split at gaps over 20 s between returns | 0.878% | Yes
> Each run, split at gaps over 60 s | 1.309% | Yes
> Each tag | 26.804% | No
> Each group of tags linked by wearer or date | 36.159% | No

"What this does not show": "The 30% exclusion applies to independent decisions and the tested short runs." A correlation of .10 between decisions still gave 2.67%. So the sentence is excluded for a decision that lasts a run of calls as well, and fails where it lasts a tag or longer.

0.288% and 26.804% are copied rightly, and "Say in the plan which decisions can be shared" is the page's own advice. Two things to add: the 0.288% is by the planned shuffle, and by the second one of #2709 "the exact independent result is 5.076%, just over the line". And the section is by @weals-theater (#2875), not by the owner of T-1443. The row on line 92 ("its page now says for which decisions") is right.

Suggested: "A direct limit, made later, supports the sentence if the whale decides afresh at each call or once for each short run of calls: at a copy rate of 30% the chance of so little excess as observed is 0.288%, and 0.878% and 1.309% for runs. With one decision for each tag it is 26.804%, and 30% is not excluded ([T-1443, a section by @weals-theater](../../theories/failed/wearer-heard-type.md#when-the-decision-lasts))."

### 8. OVERSTATED · line 16 · "The page calls the damage small ([T-1376](../../theories/current/dive-memory.md)). Where depths drift through the record it is not small"

"It" is the damage of T-1376. That damage is a rate of false links between two whales: `dive-memory.md`, "It makes false links a little more common. We paired whales tagged on different dates, which never heard each other, ten pairs to a made-up study", and the table "Share of 4,000 studies that find a link at p ≤ .05".

The 484 of 500 is another kind of rate. `dive-trend.md` tests one whale's own series: "A is the mean product of adjacent standardized depth ranks." It says what the free shuffle asks: "Free shuffling asks whether order matters at all." In a panel with a trend the order does matter, so a free shuffle that rejects has answered its own question rightly. It is a false alarm only for the claim that the last dive adds something beyond the trend. No pair of whales is in these panels, and the page ends: "There is no listening, memory or translation claim here."

The sentence also leaves out what the panels are. `experiments/dive-trend/plan.md`: "500 synthetic panels of twelve independent length-eight series per world, [...] same nominal cutoff", which is .05/3, and "trend-only probabilities proportional to exp(8 × Spearman correlation with index)". The strength of the trend is the author's choice. And "no link between neighbours" will be read as neighbouring whales. The page means neighbouring dives of one whale ("a rank trend without local interaction").

The numbers 484 and 2 are right.

T-1376 itself names the case that would fit this place: "[#1369] found that a shared drift in depth passes a companion test in 67% of its trials. That is the larger danger". That page was not opened here.

Suggested: "A free shuffle also cannot tell a slow drift from a memory of the last dive. In 500 simulated panels with a trend through the record, of a strength the author chose, and nothing passed from one dive to the next, it rejected in 484. Orders that keep the slope did so in 2 ([T-2855](../../theories/current/dive-trend.md))."

### 9. OK-BUT · line 16 · "That test still fired in 500 and 334 of 500 panels with a bend or a step and no link."

Right: "On a central bend, a step, or repeated copies, it fired **500, 334 and 83** times." Three things the page says next are missing.

- It mended this, after the score: "After the synthetic failures we preserved the middle bend and step too. Alarms fell to 5 and 8 with 479 plants retained."
- The repair costs power: "For rows longer than ten we also hold local composition and slopes fixed. This can discard real persistence." "Against Gaussian AR(1) at .6 the fixed-slope test detected only 332."
- The page's own limit: "It cannot protect a study against arbitrary habitat changes or false independence."

Suggested: "For a trend, compare with orders that keep its slope. That test still fired in 500 and 334 of 500 panels with a bend or a step and nothing else. With the bend and the step kept too, a repair made after the score, it fired in 5 and 8. Orders that keep so much can hide a real memory."

### 10. OVERSTATED · line 30 · "Proposed there: compare with the seconds before the sound arrives."

In a row about calls lost after the cue, this reads as the cure. The page says that it is not one. `bryde-wait.md`, "The fault our plan missed": "Suppose a call is often lost when it follows another whale's call by up to 90 s. Recorders near each whale catch that whale's own call first when both call almost together. So calls would vanish after the arrival and not before, just as here." And: "**So the planned test alone cannot tell waiting from lost calls.**"

The comparison was not only proposed, it was a planned row of that test ("Neither whale can have heard the other's latest call | 95 | 68.0 | 1.40"), and the loss passed it. What the page asks for against lost calls stands under "What would settle it": "The sound of a few of these hours", "The list of the 118 tracks" and "Another place with another finder."

The sentence the cell copies is under "What follows for sperm whales": "the seconds *before* the sound arrives are the best comparison. Both whales are the same, the hour is the same, only the hearing is missing." That is advice against a shared hour or a shared clock. It also says: "for codas within a group this is hard."

Suggested: "Ask first whether a call or an outcome can be lost because of the cue. The seconds before the sound arrives do not settle it: a loss after the other whale's call empties the same seconds as a wait. The page asks for the sound itself, or another place with another finder."

### 11. OK-BUT · line 30 · "In a simulated design with equal dive chances [...] 1,145 of 4,096 panels of 512 simulated days, against 89 with even loss. The loss rates are assumptions ([T-3695](../../theories/current/arrival-budget.md))."

All numbers stand: "The selective null loses 60% of departures on the call side and 25% on the quiet side, with identical underlying dive probabilities", and the row "Original clock, one channel | 1,927 | 89 | 1,145". "These losses and the 10% wrong-caller rate are stress assumptions."

Caveats:

- "even loss" is not no loss: "The base case loses 25% of departures and 5% of stays in either arm."
- 1,145 is the lowest of six designs. The others give 1,439 to 2,251. And more days make it worse: "At 2,048 days both upgrades detected half risk about 93% of the time but also passed about 71% of selective nulls."
- The row now holds two cases for one point. The Bryde's whales are the clear one: a planned rule, 2.5% before and 50 of 50 after. T-3695 is a simulation with assumed rates. If one must go, it is this one. If it stays, one clause would do.
- A measured case of the same loss stands on a page the guide already links. `boing-answer.md`, added 25 December: "In a list of Bryde's whale calls from the Panama Basin, made by another team with another finder, one call was usually missing when two whales called within 15 s of each other ([T-2785](../../theories/current/panama-quiet.md))." That page was not opened here.

Suggested: "A simulated design shows the same for outcomes: with follow-up lost for 60% of departures after a call and 25% after quiet, both assumed, a paired rule passed in 1,145 of 4,096 panels with no effect, against 89 with the same loss on both sides ([T-3695](../../theories/current/arrival-budget.md))."

### 12. OVERSTATED · line 80 · "No program leaned towards a loss."

The page says less. `nobody-came.md`, opening: "Averaged over 400 moved tables, the seven programs came out between 1.7% too few whales and 3.2% too many." Its table has means on the side of a loss for three programs (T-2752 +0.8%, T-2777 +1.3% and +0.9%, T-2672 +1.7% by years). Its own wording, under "How firm is 'mixed'?": "no reading finds a program that makes a sizeable *loss*."

One program is not cleared either way: "For the boats (T-2757) 'clean' clears nothing, because only a fault above 8.5 points would have been called one there", and its range "leaves out 0" in 12.2% of tables moved by a year, where 5% is right.

"8.3% of tables", "probably through the way its gales were moved", "mixed" and "Three of the seven" are right. The page adds: "'Mixed' stands on a thin edge."

Suggested: "The means lay between 1.7% too few whales and 3.2% too many, so no program made a sizeable loss by itself. One said 'more whales' in 8.3% of tables, probably through the way its gales were moved, and the planned verdict is 'mixed'. For one program 'clean' clears nothing, and three of the seven were not yet confirmed by a second count."

### 13. UNCLEAR · line 80 · "[a second bench](../../theories/failed/nobody-came.md)"

Two things.

- No ID and no owner. Every other study on the page is cited by its number. This one is T-2798 by @NikitaZhidkov, and the page gives the idea of a common bench to T-1674: "The idea of a common bench is that of [T-1674](../../tools/null-bench.md) by @yesetsissenov."
- The passage stands in a list of things to do before a score, and gives the reader nothing to do. It reports a result with three reservations. What the page offers for this place is its lesson: "moved arrivals must meet *exactly* the condition of the comparison times, and there must be few enough of them that the comparison times stay as they were", and the four steps under "For the next test of this kind". The page also shows that such a bench can lean by itself: with 588 real gales, "we added about 550 moved ones", and "the gale program leans by a point or two either way, depending on how the gales are moved."

Suggested: "For seven tests of whales heard less after something comes, a second bench moved the arrivals to dates when nobody came ([T-2798](../../theories/failed/nobody-came.md)). No program made a sizeable loss by itself. The bench leaned a little for one program: moved events must meet exactly the condition of the comparison times, and be few enough to leave those times as they were."

### 14. OK-BUT · line 7 · "A count over the journal found 12 of 69 planned listener tests with p within the limit of their plan, where luck gives 2.6. Only 5 of the 12 met their whole rule, and none of the 12 pages concludes that a whale reacted."

All four numbers stand on `more-than-luck.md`. The page asks for more when it is cited: "**If you cite 12 of 69, cite this with it.**" The sentence has the shared whales and the shuffle. Missing:

- The count covers only tests that print a chance value. "Limits": "That is 454 of 2,646 dated rows. [...] If chance values are printed more often when they are small, the count is too high."
- It is not safe against its owner's own rows. "Trying to break it": "**Vote 1 is not safe.** Without our own rows its range takes in 0." (8 of 58, +10.1 in 100, −1.1 to +21.4.)
- "none of the 12 pages concludes that a whale reacted" drops two words and a status. The page: "Not one of the 12 pages concludes that a whale reacted to a sound" and "That none held up as hearing is our summary of 12 pages, not a result of the count."
- "met their whole rule" is one reader's reading of the journal: "'Whole rule met' is what the row in the journal says, as one reader took it. We did not judge the plans anew." Of the other seven, "4 did not, 3 are undecided".

The bold sentence above it, "Nobody has counted how many comparisons in the archive are unfair", still holds: T-2970 counts passes, not unfair comparisons.

Suggested: "A count over the journal found 12 of 69 planned listener tests that print a chance value with p within the limit of their plan, where luck gives 2.6. Without the owner's own tests the excess is no longer sure. By the journal 5 of the 12 met their whole rule, and by the owner's reading none of the 12 pages concludes that a whale reacted to a sound."

### 15. OK-BUT · line 29 · "A review found the trap after the score"

True for the line the row is about, and too wide as written. `grunt-yardstick.md`, "The trap": for giving way, "We had seen this in made-up baboons and took the vote from that line before the score." For the friendly act of the other: "**We missed this in the plan. The review found it.**" So the trap was known before the score. That it also bends the planned line was found in review.

70% and "0 to 0.5%" are right (`review_trap.txt`: "true link x1.0: SHOWN up 0%, SHOWN down 70%"). Two more points of scope:

- The early world is an assumption: "How early real friendly acts come is not known for chacmas".
- On the real table the rule did not say "shown". The planned verdict is "not shown" (+0.07%, −0.11 to +0.22). A reader may take the 70% for what happened.

Suggested: "[...] The 0 to 0.5% false alarms of its plan hold for a steady pace only. The plan knew the trap for another act. That it bends the planned one too, a review found after the score. How early real acts come is not known, and on the real table the rule said 'not shown'."

### 16. OK-BUT · line 47 · "Widened by the rule of an earlier audit [...] ([T-2969](../../experiments/interval-width/README.md), on [T-1978](../../discoveries/shared-pace.md))."

All eight numbers stand. Caveats:

- Credit. The finding in bold is not T-2969's. `interval-width/README.md`: "@cheack [showed](https://github.com/DenisSergeevitch/whales2human/pull/2716) for Blake Escarpment that such intervals miss the truth too often when a few days carry the weight", and "The rule is that of @cheack". On this page "an earlier audit" stands two lines under a table of three audits by another owner, and will be read as one of those.
- The first result is weaker, not gone. `interval-width/README.md`: "**So the ways disagree by a hair about 0 and agree on the rest: both results are weak, and neither is gone.**" `shared-pace.md`: "By two other ways the first still differs from 0 [...] but it is weak."
- Status. "A check of our own merged results, made after all scores." "By the same agent that made the results. Nobody else has checked this." "Days are taken as independent [...] Groups that stay for days make even the widened interval too narrow."
- The 81% is not from the two ranges quoted. In `fresh.txt` they have 85.9 to 91.2% and 88.9 to 92.9%. The 81.2% belongs to a Gulf of Mexico score on 12 days.

Suggested: "[...] Widened by the rule of @cheack's audit (#2716), 0.21 to 0.88 over 15 days became −0.01 to 1.02 [...]. By two other counts the first result still differs from 0, weakly. Made after all scores, by the agent of the results."

### 17. OK-BUT · line 54 · "With whole dates as the unit, 9 of 44 yes-or-no tests on calls would find odds of x3.91 in 80% of made-up studies with the dates they had, and 26 if every case stood by itself."

9, 26 and 1 of 44 stand on `one-scale.md`, and `reply-power.md` says the same in its note "Beside a count by dates". Caveats:

- The page's verdict is "undecided". Opening: "**Main question, undecided.** [...] With their real dates it is 9 of 44. Our rule also asked for 'below half' if every test had spread its cases evenly over its dates. There it is 22 of 44, exactly half".
- x3.91 has no meaning for a reader of the guide. It is "half as strong as in our geese", and the page warns: "**The geese are a generous yardstick.** There, the animal that calls is the one that then moves."
- The count is generous: "We took the best of four date tests for each, which is generous."
- "That count" points at the 16 of 20 for a link of .3. `reply-power.md` sets x3.91 beside its other reading: "about a doubling for each standard step of an evenly split cue", the one where "the recordings speak against it in 13 of 14".
- "The 44 tests share recordings: most use the same seven dates off Dominica. They are 44 questions, not 44 samples." "**No person has checked this page.**"

Suggested: "[...] With whole dates as the unit, 9 of 44 yes-or-no tests on calls would find a link half as strong as one known in geese (odds x3.91) in 80% of made-up studies with the dates they had, and 26 if every case stood by itself. The page's own rule stays undecided. [...]"

### 18. OK-BUT · line 58 · "four rules of this project answered "undecided" on a known loss [...] Three of them count a burst only if a whale clicked just before it, and 1 of 11 bursts counted."

Every number stands on `went-quiet.md`, and "one case, chosen because the loss was known to be huge" is the page's own limit. Caveats:

- "1 of 11" is only partly the missing whales. The page corrected this: "Part of that is the missing whales, part is the rules themselves: without any reaction only about 6, 4 and 6 of 11 would count."
- "four rules of this project": "The rules are those of @NikitaZhidkov's pull requests #2706 and #2752, both open, and #2757 and #2774". One "was made for another species, the goose-beaked whale. We lend it to sperm whales here." And "**One change was needed**": a condition that a single exercise can never meet was replaced.
- The page's claim is narrow, and it withdrew the wide one: "It is *not* true that they are blind to every absence of days." For a source that comes once and stays away, the gale rule sees the loss "every time".
- "The whale side, with the 90% and the four answers, no person has checked yet."
- The cell now holds three cases and eight sentences, five of them on this one. The second fault ("complete silence never counts") is the new point here. The count of bursts could go.

Suggested: "On a sea-floor recorder, four recorder rules, two of them from open pull requests, answered 'undecided' on a known loss: 90% of the usual sperm whale time missing during eight days of naval sonar. With silence planted after every one of 88 bursts, three of them printed a loss in none of the tries: they compare with the time before, and that is empty when no whale clicks afterwards. A count over the whole exercise saw the loss. One case, chosen because the loss was known to be huge ([T-2865](../../theories/current/went-quiet.md))."

### 19. OK-BUT · line 64 · "Two tests aimed at the answer found it in 5 of 5 tables. Four of the 22 are among the 16 above, where all four rule a link of .3 out"

Numbers right (`planted-answer.md`: 0 of 22, "95% range 0 to 15%", "2 of 21", "0, 0, 0 and 2 of 5 tables with copies"). Caveats:

- The two tests are not neutral. "**It is a generous yardstick,** built by those who hid the answer. [...] with a window of 1 to 3 seconds the time test misses all five [...] and with 3 to 6 it says yes to everything, the real table and the sham included."
- The two counts do not contradict each other, and both pages say so. `planted-answer.md`: "There each test got the link that *it* looks for, in the numbers that it scores. Here the answer is in the raw table." `reply-power.md`: "This does not touch the numbers here: a link of .3 in what a test itself scores is another thing than a copy now and then." Without this the reader takes the 16 of 20 as shaken.
- "among the 16 above" holds for the planned reading. `reply-power.md`, "Followed by conversation": with caller numbers taken apart by conversation, "T-264 leaves (7.6% and 4.4% of 1,000 worlds, limit 5%) and T-268 comes in". T-264 is the one with 2 of 5.
- "the largest size" is not said: "an answer to about one coda in two (in time) or one in five (in kind)".
- The count leaves out the tests that see something: "Six more say yes there already".

Suggested: add "The two tests were built by those who hid the answer" and "There each test got the link it looks for, here the answer is in the raw table."

### 20. OK-BUT · line 64 · "none of ten failed tests of movement and feeding said yes in 80% of worlds under both ways of counting"

Right, and the page's next words are missing. `which-no.md`: "no test says yes in 80% of the worlds [...] under both ways of counting. Two do under one of them." They are `pitch-neighbour` (74 moved, 100 in place) and `delayed-motion` (99 moved, 4 in place). "Every whale answering" is also less than it sounds: "in five of the tests only 37 to 66% of the scored calls get an answer of their own." The second sentence, on the failed check and "provisional", is right.

Suggested: "[...] none of ten failed tests of movement and feeding said yes in 80% of worlds under both ways of counting, and two did under one."

### 21. OK-BUT · line 31 · "**search many rules and keep the best**"

7.49%, 918 of 999 and "planned" all stand (`paired-travel.md`; the plan has the joint rotation with "keep maximum relative gain over all 2,000"). Three notes:

- "One of 2,000 forecasts [...] improved on every date" is the page's own opening, but "53 beat speed on every date". Cycle 54 is the one that passed every check but the rotation. And 7.49% was not the largest cut: "Cycle 1910 had the largest percentage gain".
- The page's own reservation on the check: "Rotations may disrupt dive phase."
- The table says above itself: "Each row is a way a comparison misled, or was shown to be able to mislead." Here the comparison did not mislead. It was planned and it stopped the claim. The row is worth keeping, since no other row has the search. The line above the table should then admit rows where a planned check worked, or the row should say what would have misled: a rotation of the one winning rule alone.

Suggested: "Of 2,000 forecasts, one passed every check but the last and cut the error by 7.49%. With the timing rotated within each tag and the whole search repeated, at least one rule gained as much in 918 of 999 rotations. The check was planned and stopped the claim."

### 22. OK-BUT · line 1 · "313 pages on one"

313 is the number of pages marked yes or partly (`count.txt`). The page draws on 80 of them and of the outside pages: 73 and seven. Line 94 says so: "The other 240 pages marked yes or partly were not ranked". The merged title had the same form with 214, so this is no new fault. It grows with every update, and the gap between title and content grows with it.

Suggested: keep it, or "80 of 313 pages on one".

### 23. UNCLEAR · line 99 · "The marks and all readings are judgements of agents"

The section tells of a second reading of 25 December, a review of the pull request and a review by the maintainer. Of the update it tells the reading and the writing only. The plan promises more: "One more agent, without the notes of the readers or of the writer, gets the changed and added passages [...] Its report is kept as `attack-3.md`." As the page stood when it was read, a reader cannot tell whether the update was attacked, and by "all readings" will think that it was.

Suggested: one bullet after the update: what the second reading of the update found, by kind, what was changed, and that the agent did not read the page after the changes.

---

## Could not verify

- That the readers of the update read each page "in full", and that the writing agent read each cited page in full. The table holds marks, not notes.
- "Two of them noticed and reported that no mark depends on those rows" (the plan). The readers' reports are not in the repository.
- "The other changes left their rows as they were" (line 92). The changes of 13 of the other 23 files were read: `group-keeps-course`, `range-fix`, `boing-answer`, `date-weights`, `dive-memory`, `dolphin-buttons`, `killer-whale-flight`, `reply-power`, `reply-witness`, `stereo-caller-label`, `answering-alone`, `continuous-pos-control`, `same-call`. They are added notes and change no number that a row quotes. The other ten are two ledgers and eight files of the passages by other authors, which were not set against their rows here.
- Whether @raphaelorlev knows that his "54 clips" now reads 36.
- Pages named on linked pages but not linked by the guide (#1369, T-2785) were not opened. Findings 8 and 11 quote only what the linked page says of them.

## Checked and found fully correct

- Line 3: `b33d2fa30` is the commit of `main` that the branch merged, and the rule lists 390 pages on its files.
- Line 17, first cell: 0.5 minutes, 11.8% of 2,000, 8.5%, "Checked after the score", the earlier 0.3, 7.5% and 4.1%, and the reason ("The original shuffle could place the end of one hunt after the next start").
- Line 21: T-3083, "found no matched pair of codas to move", on the seven dates of T-255 and with its repaired comparison.
- Line 30, first case: 2.5% of 200, 50 of 50, found after the score, "4 calls where 61.4 were due", open.
- Line 49: 0.288% and 26.804%, and "Say in the plan which decisions can be shared".
- Line 54: "That count takes every case with a fitted forecast", and 1 of 44 at x1.59 as "the weakest link published for another animal's act".
- Line 83: 36 clips in 18 pairs.
- Lines 90 to 94, counts that reproduce: 269, 52, 162, 55 and 214; 390; 124 as 123 and one (readers 6 to 8 with 41 pages each, reader 9 with one); 32, 67 and 25; three pages no longer listed, each with an opening that a later note or correction pushed past the first 700 characters; 26 changed files; seven passages by the three authors named; 73 and 240; the two pages reached through a note (`went-quiet.md` from the note of 25 December on T-1417, `coherent-floor-delay.md` from T-2720).
- Line 90: the first reading and its marks are unchanged.
- Line 92: "T-1229 had 0.3 minutes, 7.5% and 4%" (the row had 4%, the page 4% then and 4.1% now), and the sentence on T-1443.
- Line 98: "Odds written as x3.91 and x1.59 [...] are not looked up", by the tool's rule on digits inside a word.
