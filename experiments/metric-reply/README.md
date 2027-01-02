# T-4276 · Which reply exclusions depend on direct source geometry?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Short explanation](../../theories/failed/metric-reply.md) ·
[First plan](plan.md) · [Range check](radius-plan.md) ·
[Correction](radius-correction.md) · [Five-slope follow-up](five-plan.md) ·
[Proof and construction](proof.md)

**All 47 exclusions from the direct bearing test admit an immediate
reply if only the receiver distances and metric constraints are
retained.** They also admit 10 ms reaction time. But the forecast
that all would fit within a kilometre failed. Only 33 fit. The
other 14 need more range even for two unrelated emissions.

These are results on proposed pulses under mathematical assumptions.
An arbitrary travel metric can represent a shortest-path network
with no physical realization in the ocean. Losing an exclusion
under that relaxation says which assumptions support the original
inference. It supplies no evidence that one animal answered another.

## What changed from the earlier work?

[@crimeacs in T-68](../../theories/failed/s09-arrival-order.md)
used conflicting arrival orders. [@SeiOkami in T-1462](../../theories/failed/s09-travel-bound.md)
used arrival differences to bound travel distance. [@gulldan in T-81](../../theories/current/two-tag-order.md)
considered another cue. [@SergeyRolich in #608](../../theories/current/arrival-rebound.md)
showed how direct paths can also exclude a reply with common
order. Our [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242)
used bearings across four receivers, allowing unbounded source
range for the exclusion. We already knew the close-pair count,
direct-example screen and 47 exclusions when planning this study.

Here keep the same inter-receiver distances, using the separately
sampled positions for each pulse. Keep the two nominations and
station matching. Allow the unseen sources to have **any** distances
consistent with nonnegativity, symmetry and the triangle inequality.
Each row must be one emission received along the assigned paths.
Assume information starts at emission of X and must reach the
emission point of Y in time. R is the remaining reaction time.
No field estimate of R is assumed. The reverse direction is
tested separately.

The timing boxes are the ±1 ms boxes and fixed mm positions used
for #4242's **verified examples**. The earlier bearing exclusions
allowed additional position uncertainty. Indeed the example screen
already uses only the tighter assumptions, so we can compare both
models there. Expanding each timing box by the travel time of 2 m
is a sensitivity calculation only. We do not change navigation
coordinates in that check.

## A small example

Use distance units for times and let four receivers be at
(−12,0), (12,0), (0,1), (0,−1). All marks here are artificial.

| Pulse | Receiver 1 | Receiver 2 | Receiver 3 | Receiver 4 |
| --- | ---: | ---: | ---: | ---: |
| X | 13 | 13 | 4 | 6 |
| Y | 16 | 16 | 9 | 7 |

For direct Euclidean paths, a difference of two at the last two
receivers exhausts their separation. Each source must be on the
line extending through them, on opposite sides. For X let its
height be h ≥ 1. Then √(144 + h²) − (h − 1) = 9, so h = 5.
The reversed difference gives Y height −5. The emissions are
three units apart in time and ten in distance. A direct reply is
impossible.

In the broader metric the response ceiling is one. The
[example](checks.py) even fits that delay with all eight observed
path lengths at most 12. The difference comes from geometry,
although every receiver saw the same order.

## Exact limits on the observations

The [proof](proof.md) gives two reusable results. First check
whether each row's time boxes permit arrivals differing by at most
the corresponding station distance in travel time. If so, the
largest possible R with unrestricted range is the smallest of

    upper Y mark at j − lower X mark at i + travel time from i to j

over all receiver pairs, using i's X position and j's Y position.
Second, the minimum required path radius at a specified R follows
from the maximum of just five straight lines in emission-time
difference, regardless of receiver count. The latter result came
**after** the primary counts, with its own [follow-up](five-plan.md).
Radius is the longest of the observed paths to the four receiving
points for each source, converted to metres at 1469.1 m/s.

Of 336 candidate pairs over six reused dates, 305 are consistent
under the primary boxes. The other 31 cannot be interpreted as
direction exclusions. In the 305, 199 allow X prompting Y, none
allow the reverse and 106 allow neither at R = 0. X is earlier
at the reference recorder by selection.

| Primary panel | Consistent | R = 0 | 1 ms | 5 ms | 10 ms | 20 ms | 40 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All candidates | 305 | 199 | 199 | 182 | 173 | 120 | 13 |
| Verified direct examples | 267 | 171 | 171 | 160 | 153 | 105 | 11 |
| Of those, strict common order | 158 | 158 | 158 | 158 | 153 | 105 | 11 |
| Of those, bearing exclusions | 47 | 47 | 47 | 47 | 47 | 45 | 5 |

At 1 ms stamp allowance the full cross-receiver ceiling is strictly
tighter than the same-recorder ceiling only once and changes none
of the six threshold decisions. After adding 2 m worth of travel
time per stamp, 324 rows of paired observations are consistent
and 216 allow the forward direction. The cross-receiver test
changes one decision at 20 ms. Among the original 47, the larger
allowance admits 46 at 20 ms and 16 at 40 ms. See [run.txt](run.txt)
for both directions and timing settings.

## How much range is needed?

Among the 47, no pair fits a 500 m cap, even with no response
condition. Both 5 and 25 km permit all 47 immediate replies. At
1 km, 33 permit both the two-emission fit and the immediate reply.
For 14 the cap alone fails. Therefore the primary forecast
**fails at the range assumption**. Even though the 1 km counts
agree, six pairs provably require over a metre more range for an
immediate reply. The largest added requirement is between 79 and
80 m. The largest required radius is between 1225 and 1226 m for
arbitrary emissions and between 1262 and 1263 m for a reply.

The original 47 occur on four dates, with 25, 14, seven and one
examples. The 33 fitting the 1 km reply condition occur on three.
Omitting one of the six dates leaves between eight and 33 such
cases out of between 22 and 47 original exclusions. All five
cases permitting 40 ms come from two dates. These are counts of
overlapping candidate pairs, with no independent-day claim.

| Delay on these 47 | Within 1 km | Within 5 km | No finite solution |
| --- | ---: | ---: | ---: |
| 0, 1, 5 or 10 ms, each | 33 | 47 | 0 |
| 20 ms | 31 | 45 | 2 |
| 40 ms | 5 | 5 | 42 |

These joint delay and cap counts are the [follow-up](five.txt).
In the initial calculation an unnecessarily strict upper-bound
construction left three of the 1 km decisions unresolved. The
[correction](radius-correction.md) records why and preserves the
old counts. No sample, threshold or linear program was selected
to improve the forecast. In the corrected primary check the
largest gap between certified range bounds was 0.0002 mm.
This is arithmetic precision on the supplied numbers. The actual
time and position uncertainty is much larger.

## Replay

Python 3.12.14, NumPy 2.3.5, SciPy 1.16.2. The direct formula
in [five.py](five.py) can also be imported with the standard
library alone alongside [travel.py](travel.py). The study replay
uses SciPy for the independent full linear programs.

* Set `source` to [the pinned #4242 experiment directory](https://github.com/weals-theater/whales2human/tree/1fe3d02c6de7d3d434916d3ad44dcc45d6a90d0d/experiments/arrival-order),
  which contains reading.py and directions.py. Set `old` to a
  separate [#4006 checkout](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068)
  with the [#1469](https://github.com/DenisSergeevitch/whales2human/pull/1469)
  marks by @meowfield and geometry files. These two source
  revisions are used exactly as pinned, including directory names.
* Set `tracks` to the local directory of all seven required
  [S09 WhaleSonic](https://doi.org/10.3929/ethz-b-000722140)
  navigation files from Rychen et al., ETH Zürich, CC BY 4.0.
  Use original HDF5 with h5py or [the specified packed arrays](https://github.com/weals-theater/whales2human/blob/1fe3d02c6de7d3d434916d3ad44dcc45d6a90d0d/experiments/arrival-order/plan.md#fixed-sample-and-inputs).
  The pinned readers check input versions. This replay used
  packed arrays. No audio, coordinates or observed marks included.

```sh
python -I -B experiments/metric-reply/checks.py
python -I -B experiments/metric-reply/run.py "$source" "$old" "$tracks"
python -I -B experiments/metric-reply/five.py "$source" "$old" "$tracks"
```

[Artificial checks](checks.txt) cover 120 generated panels, 360
linear-program comparisons, shortest-path reconstructions and
23,409 exact radical comparisons. [run.py](run.py) recomputes
the panel, 1,344 numerical comparisons with the unbounded formula
and 94 certified range intervals. [five.py](five.py) compares the
direct range formula to full metric certificates on all finite
follow-up cases. These checks share the measurements.

A false match, a path missing from one station, unmodelled echoes,
variable propagation or an earlier cue can change the interpretation.
The next useful test would constrain admissible travel paths with
independent measurements of propagation and position. Equality
of order alone cannot validate a response.
