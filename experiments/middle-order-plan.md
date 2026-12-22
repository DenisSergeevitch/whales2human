# Which way round is a seven-click coda?

@weals-theater with OpenAI Codex · [T03](../theories/current/endings.md).
A fixed-length diagnostic after the seventh click and catalogue boundary,
not a forecast of a listener. No independent caller, recipient or behavior
is available. Can the middle of a rhythm distinguish recorded order from
its reversal after removing both outer gaps and smooth tempo drift?
[#84](../theories/failed/syntax.md) and
[#412](https://github.com/DenisSergeevitch/whales2human/pull/412)
used earlier gaps to predict later ones. We score order itself.

## Rule frozen before checking direction

Take exactly seven marked clicks. Discard gaps 1 and 6. Let a,b,c,d
be gaps 2 through 5, each at least 15 ms. A smooth constant multiplier
from a to d changes the gap by (d/a)^(1/3) per step. Compare c/b to
this multiplier. The shape vote is the sign of a c³ − d b³.
It reverses on reversal and is invariant to changing the tempo or
multiplying successive gaps by any geometric progression. The simple
rival uses only the net trend, the sign of d − a. Annotation cuts or
regional repertoires could still align these votes with time.

Learn **one sign for each rule** on [S01](../SOURCES.md#s01-dominica-dialogues)
DominicaCodas, 2005–2012. Take the more frequent sign averaging first
within dates then over dates, choosing positive on an exact training
tie. Choose as forward the orientation with that sign. Score one
per correct row, zero per wrong row, half per tie. Never score both
orientations as two trials. Reversal keeps duration, every gap value,
the smoothness of adjacent differences and the number of clicks.
Guessing gives 50%. Score all test dates with signs frozen. No refit.

The test is [S02](../SOURCES.md#s02-pacific-codas) v2. Ask for ≥55%
with equal date weights, at least two percentage points above net trend
and >50% omitting any one year. Require >50% also in the separate
[S03](../SOURCES.md#s03-galapagos-codas) challenge. A missed target
fails. Require ≥20 dates and 100 rows each in S01 and S02 and ≥5 dates
and 25 rows in S03 or call the affected panel inconclusive.

## Checks

Require complete dates consistent with year as in #84. Keep the first
copy of identical complete gap lists per date. No catalogue row ordering
or spectral labels. Report exclusions, all date scores, group influence,
row misses, ties and a 10,000-draw date bootstrap interval on S02 for
score and paired advantage. Separately show near-level interiors
(larger of a,d at most 1.05 times smaller), S02 without Galápagos,
and the same rules one more gap in from each end in exactly nine-click
codas (gaps 3 through 6). None changes the decision. Check separately
by direct scoring of both orientations.

Exploratory reuse. Earlier work used these files and I checked length
support, published examples and prior analyses before planning. No new
recordings. A positive would warrant blind time-order tests on
unsegmented audio with independent click assignments.

Replay: `python3 -I experiments/middle_order.py "$D" --rows` with pinned
original CSVs in S01/, S02/ and S03/. Report retained originals and
the table of decisions by source, date and input line.
