# Additional checks after the first score

The [plan](gap-payback-plan.md) failed. The first run (after fixing the Python
3.9 annotation import) gave −2.524399 ms on 208 pairs. But filtering on
y > x on the entry side alone gave +16.090188 ms on 48 pairs. This could
select ordinary shortening in one arm. A shorter forecast can also win by
overshooting less, even if the series passes far beyond the target beat.

Keep the verdict. As descriptive checks on the same data, count y > x and
wins independently on each side. Count how often absolute displacement
from the original grid actually shrinks by click four (|y+z−2x| < |y−x|).
Rematch with the original tight criteria plus y > x on **both** sides.
Report sparse support even if the contrast is large. No new test dates.
