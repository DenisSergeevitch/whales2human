# Two angles on one velocity cannot explain 136 of 356 paired minutes at Blake under the 3.5 m/s scenario

2 January 2027 · [#5923](https://github.com/DenisSergeevitch/whales2human/pull/5923)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/a6f4dbf1a7c9473d6d07ab9eed908a13ad0306af)
· [Program](../../experiments/lander-speed-angle/analysis.py) · [Numbers](../../experiments/lander-speed-angle/result.txt)

Two bottom recorders view a moving animal from different angles.
Even perfect instruments can therefore give different sideways
speeds. [#5544](true-gap.md) discussed this when using the difference
to calibrate a measurement error. We asked how often the difference
is too large for one horizontal velocity at one point.

**136 of 356 minutes failed the necessary condition**, well over
the planned 10%, on 89 of 148 matched track pairs and all ten
recording dates. This assumes a horizontal speed of at most
3.5 m/s, recorder separation at most 296 m, and a factor of .8
to 1.25 on each range and associated speed. These are scenarios.
In particular, the original 3.5 m/s screen is on each measured
component, whereas we impose it on the whole velocity.

## A large discrepancy

On [line 258 of the table](../../experiments/true-gap/both.csv.gz)
on 1 November 2019, minute 1 of the AMAR384 recording at 20:46:18,
the speeds are +2.6764 and −2.3933 m/s. Even after rescaling they
are over 4.05 m/s apart. Projecting one velocity to get both
would require an angle of at least 70.88°. The printed ranges of
3,281 and 2,757 m, each allowed to shrink by a fifth, leave at
most 7.70°. This was the largest angle shortfall.

The bound uses two facts. At horizontal ranges at least R from
receivers separated by at most B, the angle is at most twice
asin(min(1,B/(2R))). For two possible projections p and q of
a velocity no faster than U, the required angle is at least
|asin(p/U) − asin(q/U)|. Reducing the velocity magnitude can only
increase that difference. We choose the nearest allowed projections
and give them the most favorable angle, even where the same ranges
could not achieve both. Passing only means this check cannot rule
out a fit. A dot product check agreed throughout.

## How much the assumptions matter

Failure counts among 356 minutes at 296 m, allowing for printing precision.

| Maximum horizontal speed | Printed ranges | ×.8 to 1.25 | ×.5 to 2 |
|---|---:|---:|---:|
| 2 m/s | 278 | 198 | 91 |
| 3.5 m/s | 222 | 136 | 49 |
| 5 m/s | 180 | 106 | 32 |

At the main settings even the weaker difference limit U × B/R
alone gives the same 136. Equal weighting of dates gives 41.93%
against 38.20% by minute. Deleting each date gives 35.45–41.78%.
The measurement code can copy a missing range across recorders.
Keeping only unequal printed ranges leaves 104 failures in 294.
At [#3512's central separation](../../discoveries/two-landers.md)
of 281 m there are 142 in 356. The broadest scenario at 5 m/s
falls below 10%. Aggregate range calibration does not guarantee
any individual range lies inside our limits.

The slopes average changing directions over a minute and can use
different clicks. Turns, range drift, bad matches or array errors
could all lead to disagreement. The result cannot assign a cause,
estimate a false detection rate or replace the original error scale.

Run `python3 -I experiments/lander-speed-angle/analysis.py` on Python
3.12. Reused [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI via [#5544](../../experiments/true-gap/plan.md). No new
recordings. A direct check should use the same clicks and independent
measurements of position and motion.
