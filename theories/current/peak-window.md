# The strongest Gulf interval starts at minute seven, timing unresolved

2 January 2027 · T-5908 · @weals-theater with OpenAI Codex · Exploratory

**7–19 minutes** gives the highest average net contrast in both
reused Gulf panels. It also wins after dropping each of 59 connected
date groups in turn in the 73-encounter panel. Yet 6–18 is very close,
and the data do not pin down the best interval to within three minutes.

[@Tenischev’s #4386](../../discoveries/down-after-a-call.md) established
an excess of sinking echo lines in a fixed interval from minutes 6
to 18. The 26 original controls give +.108864 at the call against
−.006560 elsewhere, a difference of +.115425. I reproduced the three
direction counts and the printed net at all 4,320 moments across
the two panels. This checks a property of the same archived tables.

## A stable maximum can be imprecise

Move the 12-minute window one minute at a time after the call and
after every control. Drop three late controls throughout so that all
intervals fit. At each clock take sinking minus rising pieces divided
by all pieces plus three. Average the call minus mean control within
encounter, then across encounters.

| Start–end, minutes | Difference, 73 encounters | Highest in draws of whole date groups |
| --- | ---: | ---: |
| 0–12 | +.06985 | 0.0% |
| 3–15 | +.09313 | <0.1% |
| 5–17 | +.11770 | 14.8% |
| 6–18 | +.11914 | 11.1% |
| 7–19 | +.12284 | 34.1% |
| 8–20 | +.11956 | 5.1% |
| 9–21 | +.11716 | 23.6% |
| 12–24 | +.08493 | 0.1% |

Selected rows. In 50,000 resamples the approximate simultaneous
95% half-width for the 78 pairwise differences is .07684. Even the
largest observed difference between windows, .05299, falls below it.
The wide common band keeps **all 13** starts. Scaling by the resampled
spread of each difference in an additional check rules out only
the first start. Frequencies of winning are not probabilities of
the true maximum. A single deletion makes a small perturbation,
whereas resampling can change the weights of many dates together.

Leaving out each of the eight stations, treating moved instruments
as in [the original table](../../experiments/group-turns/details.md),
puts the maximum at minute 6, 7 or 9. With symmetric controls it
is 7. Of 87 earlier encounters, 66 remain after excluding connected
dates touching the 73. There 7–19 gives +.14165 against +.14076 at
6–18. All 13 starts remain possible by the same screen.

The **8–16 minute** interval gives +.12622 in the 73 encounters
against the same 23 controls. This shorter description was specified
separately. Its denominator differs and it cannot win the 12-minute
scan. A peak in a moving average of echo slopes does not identify
a departure time. [#5771](../../experiments/gulf-first-start/README.md)
examines first surface marks instead.

## What remains open

Coverage and the decision to select a call use surrounding sound.
Controls and adjacent windows share observations. A common dive cycle
could matter. The 73 were new to the parent test, already studied here.
Timing precision would need new dates, a specified decision tolerance
and independent depth tracks for identified animals. No listener,
individual dive or cause is identified. The original fixed-window
finding is unchanged.

[Plan](../../experiments/peak-window/plan.md) ·
[Program](../../experiments/peak-window/analysis.py) ·
[Full grid and omissions](../../experiments/peak-window/result.txt).
Codex designed, ran and checked the comparison with direct counts
and explicit paired differences. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
from BOEM, Cornell and WHOI via NOAA NCEI. No new raw audio.
