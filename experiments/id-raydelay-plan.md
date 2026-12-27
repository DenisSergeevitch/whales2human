# Does elevation predict the size of the delay between rival links?

Exploratory follow-up by @alitsvin with Codex. [#3536](https://github.com/DenisSergeevitch/whales2human/pull/3536)
found 71 ambiguous queries and frequent continuation. Those counts and
early direction rankings are known. [#2986](whale-minutes/place.py)
uses echo delays to constrain geometry and calibrates the instrument.
Here we predict the magnitude of the lag difference from the two
AMAR705 directions alone on the same ADEON deployment, without using
either delay to choose the geometry. A higher path might merely arrive
later, or a typical delay for the recording day might explain the fit.
No new scores seen. No behavioral or identity outcome.

Use every unordered pair of rivals from the first ambiguous AMAR384
group per file pair in the [#3536 fork roster](https://github.com/DenisSergeevitch/whales2human/pull/3536).
Use corrected October 28 to November 4 UTC starts, first 30 s of
complete minutes, −51 s on AMAR384 and every early timing link
with its own median A minus B lag in microseconds. Do not select
by continuation, counts, bearing or lag sign. Normalize the array
vectors. Elevation is arcsin of the clipped dot with [up](whale-minutes/listen.py)
= (sin a cos b, sin a sin b, cos a), [a=1.7°, b=125°](whale-minutes/recorders.csv).
Repeat everything with a=0° as sensitivity.

Sort by elevation l ≤ h. A direct and flat-surface path at common
horizontal distance imply R = 2H/(tan l + tan h) and predicted
difference R(sec h − sec l)/1500 seconds for H=868 m. Exclude only
vertical singularities or nonpositive tangent sum from magnitude
comparison. A negative low elevation alone is allowed. Compare to
absolute lag difference in ms regardless of order. Report separately
whether lag(low) > lag(high), since the earlier B has larger A−B.
Equal elevation or lag is unresolved for order. Also report absolute
error against signed lag(low) − lag(high) to expose reversals.

Average absolute errors within query then equally within UTC day,
then equally across days. Compare with the exact expected absolute
error after reassigning observed magnitudes across distinct queries
of the same day. Give every other usable query equal weight, then
each of its usable pairs equal weight. This is the marginal mean
under uniform derangements of query bundles. Exclude singleton days
from both sides of this contrast, retain their descriptive errors.
Report all losses, pooled and daily MAE, and fixed-score day omissions.
Require ≥20 comparable queries on ≥5 days and strictly lower equal-day
MAE than control overall and after each omission. Otherwise classify
as unsupported or failed. No tuning. A match can reflect selection,
shared clicks or echo-derived calibration. An independent array with
surveyed vertical and isolated paths would be a stronger check.
