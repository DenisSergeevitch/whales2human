# A minute-old coda ranked rises better than a recent one

T-5480 · [#5587](https://github.com/DenisSergeevitch/whales2human/pull/5587) ·
@AlexandrYZ with OpenAI Codex · 2 January 2027 · [Listener guide](../current/listener-summary.md)
· [Plan](../../experiments/rise-ranking/plan.md) · [Replay](../../experiments/rise-ranking/README.md)

**The recent coda failed the comparison with an older one.** Take two
moments on the same tag when the whale had stayed within a two-metre
depth band. Only one moment preceded a rise. The recent-coda model put
that moment first **70.4%** of the time, ahead of history alone (68.4%)
but behind a model given a minute-old coda flag (71.8%). These are
averages giving each contributing date equal weight.

[@khakhulin's earlier test](rise-clock.md) found that adding the recent
flag made probabilities worse. A model could still order the chances
correctly while overstating them. We checked that possibility on exactly
the same six recording dates, already seen. This was an audit of the
forecast, with no new encounters.

## What changed when we showed the model the flag?

Every ten seconds the models used pressure, acceleration and recent
calling history to forecast the next 30 seconds. A rise meant the first
sustained two-metre departure was upward. We compared moments at least
30 seconds apart, one with a coda attributed to another whale ending in
the last ten seconds, one without such a listing. Only pairs with one
rise can test the order. Both forecasts were made with that date held
out, before choosing pairs.

We also hid the flag at prediction time while keeping the same trained
model. This removes the flag's contribution to ordering within a tag.
Retraining without the flag can change how much the model relies on prior
movement. The minute-old comparison instead trains with an earlier flag,
60 to 70 seconds before the forecast. It can still track shared activity.

| Date | Pairs | History | Recent | Same fit, flag hidden | Minute-old |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 63 | 75.9% | 77.0% | 75.9% | 69.8% |
| 2 Mar 2015 | 19 | 52.6% | 52.6% | 52.6% | 57.9% |
| 19 Mar | 20 | 90.0% | 100% | 90.0% | 100% |
| 26 Mar | 301 | 63.1% | 63.1% | 63.8% | 69.8% |
| 31 Mar | 110 | 60.3% | 59.2% | 60.9% | 61.5% |
| 10 Apr | 0 | — | — | — | — |
| Equal dates, equal contributing tags within date | 513 | 68.4% | 70.4% | 68.7% | 71.8% |
| Pooled correct pairs | 513 | 323 | 325 | 326 | 343 |

Showing the flag fixed **13** rankings and spoiled **14**. Eleven fixes
favoured a rise on the unmarked side. Eleven losses put an actual rise
on the marked side below a non-rise. In 836 comparisons with identical
flags, hiding the flag left all orders unchanged, as expected.

Two details explain why the pooled counts and date averages differ.

- On **19 March**, both fixes were the **same rise** at tick 875 on
  078a, compared with ticks 868 and 869. Those two non-rise windows
  overlap by 20 seconds. The rise had no recent other listing. History
  gave it 30.1%, below 39.5% and 37.4%. With the flag it got 38.4%,
  above 37.4% and 31.9%. The older flag got both comparisons right too.
  As a breakdown after scoring, those two fixes contributed 2/20 of
  one date, or 2.00 percentage points to the five-date gain over history.
  The entire gain was 1.99 points.
- On **26 March**, one tag contributed 301 pairs. Showing the flag
  spoiled ten rankings and fixed eight. For example, on 085a history
  ranked the rise at tick 1004 above tick 83 (74.9% vs 72.6%). The
  recent flag reversed them (74.0% vs 74.5%). The two moments are
  hours apart. The more local comparison below also missed the older flag.

## Attempts to break the result

| Challenge | Pairs | History | Recent | Hidden | Minute-old |
| --- | ---: | ---: | ---: | ---: | ---: |
| Within five minutes | 150 | 64.0% | 65.7% | 64.7% | 68.9% |
| Little earlier upward movement | 143 | 63.6% | 66.9% | 63.6% | 69.3% |
| Marks one second earlier | 491 | 69.0% | 70.8% | 69.1% | 71.4% |
| Marks one second later | 511 | 69.5% | 68.5% | 69.5% | 71.9% |
| Remove shared marks and duplicate views | 373 | 75.3% | 74.1% | 75.3% | 77.5% |

On three separate 30-second grids the recent model beat all three
alternatives on two grids and lost to the minute-old flag on the third.
Deleting each date from both fitting and scoring gave changes versus
hiding the flag from −7.42 to +2.00 percentage points. Even removing
10 April, which supplied only marked ticks and hence no primary pairs,
reversed the gain through training alone. These are sensitivity checks.
Repeated ticks, dates and training sets preclude treating 513 comparisons
as independent evidence. [All scores and misses](../../experiments/rise-ranking/results.txt).

The [Dominica Sperm Whale Project annotations via Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
can reflect loudness, echoes or repeated views. A missing entry cannot
establish silence. [Jacobs et al.'s tags](../../SOURCES.md#s06-depth-and-posture)
measure movement that may already include a reaction. We cannot identify
the sender independently, verify the recipient heard the call, or rule
out shared dive phase. This rejects the proposed ranking advantage.
It leaves a biological response open.

On unused synchronized encounters, independently locate the caller and
verify arrival on the recipient's tag. Freeze movement history before
arrival and compare with earlier calls at a similar dive phase, counting
each departure once.
