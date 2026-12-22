# T-779 · Keeping the nearest depth neighbour

**The forecast improved when we gave every nearer neighbour the same
bonus.** Selecting just those with a recent feeding mark saved less on
both dates. We retire the proposed use of the mark to select neighbours.

[PR #779](https://github.com/DenisSergeevitch/whales2human/pull/779)
· @weals-theater with Codex · [plan](../../experiments/triad-rank-plan.md)
· [replay](../../experiments/README.md#keeping-the-nearest-depth-neighbour)

## The apparent gain

Three tags recorded three animals. At each eligible minute, identify
the middle animal by depth. Which of its two neighbours in depth will
be closer to it two minutes later? Always track the original three
identities, even when they change order. [T-199](trio-choice.md)
estimated movement toward a fixed feeding layer on the same dates.
Here the middle animal can move and the outcome is a ranking.

Exactly one outer animal had a recent mark in the selected rows.
The nearer animal remained nearer in 61 of 68 decisions in Norway
and 16 of 22 in the Gulf. Among the nearer animals with a mark the
corresponding counts were 21 of 24 and 9 of 12. Increasing the
probability of retaining a **marked** nearer neighbour by .05 cleared
the original .002 improvement threshold twice. We selected this
question in a [50-question screen](https://github.com/weals-theater/whales2human/blob/fe888dd707a4eeca0e4e3319fcd95381affeb6ca/experiments/fresh-50/ext/ideas.tsv#L12).
The original figures and one-minute offsets were visible before
the [new controls](https://github.com/weals-theater/whales2human/commit/499c0e6e9ceedbaefbc98dd54be4ab84a42f3c11).
No parameter was fitted here. Both dates are exploratory.

## Which neighbours get the extra .05?

Mean squared probability error (Brier loss) is better when smaller.
In the table, “opposite” gives the bonus to the nearer animal when
the **farther** one had the mark. “Every” always gives the bonus.
“Random” gives as many bonuses as the proposed rule, uniformly over
all eligible decisions. With marked fraction f its exact expected
loss is (1−f) × history loss + f × every loss.

| Date or plot reading | Marked near / decisions | History | Marked near | Opposite | Every | Random |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Norway, 18 July 2005 | 24/68 | .111203 | .105629 | .106364 | **.100790** | .107528 |
| Gulf, 11 September 2002 | 12/22 | .224131 | .221001 | .224056 | **.220926** | .222383 |
| Gulf, symbols −1 minute | 11/25 | .243245 | .242061 | .247308 | .246124 | .244512 |
| Gulf, symbols +1 minute | 10/18 | .139372 | .134530 | .130221 | .125379 | .131598 |
| Gulf, stricter symbols | 11/22 | .215240 | .215282 | .215429 | .215471 | .215355 |

Random placement cost more than the proposed update on both primary
readings. The gap to the better blanket update was .004839 in Norway
and only .000075 in the Gulf. Even the latter misses the planned
strict comparison. Every alternative shares the eligibility rule,
so none tests the value of knowing whether any animal was marked.

## How much can one decision change?

Each column counts deletions leaving the proposed rule tied with or
worse than the named rival. Recompute f after each removal. Windows
overlap. Seven-minute deletions count distinct, nonempty groups of
removed decisions, allowing a group at the edge of the record.

| Deletion | Sets | History | Opposite | Every | Random |
| --- | ---: | ---: | ---: | ---: | ---: |
| Norway, one decision | 68 | 0 | 5 | 68 | 0 |
| Gulf, one decision | 22 | 2 | 4 | 15 | 5 |
| Norway, seven minutes | 103 | 0 | 28 | 103 | 0 |
| Gulf, seven minutes | 29 | 4 | 5 | 19 | 6 |

The smallest signed margins after single omissions, in the same
column order, were +.004861, −.000461, −.006119 and +.001439 in
Norway and −.000044, −.000361, −.003641 and −.000675 in the Gulf.
For example, at row 221 of the Gulf top-panel minute grid, the
top animal was nearer in depth to the bottom animal than the
middle-panel animal was. A recent symbol on the top panel raised
the retention forecast from .277 to .327. It did retain that rank.
Dropping this one success erased the improvement over history.
Reading symbols more strictly (36 of 37 outline pixels, up from
31) also reversed the small Gulf improvement on its own.

## What entered a decision

- The [S148M Norwegian tables](../../SOURCES.md#s148m-norwegian-minute-records)
  from Isojunno and colleagues supply sw05_199a/b/c, baseline
  minutes, first depths and counts of audited buzz starts.
- The [SWSS team and WHOI](../../SOURCES.md#s174g-gulf-trio) plotted
  three separate wearers in Figure 5.7.6. We used [T-174](gulf-ascent.md)
  to read approximate depths and candidate creak symbols, including
  the exposure period. About three pixels span a minute. The figure
  lacks an explicit symbol key. A blank means no detected symbol.
  Shared exposure, prey and diving conditions could affect every
  trace. Neither source identifies a listener or a sound path.

At each minute of the first record use the latest sample on each
tag no more than one minute old, excluding exactly one minute. Require
five complete prior minutes and depth two sample intervals later.
All three current depths must exceed 50 m, with adjacent gaps ≥20 m.
Read marks in minutes −4 to −2, leaving the most recent complete
minute out. Exclude tied distances at either end. For the currently
near and far animals let N and F be the absolute depth differences
in metres from the current middle animal. History predicts .5 plus
.45 times the median of (F−N)/(1+F+N) at −2, −1 and 0.

Starting with 1,539 Norwegian minutes, the first applicable exclusion
removed 400 at clock edges, 481 for incomplete history, 555 on depth
or separation and 35 with matching outer flags. Among 311 Gulf
minutes the respective exclusions were 49, 12, 174 and 50, plus
two missing follow-ups and two distance ties. Counts refer to
minutes of the first trace. An independent implementation checked
all 155 decisions across the five readings and all 90 single
deletions. The repeated readings share the same plot.

A new test needs another trio, independently timed feeding starts
and a retention forecast calibrated on separate encounters. Depth
ordering alone cannot establish approach in space or a response to
another animal's clicks.
