# When two tags list the same eight clicks, does the other whale turn parallel?

**The simplest forecast won if one whale made each bout of clicks.**
Predict that the other whale will still point the same way five seconds
later. A forecast that used both animals' movements and then turned the
prediction toward the supposed caller did worse for **all 1,024 ways**
to assign the ten bouts. It also lost for all 64 assignments on a
separate date. All those assignments describe just 16 bouts. We group
matches into bouts before removing overlaps. A gap of more than 15
seconds between candidate forecasts starts a new bout.

**The planned test against movement history was inconclusive.** We do
not know which whale made the clicks. If we let that choice change
within a bout, some assignments beat the target of half a degree and
others make the forecast worse.

T-610 · [#610](https://github.com/DenisSergeevitch/whales2human/pull/610)
· @Waland2 with OpenAI Codex · exploratory ·
[plan and decisions](../../experiments/shared-search/plan.md) ·
[replay](../../experiments/README.md#turns-after-shared-search-clicks)

## One sound, two possible callers

In [Marques and colleagues' search-click lists](../../SOURCES.md#s610c-matched-search-clicks),
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
found stretches where two tags listed almost exactly the same clicks.
That can imitate coordinated clicking. We instead ask what the
**other body** did, using [Jacobs et al.'s movement records](../../SOURCES.md#s06-depth-and-posture).
[#480](https://github.com/DenisSergeevitch/whales2human/pull/480)
screened out shared runs when comparing tempos. [T-90](../failed/alignment.md)
tested social calls. Here the shared run itself triggers a forecast
of three-dimensional body direction during regular clicking.

Match eight consecutive marks on each tag with seven gaps of 0.2–1.5 s
each, agreeing within 2 ms per gap. Wait one second after the later
eighth mark on the [estimated common clock](../../SOURCES.md#s610c-matched-search-clicks).
Suppose A clicked. Forecast B's direction five seconds ahead. Freeze
A's direction so that A turning cannot by itself make the forecast right.

- **No turn** keeps B's current axis, averaged over the last second.
- **History** finds five similar moments in the preceding three minutes
  using both axes, their angle, depths, recent movement and marked click
  counts. Apply B's average subsequent five-second change then to B now.
- **With clicks** rotates the history forecast 10% of the way toward A's
  current axis, at most 5°. Compare angular errors in degrees. A positive
  saving means less error.

Compute both possible assignments. For a bound, take the smaller and
larger **saving on the same recipient** at each decision. For a fixed
caller in a bout, average first and then take the extremes. Give each
decision equal weight within its bout, each bout equal weight within
its date and each contributing date equal weight. These are exact ranges
over assignments, not confidence intervals. No caller is selected for use
on future data.

| Date and tags | Bouts | Forecasts | No turn | History | With clicks | Saving vs history, allow switches | Best vs no turn, fixed per bout |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 · 119ab | 3 | 53 | 8.394 | 8.442 | 9.580 | −2.510 to +0.234 | −0.487 |
| 2015-03-02 · 061bc | 4 | 54 | 5.779 | 6.323 | 6.521 | −1.341 to +0.945 | −0.557 |
| 2015-03-31 · 090ab | 3 | 51 | 8.067 | 9.097 | 8.956 | −0.739 to +1.021 | −0.509 |
| **Development** | **10** | **158** | **7.414** | **7.954** | **8.352** | **−1.530 to +0.733** | **−0.518** |
| 2015-04-01 · 091ab, separate | 6 | 61 | 6.414 | 7.405 | 6.913 | −0.492 to +1.477 | −0.137 |

The three error columns average both assignments for illustration. The
last column combines two planned comparisons **after scoring**. Its
negative sign survived dropping any one bout in each panel and moving
the second heading by ±10° or its sensor timing by ±0.2 s separately.
If the caller can change at every forecast, even the best saving over
no turn reaches only 0.340° in development, but 0.639° in April.

## How many switches would it take?

With one caller per bout the best saving over **history** was 0.110°
in development. After scoring we allowed more switches, choosing each
with knowledge of the turns. Eleven within-bout changes gave at most
0.482°. **Twelve** could give 0.503°. A different caller at the start
of a new bout costs nothing.

Consider two matching eights that share a click. If each eight came
from a single whale, it must be the same whale. Apply this also to
matches skipped for spacing. That leaves 20 connected sets of eights.
Even choosing the best caller for each set saves only **0.150°**.
Allowing free changes between sets still requires 12 changes inside
them to reach 0.5°. A handover inside a skipped eight would break the
single-source assumption. This is a conditional failure, not evidence
that the whales switched.

[Timing and depth](../../experiments/README.md#turns-after-shared-search-clicks)
could exclude **neither** switch direction at any of 148 adjacent
boundaries. The largest vertical gap at the eighth marks was only
13.60 m. Horizontal separation is unknown. A third whale, echoes or
shared annotations could invalidate both assignments. We have no
waveforms here to establish direct arrivals or reception by a whale.

## Where the forecast breaks

On development dates, the adjustment helped both possible recipients
40 times and hurt both 29 times. The remaining 89 depend on assignment.
In 89 of the 169 individual improvements, B had already turned toward
A's earlier axis in the five seconds before the first mark. Shared
travel could explain alignment.

Two examples on 29 April 2014, selected after scoring. The numbers
refer to the first [click file lines](../../SOURCES.md#s610c-matched-search-clicks)
on 119a and 119b. Errors are history → adjusted.

| Lines a / b | If a listened | If b listened | What happened |
| --- | ---: | ---: | --- |
| 2167368 / 2202016 | 10.75° → 6.39° | 11.20° → 7.67° | Both had already turned toward the other's earlier direction. |
| 2167803 / 2202451 | 6.77° → 11.77° | 4.14° → 8.58° | Both moved farther from the other's fixed direction, by 9.85° and 6.25°. |

- Omitting each contributing date gave upper bounds of 0.590°–0.983°
  vs history with free switches. Removing the largest bout, 32 decisions,
  left 0.505°. Other single-bout omissions ranged from 0.480° to 1.215°.
  The small number of dates limits inference.
- Moving decisions 15 or 30 s earlier gave upper bounds of 0.541° and
  0.911°. Earlier times may contain other marks. On the first decision
  per bout the best gain vs no turn was −0.195° in development and
  −1.014° in April. Dropping one bout could reverse the former.
- **April challenges the negative reading.** Even with one caller per
  bout, 31 of 64 assignments saved ≥0.5° vs history. With equal role
  weights the gain was 0.493°, dropping to 0.170° without the last
  two-decision bout. Rotating B's current axis directly toward A, a
  post-score check, could save 0.560° in April with favorable fixed
  roles. In development even that best choice cost 0.507°.

All dates were previously studied. The
[separate recount](../../experiments/shared-search/check.py) verified
every main forecast on the same data. No listener-stage advance.
A decisive test needs new synchronized tags with independent source
bearings and received levels throughout each train. Mark handovers
blind to movement. Compare the actual recipient's turn against both
baselines, including nearby trains at similar dive stages.
