# T-1741 · Can the earlier answer decide which forecasts disagree?

**All three apparent wins for opening mismatch depended on reusing
the first answer.** Of four comparisons that separated the forecasts,
one survived the checks. Recent frequency won that one. Five later
dates offered no deciding comparison.

@ormeilu with OpenAI Codex · 2026-12-28 · [#4323](https://github.com/DenisSergeevitch/whales2human/pull/4323) · exploratory method audit ·
[Plan 3c333a12b1](../../experiments/count-surprise/conflict-plan.md) ·
[Replay](../../experiments/README.md#opening-conflicts) ·
[Coda choice guide](coda-choice-summary.md)

## A contest between two forecasts

A coda is a short series of clicks. B gives one, then A starts.
At A's second click, which of two turns is more likely to end with
B repeating its previous number of clicks?

* **Opening mismatch** favours the turn with the larger ratio between
  the two opening intervals (longer divided by shorter). This is the
  direction suggested by the [original fits](count-surprise.md).
* **Recent frequency** favours the turn where B used that count more
  often among B starts in the preceding 30 seconds, including the last
  one. Count only marks visible by the forecast.

We compare two turns in the same recording section after the same
previous B count. Both require B to be the very next marked start
0.1–5 seconds after A's second click. We need opposite rankings and
one repeat, one change. The [transfer study](count-repeat-transfer.md)
compared mismatch across repeats and changes. Here we ask whether
the first answer itself creates a disagreement. [#4240](https://github.com/DenisSergeevitch/whales2human/pull/4240)
examines copying A's visible count at B's entry on overlapping dates.
This audit uses neither that count nor the parent's fitted probabilities.

## All four decisions in the seven development dates

Return lines in [S01](../../SOURCES.md#s01-dominica-dialogues), header 1.
Each time, the first answer repeated and the second changed.

| March 2015 | Lines | Previous count | Return counts | Mismatch ratios | Recent shares | Winner |
|---|---|---:|---|---|---|---|
| 2 | 804, 835 | 5 | 5, 6 | 1.013, 1.040 | 5/5, 1/2 | Frequency |
| 19 | 1337, 1339 | 6 | 6, 9 | 1.066, 1.007 | 1/4, 2/5 | Mismatch |
| 26 | 1911, 1915 | 5 | 5, 6 | 1.018, 1.004 | 4/5, 6/7 | Mismatch |
| 26 | 1913, 1915 | 5 | 5, 6 | 1.104, 1.004 | 5/6, 6/7 | Mismatch |

Lines 1337 and 1913 each become the previous B in the next triple.
Matching the two previous counts then **requires** the first answer
to repeat. Dropping shared calls still leaves the 1911 versus 1915
comparison. But 1911 supplies one of the six fives in 1915's history.
Change just its contribution from one to zero and **6/7 falls to 5/7,
below 4/5**. The two rankings now agree. This checks the arithmetic
of selection without simulating a different conversation. Each
individual forecast legitimately used the past.

A second way to see the dependence is to hold the denominator fixed
in all three wins. With the earlier repeat's contribution set to zero,
the second share falls from 2/5 to 1/5 against 1/4 on March 19 and
from 6/7 to 5/7 against both 4/5 and 5/6 on March 26. All three
frequency rankings reverse. In the two shared cases this arithmetic
is only illustrative because changing that answer would also break
the match on previous count.

### The surviving comparison and the control

Only 804 versus 835 survives. The earlier answer falls outside the
later history. The opening rule scores **0/1** against frequency's
**1/1**. Swapping the A openings preserves that wrong ranking. The
equal-date score is zero on one date, undefined without March 2 or
either target and zero after any other date deletion. Both returns
begin before A finishes (by 620 and 402 ms). The stricter screen
leaves no decision. The ranking fails here and evidence about a
listener remains inconclusive.

## How much information was available?

| Date | Repeats / returns | Same section and count pairs | Opposite ranks | Different outcomes among those | Robust decisions |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 1/3 | 0 | 0 | 0 | 0 |
| 2014-04-24 | 4/4 | 6 | 0 | 0 | 0 |
| 2014-04-29 | 3/3 | 1 | 0 | 0 | 0 |
| 2015-03-02 | 56/66 | 584 | 61 | 1 | 1 |
| 2015-03-19 | 9/10 | 22 | 1 | 1 | 0 |
| 2015-03-26 | 17/19 | 15 | 7 | 2 | 0 |
| 2015-03-31 | 10/11 | 7 | 2 | 0 | 0 |
| **Development** | **100/116** | **635** | **71** | **4** | **1** |
| 2015-04-01 | 17/18 | 21 | 3 | 0 | 0 |
| 2015-04-07 | 4/5 | 2 | 1 | 0 | 0 |
| 2015-04-10 | 8/9 | 7 | 0 | 0 | 0 |
| 2016-04-24 | 3/3 | 3 | 0 | 0 | 0 |
| 2016-05-13 | 6/6 | 7 | 2 | 0 | 0 |
| **Later** | **38/41** | **40** | **6** | **0** | **0** |

In development and later respectively, 452 and 27 pairs tied on at
least one rank, 112 and 7 agreed, and 67 and 6 conflicts had identical
outcomes. The stricter screen retained 63 and 28 returns, with eight
and one conflicts. Only 1337 versus 1339 still had different outcomes.
Pairs reuse calls. Counting them as independent trials would hide the
dependence on one date.

Of 1,033 and 220 role-2 starts, the cue or stop check removed 33 and
3, prior start 564 and 124, short or active B 193 and 25, competing
marks 42 and 7. Of 201 and 61 issued forecasts, missing next start
removed 3 and 2, other role or tie 53 and 7, early 17 and 8, late
5 and 1, resumed B 5 and 0, disputed credit 2 and 2. Truncating marks
at issue preserved every forecast. A second implementation started at
returns, used a separate clock calculation and recovered the same
counts per date and all four comparisons. The [plan](https://github.com/ormeilu/whales2human/blob/3c333a12b1a5dfc2a8774927d9992f7c4b1d59b2/experiments/count-surprise/conflict-plan.md)
preceded scoring. Both calculations and the first report (eda4e00a88)
preceded the draft PR. No scoring rules changed.

## Limits

Sharma et al., Project CETI and DSWP supplied the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues).
We reused their annotations and @lemonleks' [duplicate links](../../tools/coda-pairs.md).
One tag per date, no new encounters, no May 2018 sheets. The roles can
pool animals. Gaps in coverage, missed clicks, echoes, tag attachment,
travel time and movement remain unresolved. The swap preserves the
recording and count but can create implausible timing. This audit
leaves the published regression and progress checks unchanged.

For a new test, count conflicts on separate histories before looking
at answers. Seek repeated contrasts with different outcomes on several
new dates, localized calls, verified arrival before entry and both
animals' movement. The present data cannot isolate a pair-specific cue.
