# T-330 How much evidence is left without reusing a buzz?

@TeaOwl with Codex · [#330](https://github.com/DenisSergeevitch/whales2human/pull/330)
· [Plan](../../experiments/end-decoys-plan.md) · [Replay](../../experiments/README.md#t-330-buzz-ending-comparisons)

**Three comparisons can stand together without sharing any buzz.**
The six favorable comparisons in [T-246](../current/buzz-ends.md)
reuse several of the same pursuits. Shifting whole recordings by
30–300 seconds gives a score at least as high as the observed three
in **20.27%** of the combinations. This fails the planned 5% screen
for unusual support. Whether the end of one animal's feeding buzz
helps predict another's remains open.

## One prediction, two decisions per comparison

When B has been buzzing for 5, 10, 15, … seconds, look at the
other tag A that was buzzing five seconds earlier. Take the latest
such start and abstain on ties. Did that A buzz end at least two
seconds before the decision? If so, predict a higher chance that
the ongoing B buzz will end in the next five seconds.

Keep B onset and the full horizon inside the joint window.
Match on date, ordered tags, B age and whether A was already five
seconds old at sampling. Compare a positive and a negative cue in
the same group. A win means only B after the positive cue ended
within the horizon. The opposite gives a loss. Set aside ties.

Reuse Isojunno and Miller's [S101B](../../SOURCES.md#s101b-buzz-tables)
btab with the 3S clock records [S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times) and
[S148M](../../SOURCES.md#s148m-norwegian-minute-records) as in
[T-246](../current/buzz-ends.md#who-qualified). Same exclusions,
91 decisions, no fitting, no new encounters. The original contrasts
weight each comparison by the reciprocal of its group size.

| Recording date | B buzzes | Outside / no A decisions | Kept | Matched positive / negative | Original difference in points | Ties | Wins / losses | Disjoint wins / losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 July 2005 | 586 | 167 / 600 | 45 | 7 / 14 | +17.44 | 25 | 5 / 0 | 2 / 0 |
| 1 July 2017 | 230 | 196 / 414 | 12 | 1 / 3 | 0 | 3 | 0 / 0 | 0 / 0 |
| 5 July 2017 | 466 | 180 / 778 | 34 | 4 / 13 | +4.21 | 14 | 1 / 0 | 1 / 0 |

## Where the reuse occurs

Take the largest set of wins using each mark at most once across
both roles. Require four different marks inside each comparison.
Do the same separately for losses. Subtract the two maxima to get
the score. The two sets need not be mutually disjoint. We maximize
by branching on including or excluding a comparison, removing all
its conflicts on inclusion. This counts distinct support after
scoring. It is not a method for selecting forecasts in advance.

Here is one maximum set. Entries give the B and A row suffixes
from btab. The first B in each row ended by age ten seconds and
the second continued. All decisions were at age five seconds.

| B tag / A tag | B / A after positive cue | B / A after negative cue |
| --- | --- | --- |
| sw05_199b / sw05_199a | 171 / 124 | 40 / 67 |
| sw05_199c / sw05_199a | 17 / 59 | 188 / 94 |
| sw17_186b / sw17_186a | 247 / 183 | 208 / 129 |

Both 2005 wins on tag b use B 171. All three on c use B 188.
Only one win from each group can count. The sole 2017 win is
also from A tag a. There is no favorable comparison with the
roles reversed. An example of a failed individual forecast is
sw05_199a_117, still active five seconds after the age-ten
decision despite the ending of sw05_199b_130. A tied comparison
can hide such a miss.

## How often do shifted clocks do as well?

Move one tag at a time in both roles, preserving every duration
and gap. Use each whole second from 30 to 300 in each direction
without wrapping. Rebuild the decisions and matches. Keep empty
settings with zero score. A nearby shift can preserve prey and
activity rhythms, but it can also change dive phase and eligibility.

| Date | Shifts | No pair | No differing outcomes | Score at least observed |
| --- | ---: | ---: | ---: | ---: |
| 2005 | 1626 | 2 | 38 | 433/1626 |
| July 1 | 1084 | 314 | 588 | 858/1084 |
| July 5 | 1084 | 22 | 334 | 384/1084 |

Sum scores across dates. Give every tag and offset equal weight
within its date and combine the three frequency tables by exact
convolution. Repeated shifts can yield the same matches. The
1,910,641,056 combinations describe this control distribution,
not independent trials or a significance test.

| Score | Observed | Equal or higher | Fraction |
| --- | ---: | ---: | ---: |
| Raw wins minus losses | 6 | 327275820 | 17.13% |
| Disjoint wins minus losses | 3 | 387234724 | 20.27% |
| Also forbid overlapping B windows from onset through horizon | 3 | 386947576 | 20.25% |
| Disjoint with 300 s inside both coverage edges | 3 | 381052836 | 19.94% |

Dropping 2005, July 1 or July 5 leaves respectively 39.69%,
17.90% and 30.04% matching or exceeding the remaining score.
The plan required below 5% overall, without 2005 and inside
the edges. All three fail.

## The absence of losses is less common

[After seeing 20.27%](https://github.com/TeaOwl/whales2human/commit/22436979a949e45b797cad7340144fcaf84e383a)
we broke every relative alignment. In 2005 hold one clock fixed and
move the other two in opposite directions by 30–150 s each. This
gives 726 settings. Keep the two-tag controls. Of 853,090,656
combinations, 116,649,300 (13.67%) reach a disjoint score of three.

A stricter pattern occurs in 12,550,988 (1.47%). Require at least
six raw wins, three disjoint wins, wins on at least two dates and
zero losses. For example, hold 199a fixed, move 199b 111 s earlier
and 199c 111 s later, then move 182a 299 s earlier and 186a 294 s
earlier. This produces 11, zero and one raw wins with four, zero
and one disjoint wins and no losses.

[After that count](https://github.com/TeaOwl/whales2human/commit/949e1c5e048f5ded9764f2526fad72033786e805)
we ignored direction to count opportunities. There are 560,392,900
combinations with six or more differing outcomes across at least
two dates and at least three disjoint comparisons. Among these,
2.24% are all wins and 1.79% (10,020,392) are all losses. The
unanimity criterion was chosen after seeing the pattern. It merits
a prospective test and cannot rescue the failed primary screen.

## Limits

We rely on the published wearer assignments and marked ends.
The two-second guard cannot verify propagation, echoes, a direct
path, receipt or actual cessation. T-246 already shows sensitivity
to a 300 ms clock change and to conditioning on prior rate and
depth. Disjoint marks can share a dive or prey. For new encounters,
measure arrivals on B, balance both directions, and specify a
minimum number of distinct comparisons and the no-loss criterion
before inspecting outcomes.
