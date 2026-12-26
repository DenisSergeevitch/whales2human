# Does a different day's batch give the same unit and name gains?

Local exploratory sensitivity for @alitsvin by Codex. Calfcontext
(7a6e7225b) found 125 named hits, 83 errors and 107 unscored offers.
[#767](../theories/current/unit-memory.md) compared unit-day type
mixes. [#1016](../theories/current/unit-pairs.md) classified separated
unit days. Neither replaces a mixed query batch while purging that
donor from training. Prior outcomes known. Local search only. No
new recordings, online claim, verified caller, listener or action.

Keep all 4,116 S24G calls and 78 calendar dates. Excel serial day
from 1899-12-30. Require 3–10 clicks, positive duration and gaps at
four decimals and no same-day exact gap-vector duplicates for context,
training and naming. Retain all queries for coverage. For every test
date pair with **every strictly earlier date** as donor. Rebuild
calfcontext from scratch excluding that donor from every earlier
training stage, including the predictions used in later training
histograms. Start after two earlier dates, so one remains for fitting.
Never use test or donor labels to select a batch or route a query.

Fit type by unique nearest Euclidean centroid of ordered gap shares
within count, averaging daily means over earlier non-noise calls
including unnamed, excluding pooled. Freeze each training day's
predictions from its own prior dates. Unit centroids average daily
unit histograms equally of (count,predicted type or missing token).
For each test query compare its day's valid peers excluding the query
against all valid donor calls, routing both using the same fitted
test-date type centroids. Normalize each batch to sum one. No size
matching, report sensitivity to the one closest earlier donor by
absolute valid count versus test-day count minus one, ties latest.
Select unique nearest Euclidean unit or withhold on tie/no batch.
Also compare most frequent prior unit by number of valid unit-days
excluding donor, abstaining on ties. Use identical test query route
and earlier named roster across methods. At least two same-unit,
count and type nonzero four-digit IDs from earlier valid non-noise
rows. Nearest daily-balanced mean gap shares must be unique and
within strictly half its nearest rival distance.

Average donors equally per test day, then pool calls and show equal
date accuracy. Report by date, unit, four-digit named, pooled
6070/6068 and unscored zero/59871, and exclude one date or unit
from scoring without changing history. Compare all name offers,
correct, named wrong, pooled errors and unscored. For each day-donor
pair equalize budgets in expectation by uniformly thinning each
method to the smaller total offers versus real, never using outcome
or name availability for thinning. Also report named coverage by unit
and guesses of units with any enrolled name versus other units.
Require higher equal-day unit accuracy and more correct named offers
without more named or pooled errors at matched budget versus donors
through each omission. This counterfactual comparison does not assume
exchangeable dates. Run python3 -IB
experiments/id_calfcontextnull.py ../inputs
