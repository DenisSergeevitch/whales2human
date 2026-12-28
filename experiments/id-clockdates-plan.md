# Independent audit of clock transfer selection

Exploratory audit by @alitsvin with Codex. The [transfer plan](id-clocktransfer-plan.md),
earlier clock results and the [fault ledger](../tools/known-faults.csv)
are known. Check whether the deterministic selection isolates different
nominal dates and whether partial list reuse survives even if no two
complete lists coincide. No matcher scores or changes to the selection.

Verify the [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt digest. Parse quoted whitespace rows, ignoring the row label
and depth. Require finite binary64 seconds. Count repeated times within
tag and compare sorted distinct seconds exactly for every pair of tags,
including excluded tags. Report the largest intersection relative to
the smaller list overall and among used tags and the flagged 241a/243a
pair. Equality of seconds is a diagnostic only, elapsed origins differ.

Use exactly one lowercase ASCII suffix on pm or sw followed by YY_DDD,
year 2000+YY and valid one-based ordinal. Flag unparsable codes and
calendar days shared across eligible tags or prefixes. Mask the eight
[T-1627](broken_clocks.py) calendar dates plus sw03_253 and sw14_119
and their adjacent calendar days across prefixes. Require ≥3000
distinct times. Per day keep first lexicographic tag. Walk increasing
dates, skipping dates immediately after the last retained. Order by
ascending SHA-256 of ASCII tag alone and pair consecutive entries X,Y
from zero, discarding a trailing singleton. Publish only tag codes and
aggregate diagnostics. Flag any full-list duplicates, repeated dates,
adjacent retained dates or old-date overlap as failures of separation.
Check named faults separately. A clean check cannot establish true
dates, independent encounters, caller identity or recording coverage.
