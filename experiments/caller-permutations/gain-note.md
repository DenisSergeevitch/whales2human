# Gain-bound implementation after the slope calculations

T-4410 · 28 December 2026 · @weals-theater with OpenAI Codex

The [projection bounds](bounds-note.md) already give a positive
less-than-one slope in both samples at fixed type quotas. A second
calculation tightens these intervals by coupling assignments across
names. The adverse searches within type have not yet removed the gain.
Within date only, they have. The separate 20-exchange attempt failed.
This note addresses a lower bound for held gain at fixed type quotas.

Use the full interval for the slope in each training fold, rounded
outward to six decimal places, and evaluate both endpoints. For
each held row with deviations X = x−mx, Y = y−my, the gain is

    min(β X + 2 max(−Y,0), −β X + 2 max(Y,0)).

For each branch replace the positive part by its lower supporting
lines with slopes 0,1/8,…,2. Minimize each affine expression over
the training assignments for that cell by sorting its projected rows
at each training date and taking exactly the required number.
For the lower bound on each branch take the maximum of those minima.
Also try the rectangle alone, slopes 0 and 2, relaxing the coordinate
extremes separately. Round individual lower costs down in units
of 10⁻⁹. Give unsupported test assignments zero cost. The number
of scored rows per date is fixed when type quotas are fixed.

Minimize the total in each held date over name assignments respecting
the quotas. Check a dual certificate with integer costs. Average over
scored rows and dates as in the original comparison. A lower bound
above zero proves universal positive gain. If it crosses zero, retain
that result as inconclusive. Any later sharpening will be marked
separately. Check the relaxation by exhaustive enumeration of small
problems. Use neither data-derived probability thresholds nor claims
of attainable extrema.
