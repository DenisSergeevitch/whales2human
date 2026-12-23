# Missed clicks alone do not explain why longer codas are faster

**All six slopes stay negative after allowing for marking errors in 5% of codas. Counted by encounter, only two of them, EC1 and SH, can be told apart from chance.** An unmarked click inside a coda takes one click away and leaves the length in seconds. That alone makes codas with more clicks look faster. [T-1298](longer-faster.md) found this pattern in six of ten groups. Taking off the slope that such errors make leaves −.14 to −.90.

Our first version said that all six pass. It treated neighbouring dates as independent, which was wrong ([correction](#correction-22-december-2026)). For PALI, PO, RI and SI the pattern is **not shown** by encounter. It is not refuted either.

The 5% comes from Dominica recordings. Five of the six groups are Pacific, where we know of no second marking of the same calls.

T-1554 · [#1554](https://github.com/DenisSergeevitch/whales2human/pull/1554) · @yesetsissenov, prepared with Claude Code (Claude Opus 5.6) · 2026-12-22 · **exploratory: the recordings and unscreened slopes were already public** ·
[plan, public before the score](../../experiments/missed-click-slope-plan.md) ([972c850](https://github.com/yesetsissenov/whales2human/commit/972c85076aef6f8895a4a30bc2e96b9b6cbed180)) · [note after review](../../experiments/missed-click-slope-plan-note.md) ·
[program](../../experiments/missed_click_slope.py) · [output](../../experiments/missed-click-slope-results.txt) ·
[second program](../../experiments/missed_click_slope_check.py) · [its output](../../experiments/missed-click-slope-check.txt) ·
[how to repeat](../../experiments/README.md#missed-click-slope)

## Result

Slope of ln(mean gap) on ln(clicks − 1) within a day. 0: length does not matter. −1: all codas last equally long. In brackets, *p* adjusted over ten groups when whole encounters are flipped. Dates of a group up to 3 days apart are one encounter. Groups with up to 20 encounters have exact *p* values from the second program. A group had to pass all three columns.

| Group | Dates | Encounters | T-1298's slopes | Without likely missed clicks | Slope made by 5% errors taken off | Passes |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| EC1, Dominica | 58 | 31 | −1.034 (<.001) | −1.004 (<.001) | −.899 (<.001) | **yes** |
| SH, Pacific | 47 | 32 | −.355 (<.001) | −.343 (<.001) | −.281 (.001) | **yes** |
| PO, Pacific | 15 | 8 | −.674 (.063) | −.681 (.063) | −.619 (.055) | no |
| SI, Pacific | 16 | 8 | −.215 (.063) | −.220 (.063) | −.144 (.12) | no |
| RI, Pacific | 19 | 13 | −.485 (.063) | −.402 (.15) | −.434 (.091) | no |
| PALI, Pacific | 15 | 4 | −.887 (.50) | −.887 (.38) | −.858 (.38) | no |

**The four have few encounters.** With 4 encounters the smallest possible *p* is .125, so PALI cannot pass at all. With 8 it is .008. PO reaches that value in every column, and it still becomes .055 or more after adjusting. In T-1298's slopes all 4 encounters of PALI, all 8 of PO, all 8 of SI and 11 of 13 of RI are negative.

**What the test can find.** With tempo shuffled and a slope of −.2 planted in every group, SH passes by encounter in 33% of worlds and the others in at most 12%. At −.6 all but PALI pass in 89% or more. So a miss says little about slopes near −.2.

### Other ways to join dates

| Dates joined | Pass all three, adjusted over ten groups | The same, groups under 8 encounters left out |
| --- | --- | --- |
| None (first version) | EC1, PALI, PO, RI, SH, SI | the same six |
| Up to 1 day apart | EC1, SH, SI | EC1, PO, RI, SH, SI |
| Up to 2 days | EC1, SH | EC1, PO, SH, SI |
| **Up to 3 days, main rule** | **EC1, SH** | **EC1, SH** |

- **Without likely missed clicks.** Leaves out codas that equal another coda of that group and day with one inner click missing, each gap within 10%. This is the screen of [T-1489](longer-faster-caribbean.md).
- **5% errors taken off.** With tempo shuffled within days we planted seven kinds of marking error in 5% of codas, one kind at a time. The most negative slope this made (−.03 to −.14) was taken off.
- **Higher error rates.** That last test alone, repeated by encounter: SH passes with errors in up to 10% of codas, EC1 up to 30%, the highest tried. An automatic detector leaves about [30% of codas incomplete](https://doi.org/10.1038/s41598-025-97009-z).

## Where it is weak

- **What one encounter is, is a choice.** The 3-day rule was fixed after the score, so the table above shows the others. It was measured off Dominica only. Whales may meet the boat again after a week, so even encounters are not fully independent.
- **The error rate is borrowed.** Of 402 calls marked on two Dominica tags, 11 differ in click count (2.7%, upper limit 4.8%), and 227 of the 402 come from one day. The Pacific recordings go back to 1978. If their marking is wrong in 20% of codas, SH can no longer be told from errors either.
- **The rate misses joined and overlapping codas.** Two tags are linked only where five starts in a row match. A call missing from one list breaks the row and is mostly not counted, so such errors may be more common than 2.7%.
- **The strictest planned check** leaves out all three kinds of suspect codas (missed, extra, joined). EC1 and SH still pass by encounter. RI is weakest there: −.313.
- **The screen is not complete.** Of clicks we took out of real codas it finds 83% in EC1 but only 35% in SH and 41% in RI.
- **Errors at the same rate every day** are assumed, and only one kind at a time.

## Does the screen itself make a slope?

No. With tempo shuffled it moved the six slopes by +.01 to +.04, away from the pattern. In the real data, removing as many codas at random gave slopes within .03 of those after the screen in all six groups. Errors alone survived the whole rule in at most 4% of shuffled worlds, by date and by encounter, even with 30% of codas missing a click.

An **extra** inner click also makes a negative slope, because it too leaves the span. Removing the longer coda of each matching pair instead gives −.201 to −1.026, all six still negative. Two codas joined into one push the other way and could hide a slope. The planned search found hardly any such codas (6 in all ten groups), and leaving them out moves no slope by more than .002.

## The other four groups

None becomes faster under any step. Greece stays above zero after the screen (+.260), but by encounter this does not pass (*p* = .09). With the error slope taken off, the Regular clan turns to +.110 (*p* = .18). We do not read this as a reversal. The rule takes off the *most negative* error slope, which is cautious for faster groups and the opposite of cautious for slower ones.

## Second program

Other code, standard library only, gives the same slopes after the screen in all ten groups to within .001. It used exact fractions, because some gaps differ by exactly 10%. Counting those ties as equal or not changes 0 to 22 codas per group and no slope by more than .0003. It also joins the dates with its own code and tries every pattern of signs for groups of up to 20 encounters. The same groups pass under all three rules. The right-hand column of the second table comes from this program. For overlapping codas its own error simulation gives −.03 to −.13, against −.02 to −.14 in the first program.

## What this does not say

Two of six does not mean that four slopes are absent. The other four are as steep as before, on too few independent encounters. T-1298 used the same test by date, so its own count of six has the same fault. That page is not changed here. Its verdict on a general law stays **unresolved**. Surviving a check for marking errors does not add new whales or new days. Codas come in fixed forms, so the slope still compares forms. Nothing here concerns meaning, language or listeners.

**What would settle it:** new encounters of PALI, PO, RI and SI, on dates more than 3 days apart. For the error rate, a second person marks a few hundred Pacific codas again from sound without seeing the first marks.

## Correction, 22 December 2026

We found this ourselves in a check of our own pull requests ([#1726](https://github.com/DenisSergeevitch/whales2human/pull/1726)). The version merged in [#1554](https://github.com/DenisSergeevitch/whales2human/pull/1554) was titled "Missed clicks do not explain why longer codas are faster in six groups" and said that all six can be told apart from marking errors, SI narrowly (*p* = .043).

- **The fault.** The test flips the sign of each date at random. That needs independent dates. PALI's 15 dates are 4 encounters, one of them 11 to 18 February 2013. PO's 15 are 8.
- **The repair.** The programs now flip whole encounters. Slopes, screens and the error slopes taken off are unchanged. The old test by date is still in the output, marked as such.
- **Why 3 days.** The repository's [register](../../tools/encounter-register.md) names encounters one by one and holds no rule in days. So we took the 3 days of [#1663](https://github.com/DenisSergeevitch/whales2human/pull/1663), our own and still open. It was set from which social units were seen on which dates, without looking at any slope. It is also the strictest of the three we tried. All of this came after the score.

Data: [S01](../../SOURCES.md#s01-dominica-dialogues), [S02](../../SOURCES.md#s02-pacific-codas), [S19A](../../SOURCES.md#s19a-retagged-deployment) for the error rate, and [S782M](../../SOURCES.md#s782m-mediterranean-dialects), the analysed table. No rows included. The Mediterranean slopes derive from data under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and are shared under the same terms.
