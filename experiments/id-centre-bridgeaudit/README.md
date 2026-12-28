# The paired dates retain one extra movement peak in 30 pairs

[Plan](plan.md) · [Calculation](audit.py) · [Every group deletion](scores.csv)

The five dates in [#3241](https://github.com/DenisSergeevitch/whales2human/pull/3241)
can reach **at most 30 of the 54 matched pairs** in
[#1889](../../theories/current/double-jolt.md). Those dates alone cannot meet
the original minimum of 50 pairs in six groups. Selecting dates with a
second catalogue leaves the direction sensitive to weighting and the day
removed. We have no independent emitter labels in these summaries.

| Dates included | Dates / groups | Pairs | Double peaks / normal peaks | Pooled difference (pp) | Equal groups (pp) | Equal groups 3 s earlier (pp) |
|---|---:|---:|---:|---:|---:|---:|
| Original | 11 / 9 | 54 | 22 / 16 | +11.11 | +26.11 | +4.35 |
| Paired panel | 5 / 4 | 30 | 11 / 10 | +3.33 | +18.75 | +13.33 |
| Outside panel | 6 / 5 | 24 | 11 / 6 | +20.83 | +32.00 | −2.83 |
| Panel dates with shared stretches | 4 / 3 | 25 | 8 / 9 | −4.00 | +11.67 | +4.44 |
| Panel dates with an edge assignment | 3 / 2 | 22 | 7 / 8 | −4.55 | +17.50 | −10.00 |

The five dates clear the five-point equal-group margin. Their pooled
difference turns negative without 2 March (−3.85 pp) or 19 March (−4.00 pp).
The equal-group difference stays positive (+8.33 to +30 pp) but falls
below the earlier control without 2 March. On dates with shared stretches,
removing 2 March also reverses the equal-group sign (−7.50 pp). The original
result includes +17.78 of its +26.11 points from outside the panel. Among
all 126 four-group subsets, 39 have an equal-group mean at or below the
paired one. This describes selection, with no random sampling assumption.

## Where a join can fail

| Date | Panel tags | #1889 pairs on date | Shared stretches / edge assignments in #2470 |
|---|---|---:|---:|
| 2014-04-29 | 119a/b | 3 | 1 / 0 |
| 2015-03-02 | 061b/c | 4 | 2 / 2 |
| 2015-03-19 | 078a/b | 5 | 0 / 0 |
| 2015-03-31 | 090a/b | 8 | 3 / 3 |
| 2015-04-01 | 091a/b | 10 | 3 / 2 |

[#1889's panel](../double-jolt/run.py) includes 078c and only 061b on
their respective dates. [#1338](../click-maker/output.txt) has a stretch
on 078c/d, whereas [#2470](../../theories/failed/click-motion.md) has none
on 078a/b. Never join these by day alone. All rows here include every
#1889 pair on the indicated dates, regardless of tag or time. The nested
rows describe date composition. A shorter link in #3241 need not meet
#1338's stretch criterion. Actual gap overlap is unknown. The 091a sensor
step also needs the original clock correction before any event comparison.

Both mark lists derive from S429C. The edge vote uses those same lists,
and movement already supplies the outcome. A third animal or echo remains
possible. [#1370](../../theories/current/click-maker.md) demonstrated false
assignments on planted third sources. Norway's [regular-click intervals](../click-imprint/intervals.md)
reuse the recordings there and cannot adjudicate these Dominica dates.
Testing identity needs blinded, synchronized direct arrivals and directional
evidence allowing neither wearer. We scored no centre marks, recipients or
responses. No new encounter was consumed.

## Check

By hand the paired differences in peak counts are 0, +2, +2, 0, −3.
The four group rates in twentieths are 0, 10, 8, −3, versus 0, 0, 20,
12, 0 outside. Thus 15/80 in the panel and 47/180 overall. March 31 and
April 1 remain together, as do April 7 and 10. The CSV reports fractions,
with omission codes YYDDD for the first day of each group. Blank means
no omission. Contributions use the original denominator of nine groups.

From repository root, with upstream commit `134c8a46e` available (the two input files are byte-identical to the planned revision), run
`python3 -IB experiments/id-centre-bridgeaudit/audit.py`. Standard output
recreates the CSV. Standard error gives the subset count. The audit uses
published aggregates by @weals-theater and @Shalimov04 only. Underlying
[S06](../../SOURCES.md#s06-depth-and-posture) by Jacobs et al. and the
Dominica Sperm Whale Project and [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
from Tiago A. Marques and the original tag teams. No primary records used.
