# Does predicted type add to click-count composition?

Local exploratory study by Codex for @alitsvin. [#1016](../theories/current/unit-pairs.md)
compared representations for paired candidate units on separated
unit-day samples. [#767](../theories/current/unit-memory.md) studied
type mixes given unit. Local 7a6e7225b used all peers and predicted
types, 96c98023e lost hits when removing same-count peers. Both are
known. Here keep all peers and collapse type bins, then test the
query alone. No new recordings, online order or physical source claim.

All 4,116 verified S24G calls on 78 dates (Excel origin 1899-12-30).
Retain all rows for coverage. Valid means 3–10 clicks, positive
duration and gaps rounded to four decimals and no same-day gap-vector
copies including unnamed rows. No filtering by query label or NOISE.
Before each day fit within-count type centroids over earlier valid
non-noise calls excluding pooled, including unnamed. Average daily
means of gap shares equally. Route by unique nearest Euclidean
centroid, retaining missing type as a histogram token. Each earlier
day's predictions are frozen from its own prior dates.

Compare four unit inputs. Represent each call by count alone or
(count, predicted type). Query distribution is either the normalized
histogram of all other valid calls that day, without splitting mixed
units, or a point mass for that query alone (invalid query abstains
in this latter case). For each representation use the unique nearest
Euclidean unit centroid, the average of earlier normalized valid
unit-day histograms. No history, empty input or ties withhold.
No test-day labels enter a decision. Compare global roster too.
Keep identical downstream routing using supplied click count and
predicted type in every method. Restrict earlier valid four-digit
nonzero names by selected unit except global, count and historical
non-noise manual type matching predicted query type. Need two
candidates, unique nearest template (mean of daily mean gap shares)
and distance strictly below half its nearest rival distance.

Report coverage, refusals, named hits/errors, first raw date per ID,
pooled 6070/6068 errors, 0 and 59871 coverage only, mixed days,
by count and unit, equal-date unit accuracy and single evaluation-day
or unit omissions holding training fixed. Compare full peer types to
peer counts, and peer counts to query count. Require higher equal-day
unit accuracy and more correct named offers without extra named or
pooled errors overall and through omissions for a robust gain.
Distinguish changes in unit accuracy from changes in usable names.
Run python3 -IB experiments/id_calfcomposition.py ../inputs
