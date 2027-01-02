# How much acceleration do the measured directions require?

[Supplemental plan](support-plan.md) · [Code](support.py) · [Counts](support.txt)

This check uses the directions of the two archived vectors directly.
Give the accelerometer an arbitrary positive gain at **each** sample,
and suppose the measured directions are exact. Let $b$ be the arcsine
of their normalized dot product and $\delta$ the elevation of the field
above horizontal. Let $U$ be the unknown direction of the specific force
in world coordinates.

The angular distances of $U$ and up from the field are respectively
$90°-b$ and $90°-\delta$. Their separation is therefore at least
$|b-\delta|$. The lower bound is attained by putting both directions
on the same meridian through the field. Such a rotation preserves the
angle between the two measured vectors.

If the specific force makes an angle $x<90°$ with up, the smallest
possible translational acceleration over all positive gains is
$g\sin x$. Indeed, the point nearest $g e$ on the ray is its projection
onto the ray, at length $g\cos x$. For a larger angle the distance
cannot be below $g$. It follows that a total acceleration cap $L<g$
is possible at this instant exactly when

$$
 b-\arcsin(L/g)\ \le\ \delta\ \le\ b+\arcsin(L/g).
$$

For $L=.21$ m/s² the half-width is 1.226609°. The intervals are
clipped to physical elevations. Intersecting them tests a constant
field across the required instants. To maximize retained cases under
one elevation for a tag, count how many intervals contain each
endpoint. Between endpoints the count is constant and cannot exceed
its value at the closed end. The implementation also sweeps the
ordered endpoints and checks the maximum.

This is deliberately favourable. It ignores absolute force, pressure
and continuity. Even if a common elevation survives, there might be no
smooth trajectory explaining the readings. Conversely a rejection can
come from calibration, filtering, attachment or a changing field. It
cannot by itself establish high acceleration of a whale. The vectors
are the archived, corrected Aw and Mw at native samples nearest to the
comparison times. At 12.5 Hz this can put them 40 ms away from an
interpolated endpoint.
