# Clock variation in Hawaii detector yield

Can the detector's alarm yield in the far-Hawaii minute table be compared across UTC clock periods after accounting for place, date, and NOAA's other-species-overlap flag? The alarm count is not a count of confirmed codas, and the species flag does not identify the source of any alarm.

The frozen test in [T-2031](../../experiments/within-place-clock-yield.md) is unresolved. After the planned exclusion, the full design has rank 43 of 67; without clock terms it has rank 41 of 64. The clock terms add only two of three required dimensions, so the planned omnibus test is not estimable. The fixed place/date structure leaves one clock contrast aliased. No alternate model was substituted after this failure.

This is a reanalysis of the same S08-derived HICEAS 2017 table used in [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539) and [#1764](https://github.com/DenisSergeevitch/whales2human/pull/1764), not an independent test. A revised identifiable design or an independent minute table is needed. Even then, the result would concern detector yield only; there is no linked minute-level noise measurement, and no species or noise attribution follows from detector votes.
