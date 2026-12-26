# Can impossible schedules make a second whale look early?

26 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit of T-1328

On the **same nine near dates** as the closest result, [T-1328](../../theories/current/silence-or-schedule.md), a loss of the excess of B endings around A’s last click when all runs must fit between starts would implicate impossible schedules in the original comparison.

**Prediction.** Unrestricted shuffling can put a long run in a short slot. I predict that enforcing the detector’s eight-minute gap raises the one-sided probability for the two windows together above .05, weakening the apparent concentration near A’s last click. The opposite result would leave the pooled excess standing against this objection. To distinguish after from before, separately retain the original contrast and complete rule below. [#2896](../companion-stop/review.md) enforced this gap for T-1229, a different score. [T-2477](../../theories/current/companion-done.md#does-the-fault-reach-merged-results) checked three earlier studies. T-1328’s [Date.dealt](../silence-or-schedule/silence_or_schedule.py) still permits every order.

## What could this study detect?

This audit can resolve a change of decision under a different chance comparison. It cannot pass a listener check or measure the absence of a response. I have seen T-1328’s counts (3 before vs 2.45, 13 after vs 8.82, pooled p .041 and contrast .109), checks and [T-1799](../../theories/failed/known-stop.md). A’s last listed usual click at t is a **retrospective** anchor. Even assuming zero sound travel and processing time, the full gap is guaranteed only by t + 480.2 s, after 12 of the 13 endings. Count how many still lie strictly after that and before t + 600. There is no live decision at t. Silence, drift, paths, transmitter, reception, attachment, prior ascent and prey are unresolved. Do not infer a response from the label “silence” below. The band was chosen on eight of these dates. No training, untouched split, new reservation or replication.

## Rebuild the comparison

Use the [T-1799 clock and selection rules](../known-stop/plan.md#rebuild-the-denominator) from main at a2aac97bd, following [T-1229](../companion-stop/companion_stop.py) and [T-1328](../silence-or-schedule/plan.md). Verify [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt (Marques and field teams, f35af43, SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2) and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) Supplementary_data.Rdata (Wensveen et al., 0a36e4c, aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8). Only the Norwegian baseline mask and its tag times are needed. Neither affected tag of [#2964](../buzz-marks/README.md) enters. Exclude the distant 2017 illustration.

All views are spent, including S300T aliases and overlapping S01/S04/S06/S19A material. Keep each whole deployment together across midnight. Add these seconds to elapsed sss in suffix order, from zero through the last listed mark. Do not bridge clock groups for links.

| Date | Tag group | Seconds |
| --- | --- | --- |
| 2002-09-11 | sw02_254 abc | 40164, 37731, 38055 |
| 2014-04-29 | sw14_119 ab | 0, 1870.17 |
| 2015-03-02 | sw15_061 bc | 0, 3833.84 |
| 2015-03-19 | sw15_078 abc then cd | 0, 1224.22, 2466.84 then 2466.84, 3053.39 |
| 2015-03-31 | sw15_090 ab | 0, 1449.72 |
| 2015-04-01 | sw15_091 ab | 0, 2011.47 |
| 2018-05-20 | sw18_140 ab | 0, 2093.46 |
| 2019-08-29 | sw19_241 ab | 1567067565.2, 1567071795.2 |
| 2021-08-03 | sw21_215 ab | 0, 13570.05 |

1. Sort unique times by tag, first depth at ties. Both adjacent gaps must exceed 0.2 s (missing neighbour passes). Split these usual marks at gaps ≥480 s. Keep runs starting ≥480 s after origin with a later run, duration ≥600 s and median usual depth ≥200 m. Gulf starts must be ≥55200 on the common clock. Norway requires at least one mtab minute for that ind with datetime strictly between start − 60 and end in UTC and every such fitBool_baseline true.
2. Except in the Gulf, drop runs ending <60 s from a shared mark. For each ordered pair within a group, compare each block of five usual marks to blocks starting within nine indices either side of the other list’s left insertion point for the first time, inclusive. Flag all five if first times differ by <2.5 s and each of four gaps by <0.002 s. Pool flags across groups of a tag. A separate check also drops starts <60 s from a flag, including Gulf starts, before forming pools and links. Keep the original Gulf end rule.
3. A and B are different tag lists, provisionally companion and later starter. Link every retained A to every retained B starting [180,900) s later within a group, B having ≥2 retained runs. Require 078c runs to end ≤16316 elapsed for abc or start ≥16376 for cd. Keep other retained runs in the duration pool even without links. One B run may have two A links. Give it only one duration per draw. Report all links by retained run number, including misses.
4. For each link set h = A duration minus start lag. Count B duration in [h−600,h) and [h,h+600). For each retained duration x on B’s tag in that window with x ≤ assigned B duration, add 1 divided by the count of B durations ≥x to the reference. Sum observed minus reference separately before and after, their sum and after minus before. Keep the original reference, even for durations that would not fit this slot. Also give the direct mean **counts** from shuffled schedules, which answer a different question.

## Challenge

* Reproduce the unrestricted comparison. Then require assigned duration ≤ next usual run start − own start − 480 s + 0.000001 s. Every next start counts, even an excluded run. Keep real A lengths fixed for both comparisons. This isolates one flaw. It does not simulate a whole recording, reapply depth, exposure or duplicate screens to synthetic ends, or move the clock break.
* Within each tag independently, fill slots in increasing capacity (ties in time order), choosing uniformly among unused labelled durations that fit. Without restrictions all capacities are infinite. Earlier choices fit every later slot, so multiplying the number of choices at each step counts all valid permutations. Divide by n! to give the fraction possible. Report this across tags with B links. Also run a guard using one feasible assignment per tag for **both** A and B. Recalculate h and the reference for each link so a run has only one end across roles. Link membership always stays fixed.
* For each rule use 199,999 draws, NumPy default_rng, seed 1328 for unrestricted and 2896 for feasible (reuse feasible draws for the two-role guard). Iterate dates and tags lexically, all retained tags, then slots as above, one vector of uniform integer indices per slot into unused fitting durations in original order. Repeat with the start screen. Count scores ≥ observed minus 1e−9. Add one to numerator and denominator. Show 95% Wilson intervals on the raw exceedance fractions for simulation error. If the pooled feasible interval straddles .05 call the prediction unresolved. Otherwise an upper end ≤.05 defeats it and a lower end >.05 supports it.
* T-1328 labels by point estimate in order. Pooled p > .05 gives “no early quitting”, otherwise before p ≤ .05 gives “schedule”, otherwise both after and after-minus-before p ≤ .05 give “silence”, else “unclear”. Report the nine dates, the eight without Norway, each date and deleting each, also omit 090 and 091 together for possible overlap. Only nine dates with fixed A and the gap enforced decide. Check time sensitivity by moving each tag offset alone by ±3 s (±60 Gulf), keeping the retained runs and shared flags fixed but rebuilding lags, links and windows. Count changes in links, before, after and still ahead. These are stresses, not clock bounds.
* Run `python -I experiments/stop-schedules/audit.py "$D"` with the two files outside Git. Check counts against T-1328 and T-1799 and independently verify the assignment probabilities and key tail with a second implementation. Use one-based run numbers from the retained list before dropping suspect starts. A failure to reconstruct the cases stops interpretation. Report any change of method here before scoring.

## Follow-up after seeing the score, 26 December 2026

The predicted loss failed (pooled exact p .0291). The contrast crossed .05 with A fixed (.0483), but missed with both roles shuffled (.0610). Those comparisons change two things at once. In the first a run can have one ending as A and another as B. In the second the anchors themselves move.

One diagnostic on the same spent data will hold **all** A endings fixed consistently. For each of the original nine dates, lock every run serving as A in any of the 24 links to its observed slot. Remove those slots and their labelled durations from each tag’s possible exchanges. Assign the rest uniformly with the same gap rule. A locked B contributes its observed score, even if that leaves no variation. Retain all original links and the full reference pool. Count the exact tails as in the independent check, report how many B runs also serve as A and compare the four probabilities with the two original checks. Also tabulate exact fixed-A tails omitting each date to check borderline simulation labels. These are sensitivity checks only. The original decision stands.
