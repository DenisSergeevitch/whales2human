# T02 · When does the wearer start another click series?

**Inconclusive.** Knowing how recently a different voice began improved
the average forecast on three transfer dates. One date got worse.
The gain on seven development dates was less than a third of the
minimum we set. The idea of a short wait after the other voice entered
also ran against the fitted pattern.

## What the clock knows

Start with a series assigned to the tag wearer B. Suppose we know B will
start another series in (0.5, 6] seconds. Which quarter-second will it
fall in? At each tick while waiting, update the chance of a return in
the next quarter-second. The last bin gets the remaining probability.
The product of the survival probabilities and the final bin probability
scores one whole return. Lower cost in bits is better.

Both forecasts know how long B took last time, B's clicks so far,
elapsed time and recent activity of both roles, including **how many**
new entries A has made since B started. Only one knows **how recently**.
A pools non-wearer roles. These are local annotations from the original
teams, assigned independently of this score. The clock cannot distinguish
a new partner from the same partner. It cannot predict whether B will
return at all.

See the [plan and revisions](../../experiments/return-clock-plan.md)
and [replay](../../experiments/README.md#return-clock). This is a timing
test related to [W03](../../discoveries/paired-starts.md), [#5](https://github.com/DenisSergeevitch/whales2human/pull/5)
and [#10](https://github.com/DenisSergeevitch/whales2human/pull/10).
There is no selection on an A start. The target differs from the
[shared pattern change](shared-rhythm.md).

## Two-tag correction

Use these estimates in place of the original run below. The
[maintainer](https://github.com/DenisSergeevitch/whales2human/pull/19#pullrequestreview-6430903407)
identified 30 disputed trials. I previously selected one view before
checking other tags. Following [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
and [#66](https://github.com/DenisSergeevitch/whales2human/pull/66),
compare all role-1 series on different [S01](../../SOURCES.md#s01-dominica-dialogues)
tags on the same day, with the same length ≥4 clicks and every gap
within 2 ms. Flag both rows before choosing the recorder. This gives
47 candidate links touching 90 rows. Multiple matches and chance
coincidences are possible. An unflagged role still need not be the wearer.

Keep each timeline intact. Abstain on 27 of 41 April 29 trials and
three of 20 March 31 trials for contested anchors or returns. Checking
every B start in the eight-second count history adds zero further
exclusions. For example, sw090b 2379/2382/2384 match sw090a
2093/2096/2098. Both 2379 → 2382 and 2382 → 2384 are out. No
replacement interval spans them. Refit all folds and both pooled models
without those windows. The 133 transfer rows, feature construction and
thresholds are fixed. These outcomes have already been seen.

| Date | Returns | Steps | Counts and B history, bits | Add A timing, bits | Saved | Brier per step, before → after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 19 | 308 | 3.33429 | 3.31436 | +.01993 | .04360 → .04357 |
| 2014-04-24 | 17 | 273 | 3.44866 | 3.51626 | −.06760 | .04722 → .04784 |
| 2014-04-29 | 14 | 191 | 3.30447 | 3.35069 | −.04622 | .05494 → .05554 |
| 2015-03-02 | 262 | 3,742 | 3.62243 | 3.62657 | −.00415 | .05134 → .05132 |
| 2015-03-19 | 38 | 555 | 3.80312 | 3.78574 | +.01738 | .05122 → .05116 |
| 2015-03-26 | 126 | 1,922 | 3.57632 | 3.55774 | +.01858 | .04874 → .04858 |
| 2015-03-31 | 17 | 281 | 3.36328 | 3.30085 | +.06243 | .04268 → .04171 |
| **Development** | **493** | **7,272** | **3.49322** | **3.49317** | **+.00005** | |
| 2016-04-12 | 16 | 275 | 3.40774 | 3.34150 | +.06623 | .04228 → .04130 |
| 2018-05-20 | 75 | 1,074 | 4.03056 | 3.98892 | +.04164 | .05869 → .05841 |
| 2018-05-23 | 42 | 659 | 3.89025 | 3.91639 | −.02614 | .04902 → .04952 |
| **Transfer** | **133** | **2,008** | **3.77618** | **3.74894** | **+.02724** | |

The development gain nearly vanishes. It ranges from −.01035 to
+.01133 bits when deleting a test date. Transfer gains range from
+.00775 to +.05394, with 11, 36 and 24 individual wins by date.
The May 20 workbook example at 3.2833 s now costs 4.569 → 3.846
bits. The miss at 3.3211 s costs 6.709 → 7.417. Shift mean −.01948,
tail .012. The 100 ms guard leaves −.00186 on 471 development and
+.02688 on 131 transfer returns. The 250 ms exclusion leaves +.03246
on 120 transfer returns. The phase control gives −.00234 and +.02280,
the latter falling to −.00052 without April 2016. The 2 ms delay gives
+.000055 and +.027247. The shortest age coefficient remains positive
(+.638). The original verdict stands.

Independent integer matching and a Newton refit recovered all 626 trials
and 9,280 steps, with maximum individual cost difference below .000020
bits. The original replay matches the previous revision byte for byte.

## Original results before the two-tag check

Leave out each entire [S01](../../SOURCES.md#s01-dominica-dialogues)
date in development. Fit once on all seven to score the remaining
dates. Equal date weights within each set. No tuning on transfer.

| Date | Returns | Steps | Counts and B history, bits | Add A timing, bits | Saved | Brier per step, before → after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 19 | 308 | 3.3481 | 3.3274 | +.0207 | .04397 → .04393 |
| 2014-04-24 | 17 | 273 | 3.4276 | 3.5004 | −.0728 | .04704 → .04771 |
| 2014-04-29 | 41 | 605 | 3.1671 | 3.1747 | −.0076 | .04765 → .04771 |
| 2015-03-02 | 262 | 3,742 | 3.6544 | 3.6541 | +.0003 | .05156 → .05147 |
| 2015-03-19 | 38 | 555 | 3.8356 | 3.8231 | +.0125 | .05198 → .05201 |
| 2015-03-26 | 126 | 1,922 | 3.5677 | 3.5476 | +.0201 | .04871 → .04853 |
| 2015-03-31 | 20 | 337 | 3.4029 | 3.3352 | +.0677 | .04203 → .04103 |
| **Development** | **523** | **7,742** | **3.4862** | **3.4804** | **+.0058** | |
| [2016-04-12](../../SOURCES.md#s19a-retagged-deployment) | 16 | 275 | 3.3912 | 3.3203 | +.0709 | .04215 → .04109 |
| [2018-05-20](../../SOURCES.md#s04-may-recordings) | 75 | 1,074 | 4.0489 | 4.0069 | +.0421 | .05895 → .05872 |
| [2018-05-23](../../SOURCES.md#s04-may-recordings) | 42 | 659 | 3.9147 | 3.9411 | −.0265 | .04947 → .04997 |
| **Transfer** | **133** | **2,008** | **3.7849** | **3.7561** | **+.0288** | |

The update won 11/16, 39/75 and 22/42 returns. On 20 May, sheet
`sw140b_Coda_11`, rows 4 → 5 (3.2833 s), cost fell from 4.612 to 3.864
bits. On the same date, `sw140b_Coda_25`, 54 → 56 (3.3211 s), it rose
from 7.185 to 7.954. On 23 May, `sw143a_Coda_5`, 4 → 7 (5.4139 s),
it rose from 6.105 to 6.672. More wins can still mean worse forecasts
when the misses are costly.

- Removing each held-out date from the averages gave −.0045 to +.0189
  bits in development and +.0078 to +.0565 in transfer. Dropping the
  largest date gave +.0068 and +.0222 respectively. Only three transfer
  dates. Adjacent forecasts share calls. The 2,008 ticks are no sample
  of independent experiments.
- Rotating A starts inside each recording's first-to-last B span
  (outside starts fixed) gave −.02053 bits on average, with 9 of 999
  draws at least as high as observed, add-one tail .010. This disrupts
  shared bouts as well as local timing. It cannot distinguish them.
  Excluding returns within 100 ms after A left +.02845 bits on 131.
- The [original plan](https://github.com/vezmenov/whales2human/blob/4781212adba898a419b3c73e65a14fd94a175a01/experiments/return-clock-plan.md)
  required ≥.02 bits in **both** sets and improvement on **every**
  transfer date, among other checks. Both conditions missed.

## Original phase controls

After seeing the scores we projected the A entries in B's previous
interval forward with B's last period. Adding this clock to **both**
forecasts left only +.00236 bits in development and +.02445 in
transfer. Without 12 April, the adjusted gain was −.00036. Removing
all returns with an A onset within 250 ms on either side left +.03464
bits on 120 with the original models. This uses future marks only for
a sensitivity check.

The fitted increase in log odds was largest for A age below 250 ms
(+.663 relative to no recent entry). In these ticks, the observed
next-bin returns vs counts-only and updated expectations were 2/8
(.93 and 1.15), 8/46 (7.05 and 9.46) and **0/13** (1.36 and 1.91).
There is little evidence here for a general delay after an entry.

## Original selection and limits

Of 27 launch sheets, omit eight without complete binary roles and two
flagged in the plan, 359 rows in all. Never bridge recording boundaries.
Use the seven launch development dates only, one tag each. The 2016
deployment is absent from S01. Existing analyses, including
[#3](https://github.com/DenisSergeevitch/whales2human/pull/3), and
prior work on May mean this is exploratory. Count all ten dates as used.

| Set | Records | Series | Clicks | B starts | Contested anchor or return | No recent B | Missing or late return | ≤0.5 s | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 101 | 2,453 | 13,891 | 860 | 37 | 158 | 142 | 0 | 523 |
| Transfer | 31 | 533 | 2,902 | 275 | 0 | 71 | 71 | 0 | 133 |

The ±2 ms competing-mark screen removed 26 and 3 A entries.
It applies to the anchor and target, with the original B history
retained. A separate reconstruction using direct mark searches and
Newton updates found all 656 returns and 9,750 steps. Maximum absolute
difference in individual costs was below .000015 bits. One development
tick was within the 2 ms screening window of an A entry. Delaying A
reports by 2 ms changed one development tick and zero transfer ticks,
giving +.00585 and +.02882 bits. This is a calculation check.

Recorder arrivals and retrospective annotations cannot establish direct
paths, travel times, hearing or when B prepared to start. Timing precision
varies by release. A missing mark does not establish silence. The next
test needs unused dates with continuous audio on paired tags. Confirm
direct arrivals at B before scoring, measure B's movement and estimate
shared tempo from independent earlier audio. Keep the date and gain
criteria fixed.
