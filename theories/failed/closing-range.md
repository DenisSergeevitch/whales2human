# T01 · Horizontal closing did not give advance warning of ascent

After two minutes of closing with another whale, should we forecast
a shallower depth two minutes later? **No gain on either part of this
recording.** In the later hours a rise of at least 30 m followed
11 of 54 cues and 57 of 277 other decisions. Mean absolute error
rose from 37.82 to 38.12 m.

[Plan, exceptions and later checks](../../experiments/closing-range-plan.md) ·
[Replay](../../experiments/README.md#closing-range) ·
[Open question](../current/dive-intention.md)

## Why try it?

Johnson, Miller and Tyack [S344J](../../SOURCES.md#s344j-simultaneous-tags)
reported possible regrouping during ascent and described ranging by
clicks recorded across tags on day 254 of 2002. A whale beginning to
close with another while still deep could be about to rise. It could
also be pursuing the same prey or moving independently. The earlier
observation concerns grouping **during** ascent. We tested whether
the signal led movement.

Use the three-second plot in Marques and Thomas
[S344L](../../SOURCES.md#s344l-three-tag-distances), Figure 1.
[#344](https://github.com/DenisSergeevitch/whales2human/pull/344)
matched these profiles to SWSS on September 11 from their depths.
That analysis used the first part to compare ordering by depth
and slant range after possible creaks. Here the acoustic input is
**change in distance**. No creak marks enter. Range belongs to a
pair. The plot does not tell which animal emitted a particular
click or moved horizontally. It may rely on later observations.
This cannot show hearing or establish a real-time warning.

## A fixed comparison

Start a minute grid at LATTE second 2,450. Use the #344 alignment,
local seconds = LATTE + 37,732. Keep the early span through 15:25
local separate from the later span starting at 15:45. The gap
prevents an overlap in prediction windows. Same whales, same day.
The earlier experiment included airgun exposure. No model fitting.

- For each potential recipient B at least 300 m deep require four
  minutes of depth history, at least 200 m at the preceding two
  minute boundaries and less than 30 m rise in the preceding minute.
  Require a depth two minutes later. Continue through missing range
  after the decision. There is no requirement to keep clicking.
- For each other tag A require three one-minute samples including
  now with depths at least 200 m and usable distance. Read dots
  by their common time coordinates. After dropping absent endpoints
  6,951 AB, 7,521 BC and 7,027 AC ranges remain. Remove all three
  in 18 triples violating a triangle inequality by more than 20 m.
- Compute horizontal distance H from slant range R and absolute
  depth gap Z as √(R² − Z²). Require three valid values ≥100 m,
  successive changes ≤300 m. Select the eligible companion closest
  horizontally at the **oldest** sample. Abstain on ties.
- Own projects B depth by half its two-minute change. Shared adds
  one tenth of A's two-minute change. If H decreased in both
  steps and fell at least 60 m in total, subtract 20 m from Shared.
  Floor final forecasts at zero. Compare absolute depth errors
  against measured B depth at +120 s.

| Disposition, first failure | Early | Later |
| --- | ---: | ---: |
| Candidate whale minutes | 768 | 1,236 |
| File edges | 12 | 6 |
| Missing B depth | 0 | 7 |
| Too shallow | 227 | 685 |
| Already rising | 66 | 83 |
| No eligible companion depth | 24 | 68 |
| No complete range history | 8 | 56 |
| Projection gate | 2 | 0 |
| Scored | 429 | 331 |
| Cue minutes | 60 | 54 |
| Distinct recipient dives with cues | 16 | 12 |

A dive here is a continuous series of plotted depths >50 m.
A gap may split one. Forecasts overlap, a dive can cross spans
and partners can exchange roles.

## Results in metres

| Comparison | Early | Later |
| --- | ---: | ---: |
| Own | 32.411 | 38.271 |
| Shared | 32.269 | 37.820 |
| Shared with horizontal cue | 32.460 | 38.119 |
| Always subtract 20 m | 34.161 | 38.354 |
| Use slant closing instead | 32.609 | 38.216 |
| Project with initial slant held fixed | 32.253 | 37.820 |
| Mean of 999 within-recipient cue shifts | 32.513 | 37.892 |

The constant-slant control flagged only one early decision and none
later. One early projection was impossible and gave no adjustment.
The shift lower tails were .428 and .723 including the observed
result. These shifts compress gaps, preserving the order of the cues
with wraparound. They do not measure replication across deployments.

Early, 12/60 cued vs 80/369 uncued decisions preceded a 30 m rise.
The update improved 28 and worsened 32 cases. Later it improved 24
and worsened 30. At grid minute 317 on the first plotted whale,
Shared predicted 529.36 m and the adjustment 509.36 against 509.41.
At minute 284, Shared predicted 371.42 and the adjustment 351.42
against 418.51. The latter animal moved deeper by 98.55 m.

| Recipient as labelled in LATTE | Early trials / cues | MAE saved | Later trials / cues | MAE saved |
| --- | ---: | ---: | ---: | ---: |
| A | 139 / 13 | +.009 | 109 / 23 | −.642 |
| B | 148 / 22 | +.150 | 112 / 13 | +.336 |
| C | 142 / 25 | −.744 | 110 / 18 | −.607 |

Removing one recipient at a time leaves later savings between
−.624 and −.131 m. Removing a recipient dive gives −.390 to −.122.
Removing a companion gives −.560 to +.453. These are sensitivity
ranges on one observation. The pooled update failed the planned
motion comparison on both spans.

## Challenges

| Check | Early N | Early saved (m) | Later N | Later saved (m) |
| --- | ---: | ---: | ---: | ---: |
| Use one-minute older ranges | 423 | −.059 | 327 | −.454 |
| No previous-minute rise at all | 282 | +.168 | 193 | −.184 |
| Every third issue minute | 148 | +.059 | 108 | −.007 |
| Companion already rising ≥30 m | 47 | +.531 | 41 | +1.461 |
| Companion not already rising | 382 | −.280 | 290 | −.548 |

The promising last-hours subgroup has only five cues. Four preceded
a rise, against 12 of 36 uncued cases. Simply subtracting 20 m
whenever the companion was already rising beat the adjusted forecast
on all 41 together, 30.447 vs 33.335 m. The corresponding early
comparison went the other way, 38.970 vs 36.644 m.

### Could a different reading of range rescue this rule?

After scoring, give each R ±10 m and each Z ±2 m, based on the
report's input measurement scales. This is a sensitivity scenario.
Plotting, missed clicks or interpolation can introduce other errors.
Hold selection, companion, depths, forecasts before adjustment
and true outcomes fixed. For each of three samples use the smallest
possible R and largest Z for the lower H bound, the reverse for
the upper. Truncate a negative squared lower bound to zero.
Require both decreases and total closure under the worst endpoints
for a certain flag. Allow the best endpoints separately for a
possible flag. Allowing incompatible readings across comparisons
and times makes this an outer bound.

| Span | Certain | Possibly flagged, including certain | MAE saved with certain alone | Lower to upper saving (m) |
| --- | ---: | ---: | ---: | ---: |
| Early | 22 | 108 | −.248 | −2.323 to +1.396 |
| Later | 29 | 70 | −.279 | −1.474 to +.708 |

Even resolving every ambiguous later cue in favor of the update
cannot reach the planned 1 m improvement under these conditions.
The [second extraction](../../experiments/closing_interval.py) uses
rotated page coordinates. It independently checks all 760 choices,
flags and outcomes, with mean errors within .001 m. It uses the
first extraction's numerical inputs for the bounds.

Retire the 20 m update. Testing a directed acoustic predictor
requires separate transmission and arrival times on new pairs
with the same measurement coverage before and after the cue.
