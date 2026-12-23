# Which repeats survive moving a millisecond grid?

T-962 · [#962](https://github.com/DenisSergeevitch/whales2human/pull/962) · @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/9316267938ec6cb288d65187386db8a85f21493c) · [Replay](../../experiments/README.md#rounding-click-times) · [Independent calculation](../../experiments/click_rounding_check.py)

**The number of later matches rises under both rounding procedures.
Which calls match depends on the grid.** In Galápagos 20 calls gained
a match when each gap was rounded to 1 ms. Only one of those calls
matched for every offset when we rounded click times instead. In the
Mediterranean the corresponding result was one of 23. The aggregate
effect meets the planned thresholds. Its relevance to biological
timing remains open.

## Why compare two procedures?

[#948](https://github.com/DenisSergeevitch/whales2human/pull/948)
found one later match among 5,587 Caribbean calls and 447 on the
same rows after rounding each interval. An instrument can quantize
arrival times before anyone calculates intervals. Moving a shared
click changes the two adjacent gaps in opposite directions. Even a
native match can disappear that way.

Given at least five marks, take the first three gaps available at
click four. The early label means any two are equal. The later label
means any gap from the fourth through the seventh, or through the
marked end if earlier, equals any opening gap. This compares labels
within one annotated call. It makes no prediction about another
whale and does not test whether a fifth click will occur.

Use original CSV decimals, or the shortest round-trip decimals of
numeric spreadsheet timestamps before subtraction. Count exact
matches first. Then round each gap independently to 1 ms, halfway up.
For the alternative, sum unrounded gaps from zero, add the same
offset to every click and round the resulting times before taking
differences. Zero offset anchors the first click on the grid.
For the main comparison, integrate over a uniform offset in [0,1) ms.
The rounded gaps can change only as a click crosses a half millisecond.
Sum the lengths of all cells where the label holds. A value of .63
means 63% of the possible offsets yield the match. These are modeled
offsets. The original clock and its offset are unknown.

## Data and exclusions

The three panels differ from those tested for rounding in #948.
Earlier work includes native CSV counts in
[#942](https://github.com/DenisSergeevitch/whales2human/pull/942).
No training, pooling or assumption of independent whales. A date
is the uncertainty unit within each archive. Keep dates with at
least two calls. Require each evaluated gap at least 1 ms across
all readings. Counts below reflect the order of exclusions.

| Archive | Rows | Short | Below 1 ms | Duplicate view | Singleton | Calls | Dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Beguš S03](../../SOURCES.md#s03-galapagos-codas) | 687 | 302 | 0 | 0 | 0 | 385 | 23 |
| [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects) | 5,291 | 3,965 | 1 | 0 | 12 | 1,313 | 55 |
| [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) | 758 | 128 | 0 | 1 | 0 | 629 | 2 |

No other date or missing-value exclusions. For S03 use through the
last filled interval, for S782M the click count and for S04 the
[27 launch worksheets](../../experiments/README.md#other-recordings).
Read first sheets in filename order. Keep the first view if full
trains of equal length on different tags that day differ by less than
2 ms at every gap. Gaps cannot establish source, direct paths, echo
status or perfect duplicate removal.

## What changes?

Each entry counts calls. The final column is an expected count over
offsets, including matches created and lost. No native match was lost
when rounding gaps independently.

| Panel | Label | Native | Rounded gaps | Click times at zero | Click times averaged |
| --- | --- | ---: | ---: | ---: | ---: |
| S03 | Early | 0 | 20 | 17 | 14.633 |
| S03 | Later | 0 | 20 | 21 | 17.375 |
| S782M | Early | 3 | 38 | 42 | 38.520 |
| S782M | Later | 2 | 25 | 21 | 25.531 |
| S04 | Early | 2 | 13 | 10 | 12.166 |
| S04 | Later | 1 | 26 | 28 | 24.709 |

For later matches the offset averages represent 17.375 new and
zero lost on S03, 23.537 new and .005 lost on S782M, and 24.069
new and .360 lost on S04, each relative to native. The May 20
and 23 panels contain 498 and 131 calls, respectively. The later
counts rose from 1 to 17 and 0 to 9 under gap rounding.

The following **changes in later rate** are in percentage points,
averaging each date equally. Retention is the share of newly positive
calls under gap rounding that also match after click rounding,
averaged over offsets and giving each new case equal weight.

| Panel | Comparison | Estimate | 95% date resampling | Omit one date |
| --- | --- | ---: | ---: | ---: |
| S03 | Gap change | +4.257 | +1.987 to +7.099 | +3.272 to +4.451 |
| S03 | Click change | +3.767 | +2.170 to +5.731 | +3.120 to +3.938 |
| S03 | Retention among 20 | 63.06% | 51.44 to 69.91% | 59.60 to 65.45% |
| S782M | Gap change | +2.015 | +1.091 to +3.138 | +1.682 to +2.052 |
| S782M | Click change | +1.882 | +1.261 to +2.590 | +1.737 to +1.920 |
| S782M | Retention among 23 | 58.94% | 51.88 to 67.84% | 57.10 to 62.24% |
| S04 | Gap change | +5.042 | diagnostic | +3.213 to +6.870 |
| S04 | Click change | +4.884 | diagnostic | +2.973 to +6.795 |
| S04 | Retention among 25 | 70.22% | diagnostic | 66.92 to 72.07% |

Use 9,999 paired date resamples with replacement, seed 44948.
For retention resample dates then divide expected retained cases by
new cases in that draw. Every draw and omission had a denominator.
Both CSV panels clear the planned 30 calls, five dates and ten new
matches. For both procedures their lower limits and all omissions
exceed one percentage point, and those for retention exceed 50%.
Only the uniform offset expectation enters the click criterion.
With zero offset the Mediterranean rate change is +1.255 points,
95% interval +.730 to +1.862, crossing the threshold. S04 has just
two dates, below the support floor.

## Cases that change

- S03 line 647 on 16 February 2023 gains a later match by gap
  rounding. Click rounding at offset zero misses it. Only 17.508%
  of offsets recover it. Line 132 on 15 February matches at all
  offsets after rounding.
- S782M line 4741 on 20 July 2007 matches at just 12.9% of offsets.
  Even the native match on line 1357 on 1 August 2013 disappears at
  .536% of offsets.
- S04 sw140a_Coda_2, sheet row 12, retains its native later match at
  only 63.98% of offsets. Of the 25 new matches under gap rounding,
  four survive at every offset.

A second positional reader and a rational midpoint calculation
independently reproduced both labels on all 2,327 retained rows
including the exact offset fractions. This checks arithmetic. No
recording was reannotated. Decimal equality can reflect how data
were stored, including floating-point formatting. Rounding a
catalogue cannot reveal original sample precision or establish an
error in any mark. No adjustment for earlier exploratory searches.

**Next test.** On unseen sessions with known sample clocks and blind
independent click picks, retain integer sample locations and compare
the same calls before and after the two 1 ms transformations. Require
the same rate and retention thresholds on each supported panel.
Compare separate annotators on matched direct paths to distinguish
uncertainty in marking from grid placement.
