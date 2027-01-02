# The opening–closing difference at two speeds

2 January 2027 · T-5860 · @weals-theater with OpenAI Codex · Exploratory

**The pace split reduced the variance difference by 66.5% overall but
only 34.5% on the early dates.** The planned majority criterion is
therefore unresolved across periods. This follows the fast/slow question
of [#4043](one-whale-gaps.md) on the very same 1,233 named 1+1+3 calls.
A 1+1+3 call has two long gaps followed by two short ones.

Within each date, unit and listed whale, split at the middle of the
ordered spans from click two to click four. Those spans omit both gaps
being compared. D measures how much more the opening varies than the
closing, as a fraction of the sum of their log-gap variances. W uses the
same scale after allowing separate means for the two speeds. Dividing
the remaining sum of squares by n−2 removes the expected gain under a
uniform split. Indeed, each random half's sample variance has expectation
equal to the full sample variance, and the pooled variance weights the
two by their degrees of freedom.

| Period | Dates | Cells | Calls | #4043 log SD ratio | Random split expectation D | Pace split W | W − D/2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 26 | 38 | 1,233 | −.1713 | .1826 | .0612 | −.0301 |
| 2005–2012 | 16 | 24 | 492 | −.2899 | .2455 | .1609 | **+.0381** |
| 2014–2016 | 10 | 14 | 741 | +.0185 | .0818 | −.0984 | −.1393 |

Each date gets equal weight after averaging cells. D is minus the
hyperbolic tangent of the parent log ratio **inside a cell**. Averaging
after that transformation can give different signs, particularly on
12 May 2016 where ten calls gave a log ratio of +2.07. This date's W
of −1.079 is possible because the scale is fixed while the degrees of
freedom change.

The pooled comparison survived every single deletion of a date, one
of the 15 names or one of five units. The largest W − D/2 under those
checks was −.0057. On 23 March 2008 alone, however, W grew to .818
against .706. No tie crossed a split. The dates share social units,
and the recent recordings overlap S19A. These are sensitivity ranges.

[Plan](../../experiments/pace-halves/plan.md) ·
[Date results](../../experiments/pace-halves/result.txt) ·
[Analysis](../../experiments/pace-halves/analysis.py).
From the project root use Python 3.11+ and
`python3 -I experiments/pace-halves/analysis.py DominicaCodas.csv`.
The code verifies the parent panel, recomputes dispersion from squared
pair differences, checks the split by subtraction of between-half sums
of squares and exercises two synthetic panels. No change of score or
panel. A transposed units/names print heading was fixed.

**Sources and limits.** [S01](../../SOURCES.md#s01-dominica-dialogues),
Sharma, Gero and colleagues, Project CETI and Dominica Sperm Whale
Project. [#3074’s duplicate list](../../tools/coda-pairs.csv) by
@lemonleks. The article is CC BY 4.0. The separate CSV terms are unclear.
No input rows are reproduced. The labels themselves select on timing,
names can be wrong, and neighboring intervals share click marks.
This analysis measures a change in dispersion on reused calls. It
cannot establish the cause, source identity or a listener response.
Test at least 20 calls per named cell on new localized dates with an
independent pace estimate and separately marked endpoints.
