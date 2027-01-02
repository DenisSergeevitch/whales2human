# Intake amendment · 2026-12-29

The first replay stopped on a prefixed Caribbean coda number before comparing any opening orders. The manifest contains 422 `DSWP`, 89 `EJ`, and 57 `WAT` prefixed CAR keys, plus 250 bare CAR numbers and 1,411 bare BAL numbers. The original integer-only rule aborts at intake and yields no scores. The original archive study used these coda numbers as strings.

Accept bare ASCII decimal digits or an exact `DSWP`, `EJ`, or `WAT` prefix followed by ASCII decimal digits. Require the integral suffix to be positive. Use the pair (numeric suffix, prefix) as the ID for uniqueness within region and for choosing the lowest ID or breaking donor ties. The bare form has empty prefix. Apply the known repeat list to BAL bare IDs only. All other parts of the frozen plan apply. No orientation scores were inspected before this amendment.
