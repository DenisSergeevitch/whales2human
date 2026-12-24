# Should a new start push back the second click?

**Retire the 10 ms adjustment.** When a second series started in the
opening gap of the first, the extra wait made 61 of 100 forecasts worse.
Giving each of seven dates equal weight, the mean absolute error went
from **82.82 to 83.26 ms**. At the same elapsed time in matched openings
without a marked entrance, adding the same 10 ms helped by **0.34 ms**.
The difference between these gains is sensitive to two disputed clicks.

[T02](../current/shared-rhythm.md) · [#1703](https://github.com/DenisSergeevitch/whales2human/pull/1703)
· @Dmitlaw with OpenAI Codex · [First plan](https://github.com/Dmitlaw/whales2human/blob/ce63f1ffe7b4435560b5972505ed39cff56edde4/experiments/second-click-delay/plan.md)
· [Rules and additions before scoring](../../experiments/second-click-delay/plan.md)
· [Replay and checks](../../experiments/README.md#second-click-after-an-entrance)

## The comparison

B starts a coda, a short group of clicks. Another
series, A, begins 25–500 ms later, before B's second mark. B is labelled
focal on the recorder and A nonfocal. B1 and B2 denote B's first and
second marks. Should we now expect B to wait longer? [#439](lone-arrival.md) and [#448](interleaved-start.md) had A
start first. [#1344](entry-half.md) and [#1532](gap-payback.md) already
knew B's second mark. Here we issue at A's **first** mark.

Long openings give A more time to enter. Suppose B's recent openings
took 200 ms but we are already 240 ms into this one. Predicting a later
click might help even if we invented the cue. We therefore compare with
another opening still waiting at exactly 240 ms, in the same recording,
with a similar recent pace. We prefer similar start counts from both
roles in the preceding five seconds. We apply the same adjustment there.
Unmarked calls may still have occurred.

Use the median of B's last one to three opening intervals in 30 s,
raised to the time already elapsed. Predict that time or 10 ms later.
Gain is how much the adjustment reduces absolute error. **Contrast**
subtracts the control gain from the real gain. A positive contrast alone
can mean that both forecasts got worse. The plan required at least 20
pairs on four primary dates and retired the adjustment for either a
nonpositive real gain or a nonpositive contrast. Both were negative.

## What happened on each date

All errors and gains are in ms. Wins and losses compare the adjustment
with history on real entries. There were no ties in those comparisons.
Each line pools its pairs. The bold totals first average within the
[specified groups](../../experiments/second-click-delay/plan.md#recordings),
then give groups equal weight. Dates up to three days apart stay together.

| Recording date | Pairs | Wins / losses | History error | Added wait error | Gain | Control gain | Contrast |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | 2 / 1 | 156.98 | 150.55 | +6.43 | +3.33 | +3.10 |
| 2014-04-24 | 2 | 1 / 1 | 6.39 | 10.35 | −3.96 | −4.07 | +0.11 |
| 2014-04-29 | 1 | 1 / 0 | 345.98 | 335.98 | +10.00 | +10.00 | 0 |
| 2015-03-02 | 50 | 17 / 33 | 27.40 | 30.49 | −3.09 | −2.76 | −0.33 |
| 2015-03-19 | 6 | 0 / 6 | 17.02 | 26.99 | −9.97 | −3.08 | −6.89 |
| 2015-03-26 | 29 | 14 / 15 | 15.01 | 15.36 | −0.34 | +1.61 | −1.95 |
| 2015-03-31 | 9 | 4 / 5 | 10.94 | 13.10 | −2.16 | −2.63 | +0.47 |
| **Primary, 7 groups** | **100** | **39 / 61** | **82.82** | **83.26** | **−0.44** | **+0.34** | **−0.79** |
| 2015-04-07 | 0 | — | — | — | — | — | — |
| 2015-04-10 | 3 | 0 / 3 | 4.31 | 14.31 | −10.00 | +5.62 | −15.62 |
| 2016-04-12 | 4 | 2 / 2 | 6.54 | 9.56 | −3.01 | −5.00 | +1.99 |
| 2016-04-24 | 1 | 1 / 0 | 8.10 | 1.90 | +6.19 | −9.78 | +15.97 |
| 2016-05-12 | 2 | 1 / 1 | 6.01 | 6.95 | −0.94 | 0 | −0.94 |
| 2016-05-13 | 2 | 0 / 2 | 10.53 | 20.53 | −10.00 | −10.00 | 0 |
| **Later, 4 groups** | **12** | **4 / 8** | **6.81** | **9.88** | **−3.07** | **−3.54** | **+0.47** |
| 2018-05-20 | 6 | 1 / 5 | 138.10 | 142.88 | −4.78 | −8.83 | +4.05 |
| 2018-05-23 | 1 | 1 / 0 | 52.27 | 42.27 | +10.00 | +9.07 | +0.93 |
| **May, 1 group** | **7** | **2 / 5** | **125.84** | **128.51** | **−2.67** | **−6.28** | **+3.61** |

In the primary sample the adjustment helped controls 45 times and hurt
55 times. Real gains exceeded control gains 23 times, tied 45 and fell
short 32. Flipping the signs of the seven date contrasts gave **86/128**
sums at least as large as observed. This checks symmetry, with few dates
and possible repeated animals. Dropping one date gave −1.43 to +0.23 ms.
Without March 2, which supplied half the pairs, the contrast was −0.86.
Without March 19 it was +0.23. A single pair on April 29 has the same
date weight as all 50 on March 2. That one pair raises both mean errors
but adds zero contrast. The later deletion range was −4.70 to +5.83 ms.
May has no second group for this check.

## Why an apparent win can mislead

- **Already late.** In [S19A](../../SOURCES.md#s19a-retagged-deployment)
  row 3515, B's recent median was 71.25 ms. A (3516) entered at
  87.10 ms and B2 came at 433.08 ms. Adding 10 ms won. Control 3513
  gave exactly the same win. In all nine pairs already due on either
  side, real forecasts improved seven times and controls improved nine
  times. Real gain was +6.02 against +10.00 ms. In the 91 pairs still
  ahead of both deadlines it was −3.62 against −4.78 ms.
- **A miss with time to spare.** At B row 90, A row 91 entered at
  79.00 ms. B2 arrived at 374.94 ms, ahead of the 412.73 ms forecast.
  The adjustment added 10 ms of error while saving 10 ms
  on control 109. Rows 116/117 with control 114 gave the opposite
  contrast in the same recording. Source lines count the header as 1.
- **Competing marks.** Eight primary pairs raised at least one flag.
  Five had a mark near A1, three near real B2 and one near control B2.
  One had similar A and B gaps and one a possible duplicate focal credit.
  Flags overlap. Excluding them gave −0.26 ms real gain and +0.66 ms
  contrast in 92 pairs. Applying both screens gave −3.40 and +1.77 in
  85. In the later and May samples one pair each was flagged. Real gains
  after screening were −2.70 and −1.44 ms.
- **Shared histories.** Both recent start counts matched exactly in
  84/100 primary pairs. Mean differences in A and B counts were −0.10
  and −0.055 and the median pace predictor differed by −0.69 ms on
  average, weighted by date. The 100 controls used 88 distinct rows.
  Across both sides there were 174 B rows. Forbidding repeated targets
  left 78 pairs, −0.36 real gain and −1.04 contrast. A later control
  can include the real target in its own history. Rematching only to
  earlier starts gave 79 pairs, −1.83 gain and +0.83 contrast. All 79
  control second clicks came before the real opening.

## Checks chosen after seeing the results

Three real B2 marks followed A1 by **0.0500, 0.0395 and 0.0583 ms**
(S19A rows 1350/1351, 1353/1354 and 1930/1931). In each pair the two
marks have identical positive within-click pulse intervals in the table.
[#287](../current/young-tilt.md#why-only-two-juvenile-openings) describes
the first two. All 3,933 S19A starts fall on a 0.1 ms grid. The printed
order is fragile. Counting or dropping each pair with all other decisions
fixed gave eight readings. The contrast ranged from **−0.79 to +0.24 ms**,
turning positive when both March 19 pairs were removed. The real gain
stayed negative (−0.45 to −0.39 ms). We cannot tell whether these were
separate arrivals. Omitting both dates with the same focal label FORK
(March 19 and 26) gave **+1.44** real gain and **+0.67** contrast on
65 pairs. We cannot separate the repeated label from date effects.

Restoring the three [S01 sections](../current/quiet-recruit.md#correction-sw061b00-split-into-its-s01-sections-post-hoc)
behind `sw061b00` by exact tag and start time (74, 724 and 40 rows)
changed no primary pair, score or flag. The largest May error came from
`sw140b_Coda_25` row 52, which [overlaps a second focal row](may-opening.md).
Omitting just that target lowered history error to 23.26 ms and delay
error to 28.04 ms in six pairs. The adjustment still lost.

**Could another fixed delay have met the 1 ms real gain requirement?**
Even with hindsight the most it could save on these fixed pairs was
**0.513 ms** in the primary panel, **0** later and **0.346 ms** in May.
For each B2 subtract its history forecast. The weighted median of these
residuals, floored at zero, minimizes absolute error for a common
nonnegative shift. Weight each pair by the reciprocal of its group size,
with groups weighted equally. The [audit](../../experiments/second-click-delay/audit.py)
also checks every breakpoint. This bound uses the answers and applies
only to these pairs, forecasts and weights.

## Coverage and attribution

| Count in order | Primary | Later | May |
| --- | ---: | ---: | ---: |
| Records used / with pairs | 101 / 30 | 39 / 7 | 17 / 4 |
| Selected series / reconstructed marks | 2,462 / 14,004 | 490 / 2,639 | 399 / 2,243 |
| B starts | 955 | 172 | 228 |
| No prior opening or unclear history | 99 | 31 | 26 |
| Another mark within 2 ms of B1 | 20 | 4 | 0 |
| No new A start listed by 500 ms | 678 | 102 | 186 |
| First entrance too early | 5 | 1 | 2 |
| B2 already marked by A1 | 51 | 21 | 7 |
| Issued / unmatched / missing B2 | 102 / 2 / 0 | 13 / 1 / 0 | 7 / 0 / 0 |
| Matched pairs | 100 | 12 | 7 |

Of 3,933 S19A rows, 157 had blank focal status and 824 were on omitted
views, including April 1 next to March 31. Three interval lists ran
short but retained the opening. Of 758 May rows, 359 on ten worksheets lacked roles or
had disputed attribution. The [plan](../../experiments/second-click-delay/plan.md)
names the selected views and exclusions. This was exploratory. The later
and May groups are separate recordings already used by the project.
They give a check across dates with little precision.

The Dominica Sperm Whale Project collected the recordings. We used
Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
reannotation, Gubnitsky, Mevorach, Gero, Gruber and Diamant's
[S04](../../SOURCES.md#s04-may-recordings) worksheets, and Sharma et al.'s
[S01](../../SOURCES.md#s01-dominica-dialogues) dialogue labels for the
section audit. Codex wrote the plan, scorer, report and separate recount.
The recount started from A rows, masked each candidate after its own
deadline and recovered all 122 issued decisions, including the three
unmatched entries, and all 119 paired gains.

B is the focal annotation and A any other annotated series. Marking a
start may itself require later clicks. We measured arrivals on one
recorder per pair. We had no independent estimate of movement or
sound paths. Neither two callers nor tag attachment is established.
The tables leave echoes, recording and filtering delays and travel
time to a listener unresolved. No claim follows about hearing or the absence of a response.
A decisive test needs fresh continuous recordings with synchronized
locations, independently assigned clicks and an entrance that reaches B
before its expected beat.
