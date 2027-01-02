# Plan: do whales 85 km inside the Gulf of Maine go with the tide or against it?

Written 26 December 2026, 15:24 UTC. Owner @abarsegov, with a Claude Code agent. **Rule first, forecast next, ships last.** This file is public before our program has printed any angle for this recorder. The forecast follows in a second commit, before we look at what ships say.

**Why it matters.** At the entrance whales go [with the tide rather than against it](../../discoveries/gulf-water.md#1-at-the-entrance). Further in, two whales heard together share a course, and there it is open whether water does it. In 2023 the whales at this place [swung with the tide](../../discoveries/gulf-course.md#why-a-regular-tide-does-not-explain-it-inside) (p .005). If they swing the way the water goes, water has a part here too. If they swing against it, it is something whales do.

**Recorder:** AEON2-ECS AMAR705, February 2023 to January 2024, 230 whales with four minutes or more in 24 weeks. Its compass is unknown.

**The two others at this place are left out, and why.** By the same blind check the whales of 2022 fix north only within 100 to 143 degrees and those of 2024 within 122 to 133. That says nothing. So there will be no forecast for them from us.

**Fit.** As at the entrance ([north.py](north.py)): drift of a whale against its bearing and the hour, all five tides, the model on time. The current is that of GoMOFS at this place, mean of 100 to 200 m, from [our table](currents.csv.gz), which is in true east and north. [Program](inside_north.py).

## The rule

North by ships counts if it follows the rule of [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158): three ships or more, and more than half of the recordings fit. Ships also give the sense of the bearings, and the forecast for that sense counts.

- **With the tide:** ships put north within 60 degrees of the forecast.
- **Against it:** 120 degrees or more away.
- **Neither:** anything between.

**It is a weak test, and we say so beforehand.** A north drawn at random meets each of the three in one case of three. So "with" can support the picture of the entrance and cannot prove it alone. "Against" would count for more, because we expect the opposite.

**Would it work?** Made-up whales with a tide of 1, 2 and 4% of the spread are called "with" in 68, 80 and 90%, and in 60, 69 and 81% if the model is 30 degrees off. They are wrongly called "against" in 2 to 11% ([output](inside-north-power.txt)).

**What we expect:** with.

## What we have seen

- That these whales swing with the tide, and how strongly. @lemonleks finds that the tide explains 11.3% of the spread here with their tracks.
- North of AMAR507 at this place in 2024, -75.1 degrees, and that its bearings are mirrored. It is not used here.
- **Not seen:** the north of this recorder. It may stand in #3158 already, and we have not looked it up. Only our word stands for this.
- **Not seen and not to be seen before this file is public:** the north of the recorder of 2022, which @lemonleks keeps back for us. We have no forecast for it, so it can be shown now.

**Shown beside, no vote:** the strongest level of the model in place of the mean.

## The forecast

Added in a second commit, before we looked at any ship. In the bearings of [T-2986](../../tools/whale-minutes.md), table `AE22023-705` ([output](inside-north-predict.txt)).

| Bearings grow | North if whales go with the tide | 95% of draws of weeks |
| --- | ---: | ---: |
| clockwise | **+107** | ± 43 |
| anticlockwise, mirrored | **+44** | ± 49 |

## Outcome

@lemonleks's ships put north at 86.8 degrees in the table of #3158, that is 3.2 in the bearings used here (90 - 86.8, their page gives `(3.2 - bearing) % 360`). Bearings run anticlockwise. **41 degrees from the forecast: with the tide** ([output](inside-north-score.txt)). Added after the score: with the hours of whole weeks moved at random the whales pass in 41% of tries, so the test is as weak as said above ([output](inside-north-after.txt)).
