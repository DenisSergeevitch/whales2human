# T-930 · Only five of 667 forecasts distinguish two noise histories

The last published shipping-noise class and a vote of the last three
classes agreed on 662 forecasts. The last class won the other five,
all on three dates. **There was too little contrast to compare the
rules reliably.** None of the 110 later forecasts separated them.

This measures the order of binary URN **annotations**. We do not know
when these labels became available, what a listener heard or whether
the sound field changed. [#591](https://github.com/DenisSergeevitch/whales2human/pull/591)
uses timing to classify the current label. [#477](https://github.com/DenisSergeevitch/whales2human/pull/477)
compares bouts. Here we mask the current class and use only prior labels
within a recording for the two competing rules. Any use as a real-time
predictor would first require independently available prior labels.

## Which forecasts count?

[Plan](../../experiments/noise-runs-plan.md) · [Commands](../../experiments/README.md#persistence-of-shipping-noise-labels).
Exploratory. We knew the mixed-recording count from [#686](https://github.com/DenisSergeevitch/whales2human/pull/686).
We committed the plan locally before scoring and mirrored it on GitHub
afterward. The direct match uses [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
role 1 and [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers)
focal rows with the same REC, decimal onset, click count and all active gaps.
These are local credits. A second tag can cover the same exchange.

Of 3,840 marks, 1,394 have role 1. Of those, 1,083 match a binary class
(709 zero, 374 one). Missing labels break the history. There are no
tied focal onsets. Within 147 REC groups, 983 focal marks have at least
three preceding focal marks. Of these, 705 have a known target and 38
lack complete history. The 667 forecasts span 12 dates. The thirteenth,
12 May 2016, has no matched class. Earlier labels never cross a REC
boundary. No model updates or fitted timing parameters are involved.

| Rule | Correct out of 667 | Mean accuracy across dates |
| --- | ---: | ---: |
| Other dates' majority | 445 | 48.77% |
| Class three positions earlier | 650 | 98.69% |
| Vote over the last three | 655 | 99.07% |
| Last class | 660 | 99.46% |

The constant is a cross-validation reference using all other dates,
including later ones. Neither competing rule uses that information.
The last class gained 0.387 percentage points, the exact maximum on the
five disagreements (S01 rows 209, 258, 1322, 1699, 1719). Even perfect
prediction would gain only 0.927 points over the vote. The planned one
point and four disagreement dates are unattainable here.

Deleting each date gave gains of 0.264 to 0.422 points. Grouping by
wearer name in the workbook leaves just two groups contributing
disagreements. Omitting the group with sw078a and sw085a leaves 0.134
points. Restricting to five single-tag dates gives 0.642 points over
272 forecasts. These are sensitivity ranges, not confidence intervals.

## What breaks when coverage changes?

The linked sample has 149 consecutive labeled chains. Eight change class,
once each. That is 8 changes in 934 adjacent pairs. Random order within
each chain with a zeros and b ones expects 2ab/(a+b) changes, or 39.67
in total. This descriptive comparator destroys persistence. It cannot
distinguish environmental continuity from the labeling procedure.

The following checks were added **after** the primary result.

- Allow any binary completion of the 311 unknowns. Over 1,247 focal
  adjacencies the number of changes can range from 9 to 316. S01 rows
  1675 and 1680 have different classes with two unlabeled focal marks
  between them. The minimum exceeds the count visible in complete pairs.
  The code keeps the smallest and largest cumulative counts ending in
  either state. These are possibilities under assumed binary completion.
- Take all dated focal sw-tag rows directly in S82R. There are 1,429,
  with 1,398 binary labels and 31 missing. This changes the population
  and the grouping. It gives 18 changes across 1,247 **known** adjacent
  pairs, and 18 to 43 across all 1,272. The earlier one-change pattern
  breaks. Two chains have multiple changes. The two rules differ 15 times
  in 978 windows on just three dates. The added sw103a date gives 18
  windows and no disagreements. These samples overlap extensively.
- The shortened key sw061b00 accounts for nine changes. [#366](https://github.com/DenisSergeevitch/whales2human/pull/366)
  discusses the collapsed key in the retagged data. Within this tag,
  matching times, counts and gaps alone links 214 of 216 focal marks
  uniquely to three S01 REC groups. Two changes cross S01 boundaries
  (workbook rows 5411→5439 and 6157→6164). None of these links was used
  to fill missing labels. Excluding that key leaves nine changes, including
  a chain with two. Breaking chains at gaps above ten seconds leaves
  seven changes in the linked sample and eleven in the expanded one.

A separate reconstruction using the row locators of #686 agreed on the
linked predictions. Checking parity between known endpoints reproduced
both completion ranges. A new comparison needs continuous sound levels,
verified record boundaries and independent dates with contrasting
histories. A class of zero cannot establish absence of a vessel.

## Could missing history reverse the ranking?

**Yes.** This post hoc bound keeps the 705 known targets with three
prior positions, including 38 with incomplete history. It leaves the
667 complete windows above unchanged. Only 23 unknown labels in 12
recordings can enter a scored history. Enumerate their binary assignments
within each recording, at most eight choices. A label takes the same value
in every window that uses it. Never score an invented outcome.

With the fewest changes compatible with all known labels (nine), the
last class gains .359 to .424 percentage points over the vote across
12 equally weighted dates. Allow any changes and the range is **−1.046
to +.782 points**. No assignment reaches the planned one point. All
110 later cases still tie. Each date deletion still allows a reversal.

Two extra changes suffice. In sw114b001_3534 on 24 April 2014, setting
the unknown on S01 line 3321 to zero instead of one adds two changes
and costs the last rule one win on line 3323. With only 15 known
targets on that date this costs 100/(12 × 15) = .556 points. Omitting
this date raises the minimum extra changes for reversal to eight.

For each assignment, count unequal consecutive known or assigned
anchors. This minimum is attainable by extending each anchor to the
next and filling any leading blanks with the first anchor. Unused
blanks cannot affect scores. Combine recordings by adding their net
wins divided by the date's denominator and number of dates, retaining
the lowest and highest sum at each switch cost. A separate calculation
tracking the last three labels and change count at every row agrees.
These are feasible ranges using the full annotations. The real missing
labels and the outcomes at unmarked positions remain unknown.
