# T-780 · Can a rhythm library tell a missing click from a marked five-click call?

[#780](https://github.com/DenisSergeevitch/whales2human/pull/780) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan 4b32e02](https://github.com/weals-theater/whales2human/blob/4b32e02c9102ba3c9736c5e973e1c345ae3083ce/experiments/splice-slot-plan.md) · [Replay](../../experiments/README.md#locating-a-missing-click)

**Reject automatic repair at a 1% deletion rate.** After removing the shared observations, the library recovered 137 of 184 synthetic removals while proposing 16 edits in 817 original five-mark calls. Date-weighted balanced performance beat the planned alternatives. At one missing click per hundred calls only **43.57%** of proposals would be correct. Leaving the annotations alone gives higher overall accuracy in that scenario.

## Correction to the screen

The [screen of 50 questions](https://github.com/weals-theater/whales2human/blob/fe888dd707a4eeca0e4e3319fcd95381affeb6ca/experiments/fresh-50/ac/ideas.tsv) reported 184/184 when a deletion was guaranteed. **All 46 source calls also occurred in the original template table with the same coda numbers and original gaps.** All 817 five-mark controls also matched. The screen mistakenly treated the entire DominicaCodas table as older data. An independent implementation reproduced the arithmetic on that same selection, so it missed the overlap. The earlier plan's 414 sixes and 6,383 fives are counts before the date split. Do not treat the perfect score as transfer.

[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) spans 2005–16. [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) spans 2014–16. Their complete tables share 3,774 coda numbers and all 14 later dates. As planned, keep **2005–12 only**, exclude every shared date or number, and require every original gap ≥10 ms. The library has **291 sixes and 3,390 fives**, with zero shared test identifiers or identical full gap vectors. A further check drops 68 original fives within 2 ms on each interval of any test five. None of the sixes are that close. No score below changes under this exclusion.

Use the [#743](https://github.com/DenisSergeevitch/whales2human/pull/743) tag list, one receiver per date. Take focal role 1 on the later tag and discard a competing focal credit on any other receiver that day with the same count and all gaps within 2 ms. For a known deletion the corrected library identifies **174/184** (92.67% by date). A longest-gap rule gets 138/184 (85.43% by date), with 25% for guessing. The actual decision below must also consider **no edit**. [#654](https://github.com/DenisSergeevitch/whales2human/pull/654) estimated the time at a known position and [#702](https://github.com/DenisSergeevitch/whales2human/pull/702) tested displacement of an existing mark.

## How the decision works

At the last of five observed marks compute the natural logarithms of the four gaps as fractions of their sum. Compare the nearest historical no-edit template and the nearest template for each possible removal by Euclidean distance. Each six contributes four variants, one for each deletion of marks 2–5. Split exact ties between labels. Use no identity, receiver or subsequent timing feature. The rival edits a longest gap only when it exceeds **36%** of the observed span. This maximizes the date-balanced score over historical thresholds in steps of .01 from .25 to 1, favoring fewer edits on ties. Also compare leaving every call alone.

Count H for the correct slot given deletion, S for any edit given deletion, F for any edit on original fives. Average variants within each original six, then source calls within date, then dates equally within each group. The balanced score is (H + 1 − F) / 2. The four removals of a source call share data. Dates can also share animals and annotation conventions.

| Method | Right slot / 184 | Any edit / 184 | False edit / 817 | H | S | F | Balanced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Library | 137 | 142 | 16 | 76.68% | 83.33% | 0.94% | 87.87% |
| Longest above 36% | 108 | 118 | 154 | 78.60% | 79.95% | 11.66% | 83.47% |
| No edit | 0 | 0 | 0 | 0 | 0 | 0 | 50% |

The three count columns pool rows. The next four columns weight dates. The largest day contributed 31 of 46 sixes and drives the difference between pooled and equally weighted comparisons. Date weighting even reverses the ordering on H alone. Restricting to the six dates supplying both groups gives 87.77% and 83.15% balanced scores.

| Date | Sixes | Fives | H library / rival | F library / rival |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1 | 22 | .500 / 1 | 0 / .227 |
| 2014-04-29 | 0 | 20 | — | 0 / .150 |
| 2015-03-02 | 31 | 318 | .726 / .516 | .038 / .302 |
| 2015-03-19 | 5 | 52 | .750 / .500 | .019 / .115 |
| 2015-03-26 | 5 | 172 | .750 / .700 | .012 / .093 |
| 2015-03-31 | 0 | 123 | — | 0 / .203 |
| 2015-04-01 | 0 | 40 | — | .025 / .075 |
| 2015-04-07 | 2 | 12 | .875 / 1 | 0 / 0 |
| 2015-04-10 | 0 | 25 | — | 0 / 0 |
| 2016-04-12 | 2 | 33 | 1 / 1 | 0 / 0 |

Omitting one date leaves the balanced advantage over threshold between .01239 and .08541. The 95% paired date bootstrap range is −.06311 to .14607, so its sign remains uncertain. Against no edit the respective ranges are .35488–.40488 and .31255–.44180. Two of 10,000 draws lacked a class. We used the other 9,998 with seed 34. These intervals condition on the templates and the selected question.

## Why the 1% test fails

In 10,000 calls with 100 hypothetical removals the date-weighted library rates imply **76.68 correct repairs, 6.65 wrong slots and 92.66 false edits**. A missed deletion also counts against accuracy. Correct edits per flag equal H / (S + 99 F). Accuracy equals .01 H + .99 (1 − F). The library reaches **98.84%**, the rival 88.24%, and leaving all 10,000 calls untouched reaches 99%. The rival would have only 6.37% correct flags. The library fails both planned criteria for low prevalence. This scenario fixes a hypothetical rate, without estimating how often an actual mark is missing.

For example, S19A data row 85, counted after the header, is an unchanged five where both methods propose an edit in the second gap. On row 54 with mark 5 removed, both leave it unrepaired. The replay flag `--details` prints every error. Recorded fives are controls, not verified complete audio. Actual unobserved clicks might follow a different pattern from uniform deletion.

Codex independently reconstructed times using fractions, deleted marks from cumulative sequences, rebuilt the threshold and searched by full distance matrices. Both scripts agree on all main counts, balanced scores and the low-rate scenario. This is a check of annotation risk. It provides no direct evidence about a listener or the behavior of another animal.

**Next test.** Test blind against independent audible marks and unaltered controls at a measured omission rate.
