# How much does one choice of controls matter?

T02 · @bojlahg with Codex · exploratory methods note

The [earlier spectrum check](../coda-in-progress/spectra-plan.md)
compared shape within 2–10 kHz on previously matched pending gaps.
Here the measurement is the absolute step in upper versus lower
band level. We are auditing the stability of a comparison made
on completed calls. The selection uses future marks. It cannot
support a real-time forecast, an intended recipient or a causal claim.

## Known before preparing this contribution

All dates were explored. The local plan preceded scoring, but the
3 dB sensitivity was chosen after seeing the primary result. This
public revision records a reproduction with the answer in view.
On 101 matched entries, 2.92 versus 2.46 dB, only five of ten
dates favored a larger change. On the same 59 matchable entries
the date mean difference moved from +0.41 to −0.46 dB on requiring
both baseline levels within 3 dB. Removing 2014-04-29 gave +0.60
and +0.40. These are targets for checking the computation.

## Reproduction and ways to fail

* Use the same S19A, S58B and S182C observations with the paired
  mark, release and clock screens and the #4592 exclusion list.
  Keep all views of a day together. No training or unexamined split.
* In the ongoing focal row, measure from the last mark before a
  different local role starts to the first mark at least 50 ms
  later. Compare the same two positions in up to three matched
  controls with a later next onset. Use 1–17.5 and 18–26.5 kHz.
  Reject shared and close marks. Ordinary within-call change,
  geometry and overlap can all move the recorded ratio.
* Hold the focal cases fixed. Change only whether the candidate
  controls must match each pre-entry level within 3 dB. Report
  the two date means, call means, omissions and the individual
  match responsible for the largest change. Rebuild candidate
  sets from source each time. Preserve the original scores.
* The counterexample fails if both date means have the same sign,
  or if omitting the proposed influential date does not remove
  the reversal. Compare every selected case and control against
  the earlier private run before claiming a faithful replay.
  Restrict the result to this procedure on these recordings.

## Rules for the standalone replay, 2026-12-29

All numerical cutoffs reproduce the earlier local analysis. Neither
matching rule is being selected for a new population. The units are
entries, then dates. Group every tag, excerpt and reannotation of a
date together. The S19A dates are April 16, 24 and 29 of 2014,
March 2, 19, 26 and 31 and April 1, 7 and 10 of 2015, and April 12
and 24 and May 12 and 13 of 2016. S58B and S182C cover a subset of
these same events. No S01 copies or movement outcomes are added.

1. Use the original retagged S19A CSV, counting its header as line
   one. Sort within Tag, REC and Bout by TsTo in seconds then line.
   Keep invalid rows in place. Times are TsTo plus cumulative ICI1
   through ICI(nClicks−1) on this recorder only. End for exclusions
   is the later of last mark and TsTo plus Duration. Valid calls
   need 3–12 clicks, each gap at least 15 ms, Whale positive,
   Whale 1 for Focal 1 and another number for Focal 0.
2. Veto the 76 lines in the [#4592 list](https://github.com/sergey-nechaev/whales2human/blob/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows/rows.csv)
   without rewriting any mark, both rows of every S19A link in
   [coda-pairs.csv](../../tools/coda-pairs.md) with two focal
   credits, the uncertain pair 2188/2475, and [52 and 129](../../theories/current/ending-sound.md).
   Reject calls ending at or after 30 s before these [release times](../dive.py)
   in seconds from the deployment origin. For sw061b, 078a, 085a,
   090b, 106a, 106b, 114b, 119a and 119b use 26830, 35600, 34260,
   32485, 30655, 32175, 23390, 33470 and 31620 respectively.
   Follow the [clock warnings](../../tools/known-faults.md).
   Drop sw078c from 16346 s by end, and sw091a windows crossing
   6432 s (start below, end at or above), including start to next
   end and a case paired with a control across that step.
3. For A require a focal match by codaNUM2018 to S58B codanum
   (last S19A line per key), focal True, a nonempty whale name
   matching Name after trimming and uppercasing, IDN present other
   than 0 or 9999, identical nonempty codatype and guy_coda_type
   without NOISE, Duration difference ≤1 ms, and nClicks spectra
   numbered from 1. Treat Hebrew month strings for March and May
   as 03 and 05. Use no other tags to infer a response.
4. No earlier row may extend to A's opening. The immediately next
   row B must be valid and start 0.1–4 s from A's start, inclusive.
   Exclude equal counts with all corresponding gaps within 2.000001 ms,
   any cross-row marks within 10 ms and any third start through
   10 ms after A's last mark. Cases have another local role starting
   before A's last mark. Control calls have their next listed onset
   after the end, irrespective of role. Missing follow-up is censored.
5. For each case take k, the last A mark before B, and h, the first
   A mark at least 50 ms after B. Abstain without h. Match day, Tag,
   REC, Bout, Name, rhythm label and length. At k the control must
   still be waiting for its next click after the same time as elapsed
   from k to B. Use k and h by ordinal in both rows. Rank by mean
   absolute natural log ratio of corresponding completed gaps through
   k (zero for k=1) plus absolute difference between A opening times
   in seconds divided by 300. Break ties by line. Use up to three
   controls, allowing reuse. For the second rule first drop candidates
   if either band differs by more than 3 dB at k. Abstain with no
   remaining control. Compare both rules on this common subset.
6. Sum S182C bins in each inclusive band, convert each sum to
   10 log10, and take upper minus lower. Measure the absolute
   difference between h and k. Subtract the mean control movement
   from the case movement. Average within day then equally across
   days, additionally pool by call and omit each date in turn.
   To isolate the influential date also keep all original controls
   elsewhere and change only that date's controls. This last
   decomposition was specified after seeing the reversal.
