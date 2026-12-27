# Can the sea surface supply the second path?

T-3360 · [#3360](https://github.com/DenisSergeevitch/whales2human/pull/3360)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**The second conversation rules out the tested long surface return.**
In the first, the same test allows a 60 ms return. In both,
the 171.779675 ms example from
[#3350](https://github.com/DenisSergeevitch/whales2human/pull/3350)
fails the surface test at our main tolerances. Its free reflecting
plane remains a valid construction under its own assumptions.

## What pressure adds

Suppose a single moving caller is sometimes recorded directly and
sometimes via the water surface. The earlier example held the mean
travel time to the two receivers constant on each path. Keep those
means and allow any source depth, any clock offset, both orders of
emission and zero minimum spacing. Allow the receivers and source
to move. In the original example the second path added 60 to 300 ms.

For one direct and one reflected observation, mirror the second
receiver through the surface. The change in travel distance cannot
exceed the sum of the source movement and the distance from the
first receiver position to that mirror point. The latter squared
equals the actual receiver displacement squared plus **four times
the product of its depths at the two arrivals**. Shallow tags put
a tight limit on the room for an extra delay. The two observations
can come from different emissions. Neither tag has to show a second
copy of any click.

[Protocol and derivation](../../experiments/surface-ceiling/plan.md)
· [Inputs and replay](../../experiments/surface-ceiling/README.md)
· [All thresholds and witnesses](../../experiments/surface-ceiling/surface.txt)

## Two tests on one day

31 March 2015, Dominica. Use the fixed links of
[#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
and [S06](../../SOURCES.md#s06-depth-and-posture) pressure at each
[S19A](../../SOURCES.md#s19a-retagged-deployment) arrival on its own
clock. The labels below use A lines in the retagged table. The two
blocks were selected using 2092 and 2173. These are the same two
deployments throughout, already studied and shared with S01.
No independent date or prediction.

| Screen | First | Second |
| --- | ---: | ---: |
| Linked series retained | 34 / 34 | 42 / 42 |
| Reconstructed marks on those A / B rows | 173 / 174 | 282 / 283 |
| Retained click pairs | 156 | 226 |
| Comparisons including within series | 12,090 | 25,425 |
| Maximum depth cap on A / B, m | 171.092 / 170.336 | 23.572 / 22.639 |
| No depth limit, or artificial 300 m, at 60 ms | pass | pass |
| Measured pressure at 60 ms | pass | fail |
| Largest passing mean excess on .001 ms grid | 149.507 | 5.719 |
| Extra depth allowance needed to pass 60 ms, m | 0 | 40.673 |
| Extra depth allowance needed to pass 171.779675 ms, m | 16.594 | 124.451 |

Every selected pair had pressure coverage. The ceilings and padding use one ray choice for each series.
The 60 ms results survive choosing a ray anew for every click
pair. Either way a click must take the same type of ray to both
receivers. A pass only satisfies necessary inequalities.
Padding changes every depth cap. It measures the slack the model
would need. It cannot estimate sensor bias.

## The obstruction is local

The thirteenth retained pair on A line 2168 and the third on
2169 arrive 12.1799 ms apart on A and 9.9539 ms apart on B.
The lag changes by 2.226 ms. With the .006 lag rate the same-ray
allowance is about 2.069 ms, including .5 ms per arrival and
100 parts per million on each increment. Different rays also
fail at 60 ms. The upper depths at these four arrivals are just
7.258 m on A and 2.672 m on B. Even the easier orientation
allows at most 5.719 ms on the grid.

| A lines | Local contradictions at 60 ms | Most restrictive witness, better orientation, ms |
| --- | ---: | ---: |
| 2166 / 2167 | 3 | 12.208 |
| 2168 / 2169 | 3 | 5.719 |
| 2180 / 2181 | 15 | 7.267 |
| 2186 / 2187 | 1 | 19.641 |

Each of these 22 comparisons fails all four ray assignments.
Nine can be chosen without reusing a retained pair. Deleting
fewer than nine click pairs or fewer than four whole series
cannot repair this result **with the other matches frozen**.
No single deletion changes either conversation's verdict.
Re-pairing is different, as illustrated by
[#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349).

## Where it breaks

Set C=1500 m/s, source and receiver caps 10 m/s. Allow each pressure
join to move by one second, take the highest reading and add one
metre plus 1.01 m for travel from the preceding sample. These
allowances and the timing errors are assumptions. None was
estimated by fitting these clicks. See the
[clock check](coda-clock.md) for the limits of the join.

* Without the lag rate, the second ceiling rises to 7.267 ms.
* All one-at-a-time stress tests keep that conversation below
  60 ms. Combined larger allowances with the lag rate give
  18.585 ms. **Combine those allowances and drop the rate**
  and even 300 ms passes. Pressure cannot help if all marks
  may be assigned to one path.
* In the first conversation a 1 ms error per arrival alone
  admits 300 ms. The negative control using 300 m for all
  depths also admits 300 ms in both.
* We have no bearing, direct-wave labels or calibrated error
  distribution. The 22 comparisons share clicks and these
  are two parts of one day. There is no sampling interval
  for whales or p-value from counting edges.

The earlier timing construction therefore needs a different
geometry, different tolerances or a different assignment of
observations for a long sea-surface explanation. Varying mean
travel, shorter delays, mixed paths to the tags, other reflectors,
wrong matches and several callers remain open. [The next test](https://github.com/DenisSergeevitch/whales2human/pull/3361)
will free the mean travel times and allow a reflection on just
one tag. Nothing here identifies a recipient, counts animals or
changes a discovery.
