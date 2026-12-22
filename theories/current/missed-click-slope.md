# Missed clicks do not explain why longer codas are faster in six groups

**All six slopes can be told apart from marking errors in 5% of codas, one of them narrowly.** An unmarked click inside a coda takes one click away and leaves the length in seconds. That alone makes codas with more clicks look faster. [T-1298](longer-faster.md) found this pattern in six of ten groups. We allowed for wrong click counts in 5% of codas and the six remained.

The 5% comes from Dominica recordings. Five of the six groups are Pacific, where we know of no second marking of the same calls.

T-1554 · [#1554](https://github.com/DenisSergeevitch/whales2human/pull/1554) · @yesetsissenov, prepared with Claude Code (Claude Opus 5.6) · 2026-12-22 · **exploratory: the recordings and unscreened slopes were already public** ·
[plan, public before the score](../../experiments/missed-click-slope-plan.md) ([972c850](https://github.com/yesetsissenov/whales2human/commit/972c85076aef6f8895a4a30bc2e96b9b6cbed180)) · [note after review](../../experiments/missed-click-slope-plan-note.md) ·
[program](../../experiments/missed_click_slope.py) · [output](../../experiments/missed-click-slope-results.txt) ·
[second program](../../experiments/missed_click_slope_check.py) · [its output](../../experiments/missed-click-slope-check.txt) ·
[how to repeat](../../experiments/README.md#missed-click-slope)

## Result

Slope of ln(mean gap) on ln(clicks − 1) within a day. 0: length does not matter. −1: all codas last equally long. In brackets, *p* adjusted over ten groups. A group had to pass all three columns.

| Group | T-1298's test | Without likely missed clicks | Slope made by 5% errors taken off | Passes with errors up to |
| --- | ---: | ---: | ---: | ---: |
| EC1, Dominica | −1.034 (.0005) | −1.004 (.0005) | −.899 (.0005) | 30% |
| PALI, Pacific | −.887 (.002) | −.887 (.001) | −.858 (.001) | 30% |
| PO, Pacific | −.674 (.001) | −.681 (.001) | −.619 (.001) | 30% |
| SH, Pacific | −.355 (.0005) | −.343 (.0005) | −.281 (.0005) | 30% |
| RI, Pacific | −.485 (.007) | −.402 (.030) | −.434 (.012) | 10% |
| SI, Pacific | −.215 (.006) | −.220 (.009) | −.144 (**.043**) | 5% |

- **Second column.** Leaves out codas that equal another coda of that group and day with one inner click missing, each gap within 10%. This is the screen of [T-1489](longer-faster-caribbean.md).
- **Third column.** With tempo shuffled within days we planted seven kinds of marking error in 5% of codas, one kind at a time. The most negative slope this made (−.03 to −.14) was taken off.
- **Last column.** The third column repeated at 1, 5, 10, 20 and 30%. An automatic detector leaves about [30% of codas incomplete](https://doi.org/10.1038/s41598-025-97009-z). No group was tried above 30%.

## Where it is weak

- **The error rate is borrowed.** Of 402 calls marked on two Dominica tags, 11 differ in click count (2.7%, upper limit 4.8%), and 227 of the 402 come from one day. The Pacific recordings go back to 1978. If their marking is wrong in 10% of codas, SI can no longer be told from errors. At 20%, RI cannot either.
- **The rate misses joined and overlapping codas.** Two tags are linked only where five starts in a row match. A call missing from one list breaks the row and is mostly not counted, so such errors may be more common than 2.7%.
- **SI sits on the edge.** It passes as long as errors make a slope no steeper than about −.075, and we took off −.071 (added after the score).
- **RI fails the strictest planned check.** Without all three kinds of suspect codas (missed, extra, joined) its slope is −.313, *p* = .15, on 18 dates. The other five pass. This check could not change the reading.
- **The screen is not complete.** Of clicks we took out of real codas it finds 83% in EC1 but only 35% in SH and 41% in RI.
- **Errors at the same rate every day** are assumed, and only one kind at a time.

## Does the screen itself make a slope?

No. With tempo shuffled it moved the six slopes by +.01 to +.04, away from the pattern. In the real data, removing as many codas at random gave slopes within .03 of those after the screen in all six groups. Errors alone survived the whole rule in at most 4% of shuffled worlds, even with 30% of codas missing a click.

An **extra** inner click also makes a negative slope, because it too leaves the span. Removing the longer coda of each matching pair instead gives −.201 to −1.026, and all six pass. Two codas joined into one push the other way and could hide a slope. The planned search found hardly any such codas (6 in all ten groups), and leaving them out moves no slope by more than .002.

## The other four groups

None becomes faster under any step. Greece stays reversed after the screen (+.260, *p* = .019). With the error slope taken off, the Regular clan turns to +.110 (*p* = .012). We do not read this as a reversal. The rule takes off the *most negative* error slope, which is cautious for faster groups and the opposite of cautious for slower ones.

## Second program

Other code, standard library only, gives the same slopes after the screen in all ten groups to within .001. It used exact fractions, because some gaps differ by exactly 10%. Counting those ties as equal or not changes 0 to 22 codas per group and no slope by more than .0003. For overlapping codas its own error simulation gives −.03 to −.13, against −.02 to −.14 in the first program.

## What this does not say

"Six of six" does not confirm T-1298's count. It says how many slopes stand out from errors of this size. Fewer would have qualified T-1298, not corrected it, because the test often misses real slopes near −.2. T-1298's verdict on a general law stays **unresolved**. Surviving a check for marking errors does not add new whales or new days. Codas come in fixed forms, so the slope still compares forms. Nothing here concerns meaning, language or listeners.

**What would settle it:** a second person marks a few hundred Pacific codas again from sound, SI and RI first, without seeing the first marks. Above about 5% wrong counts SI falls, and somewhere between 10% and 20% RI does.

Data: [S01](../../SOURCES.md#s01-dominica-dialogues), [S02](../../SOURCES.md#s02-pacific-codas), [S19A](../../SOURCES.md#s19a-retagged-deployment) for the error rate, and [S782M](../../SOURCES.md#s782m-mediterranean-dialects), the analysed table. No rows included. The Mediterranean slopes derive from data under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and are shared under the same terms.
