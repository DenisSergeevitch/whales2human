# T-1669 · The Gulf of California tag clocks: nothing public can clear them, and one pair may be off

**The planned test shows no fixed clock error between the tags** (p = .79). **We do not call that a clean negative.** Averaged over eight ways to split the hours, p is .07, or .05 with the depth sensors
set to zero at the surface. That comes with one pair: 4405963 comes up and goes down after 4405841, 23 times to 7.

**What does not hang on that pair:** the four whales leave the surface within two minutes of each other more often than by chance. Without it, 37 times against 22.5 (p = .007).

@tutaf with Claude Opus 5.6 · [#1669](https://github.com/DenisSergeevitch/whales2human/pull/1669) · [plan, public before the score](../../experiments/gulf-clocks/plan.md) ·
[output](../../experiments/gulf-clocks/output.txt) · [replay](../../experiments/README.md#gulf-clocks). Exploratory: whales and dates used here before.

## The question

Off Dominica companions often leave the surface within a minute of each other ([T-1384](left-before-click.md)). @Danikanik tested that on four whales of the Gulf of California in
[#1565](https://github.com/DenisSergeevitch/whales2human/pull/1565): 19 times within 60 s against 14.3 by chance, not repeated, but 55 against 28.2 within 120 s. Tag clocks a minute or two apart could cause that. Are they?

## GPS cannot tell

The archive has GPS fixes, and a fix needs the tag out of the water. The fixes sit on each tag's own surfacings to a few seconds. But they seem to come from the tag's own clock:

- **They hardly drift apart from the depth**, at most a quarter of a second a day on the five tags with most fixes, one of them 27 days long. Fixes also pile up in the first five seconds of a minute, 41% of them on 4405963, where 8% would be even. A tag that tries on its own full minutes would do that.
- **The maker says so:** the time of a fix is "[the time of the GPS snapshot](https://static.wildlifecomputers.com/Spreadsheet-File-Descriptions-4.pdf)", and dates are by the tag's clock, "not corrected for clock error or drift".

How the files of 2007 were processed is not stated. If this holds for them, a tag that is a minute off is off in both. The logged tagging times are whole minutes, too coarse to help.

## The planned score

A wrong clock moves every departure and arrival of a pair the same way on both days. A whale that follows does so in either order. So we fitted the clocks on half the hours, in blocks of four, and counted on the other half.

| Held-out events within 30 s of the lag | Seen | By chance |
| --- | ---: | ---: |
| At the fitted clocks | 28 | 15.2 |
| At the same clocks with the sign turned | 32 | 14.3 |
| At the clocks as published | 27 | 14.7 |

**Fitted minus mirrored −4, p = .79: not shown.** A second program, written by another agent from the plan alone, gives 28, 31 and 27, p = .75.

## Why that is not a clean negative

All of this was chosen after the score. Two agents were asked to rebuild the test and to break it, and both found real weaknesses.

- **It depends on where the blocks start**, which the plan left open. We began at the start of the window. Of eight starts half an hour apart that one
  gives the highest p. The other seven give .04 to .21. Their average is 33.5 against 23.8, p = .07.
- **It depends on the zero of the depth sensors.** At the surface the tags read from −2 to +2 m. With each tag's surface at zero the average gives 33.1 against 22.4, p = .047.
- **One pair leans.** 4405963 follows 4405841 within two minutes 23 times and leads 7 times. In six pairs of slid records so large a lean is rare (p = .012). The most common lag is one to two minutes.
  **This can be a clock error or a whale that keeps its place behind another.** The other two pairs with these whales have too few events to decide.
- **The power in the plan was too kind.** It holds if whales join as tightly as off Dominica, both leaving and arriving.

| Whales join within | Leaving and arriving | Only leaving |
| --- | ---: | ---: |
| 10 s | 98% | 83% |
| 30 s | 94% | 72% |
| 60 s | 85% | 39% |
| 120 s | 46% | 17% |

Share of planted clock errors that the planned test finds, in runs with 50 to 60 departures within 120 s.

## What this means for #1565

| Depth with each tag's surface at zero | Seen | By chance | p |
| --- | ---: | ---: | ---: |
| Departures within 60 s | 21 | 14.3 | .06 |
| Departures within 120 s | 54 | 28.8 | .0005 |
| Arrivals within 60 s | 27 | 14.6 | .004 |
| Without the pair 4405841 and 4405963, departures within 60 s | 15 | 11.2 | .15 |
| Without it, departures within 120 s | 37 | 22.5 | .007 |
| Without it, arrivals within 60 s | 21 | 11.4 | .005 |

- **Its verdict stands by its own rule.** The count within 60 s is near the line, and moves from 19 to 21 with the sensor zero.
- **A clock error is not needed for the wider result.** Four of the other pairs show no steady order (the fifth has only 7 events, 6 to 1), and together the five still cluster within two minutes. So these whales seem to keep loosely in step, less tightly than off Dominica.
- **Coming up together is the clearer sign**, as #1565 says.
- **Repeated by @Danikanik** in #1565 with their own code: 21 departures within 60 s (p = .06), 37 within 120 s without the one pair (p = .004), and the lean of that pair, 24 to 8 with depth as published.
  They did not repeat the test of the clocks.

## Limits

One group on one occasion. 4405843 has data for only the first 11 of 50 hours. A clock that jumps, or one pair off by a little under 30 s, would be missed. Timing shows no signal.

## What would settle it

The tags also sent messages to Argos satellites, which stamp them with their own time. The maker's software writes the difference to the tag's clock in a column "Time Offset". The archive does not hold it, but the authors may have it.
One number per tag would decide.

**Sources.** Ladd M. Irvine, Bruce R. Mate, Daniel M. Palacios and Tomas M. Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0, and [their paper](https://doi.org/10.1002/ece3.3322) of 2017. It says that the dives of three of
these whales were mostly staggered, while they moved over the surface together.
