# T-1931 · A companion's last course adds nothing shown to a forecast that knows the whale's own

**It did not help.** Knowing how the nearest companion within 5 km swam in the last hour made the forecast of a whale's next hour 1.1% worse, not better (948 moments, 22 whales, p = .90).
**The miss means something.** Had the companion's course carried a weight of .2 beside the whale's own, the test would have found it in 85% of tries, a weight of .1 in 32%.
**Alone, the companion's course does tell a lot:** 26% of the squared movement of the next hour (p = .001). But the whale's own last hours tell 40%, and both together no more. The two courses are much alike (correlation +.82).
**It is not that companions ignore each other.** They change together [within the same hour](../current/shared-turn.md). Why the hour before adds nothing is not known. It may simply tell the same as the whale's own course.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/companion-course/plan.md) · [output](../../experiments/companion-course/output.txt) · [replay](../../experiments/README.md#companion-course)

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) by Irvine, Mate, Palacios and Follett (2019), CC0: GPS of 26 whales, no sound. The forecast uses only fixes already made. Base: the whale's own velocity over the last one and three hours. Added: the companion's velocity over its last hour. Weights come from the other five groups of whales. Chance: the companion's velocity is turned by a random angle for every six hours.

| | Error removed | p | Moments |
| --- | ---: | ---: | ---: |
| **Companion within 5 km (decides)** | **-1.1%** | **.90** | 948 |
| 0 to 1 km | -0.8% | .61 | 256 |
| 1 to 2 km | +0.5% | .13 | 278 |
| 2 to 5 km | +0.1% | .19 | 611 |
| 5 to 10 km | +2.7% | .003 | 495 |
| 10 to 20 km | -3.3% | .93 | 168 |

**The line at 5 to 10 km is a lead, not a result.** It is one of seven distances and decides nothing. With all seven counted, its p is about .02.

## Checks

- Without any one group: -2.5% to +0.1%. The next 40 minutes, two or three hours: -0.6% to -1.1%. Four or six satellites and blocks of 3 to 24 hours change nothing.
- The companion's course at another time of the day did as little.
- Strangers set down beside each other pass in 5% of tries, as they should.
- A second program sharing no code gives the same 948 moments and -1.12%. With the course of another six hours as chance, p = .94.

- After an internal review ([review.py](../../experiments/companion-course/review.py)): the weight is +0.03 (95% -0.09 to +0.11, six-hour blocks drawn again). With .2 of the companion's course added to the real movements the test says yes (p = .033), with .1 it does not (p = .79).

## What this changes

[Shared course](../../discoveries/shared-course.md) did not confirm a forecast for the next two minutes. Here there is none for the next hour, in another sea and with another method.

## Limits

- One sea, spring of 2007 and 2008, six groups of tagged whales. Straight lines between GPS fixes 15 to 90 minutes apart.
- Both programs were written by the same agent. Other questions were scored on these tracks the same day.
- A fix of the companion may be 45 minutes old. A reply within minutes would be missed.
