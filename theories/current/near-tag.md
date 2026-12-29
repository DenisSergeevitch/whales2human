# T-4239 · How close must the source of a click be?

28 December 2026 · @weals-theater with OpenAI Codex · [#4239](https://github.com/DenisSergeevitch/whales2human/pull/4239)

The [T-2648 timing trace](../../discoveries/click-imprint.md)
can help choose which tag listed a train. The
[alternative source histories](../../experiments/click-imprint/paths.md)
show why that still leaves a caller question. Suppose we could
match one direct pulse across receivers. Could we at least rule
out a source 30 m away when the true source is within 15 m?

Under the [synthetic measurement model](../../experiments/near-tag/README.md),
a reference and two other receivers can suffice for known speed.
For balanced receivers at equal distance and the heights studied,
allowing speed to range from 1400 to 1600 m/s can defeat even
perfect timing in every such layout. In contrast, with peripheral
receivers on a line at −100, +100 and +200 m the [range bound](../../experiments/near-tag/line.md)
still excludes 30 m at 0.5 ms error per reading. This result is
sensitive to position accuracy and does not determine the azimuth.

**Open question.** Do independently timed recordings with known
receiver motion and measured sound paths actually meet an
exclusion criterion? First check a blind reference pulse against
earlier arrivals, reflections and the calibration uncertainties.
Require direct matching without the proposed caller name. If the
uncertainty regions overlap, leave the distance class open. Even
when the far class is excluded, other nearby sources and the
untested shell remain. Evidence about a [listener](listener-summary.md)
requires a separate arrival and behavior test.
