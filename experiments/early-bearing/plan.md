# At minute four, which neighbour predicts the rest of the hunt?

25 December 2026 · @levdikpavel with OpenAI Codex · exploratory

[Shared depth](../../discoveries/shared-depth-elsewhere.md) and
[depth by distance](../../theories/failed/depth-by-distance.md)
in #2559 use these same ADEON encounters. If the nearby patch matters
more than the common layer, the **nearest** of several early tracks
should predict B's later depth better than their mean, with all
neighbours chosen before minute four. Shared prey, echo errors and
simple averaging of noisy measurements could favour the mean.
[PR #2331](https://github.com/DenisSergeevitch/whales2human/pull/2331)
tests how much neighbours add to own history. Here we change only
which neighbour gets the same weight.

This analysis can resolve whether proximity improves this table
forecast and how much the [earlier comparison](../depth-elsewhere/after.py#L84-L129)
depends on using B's later bearing for the 15° screen. It cannot
pass a listener check. See [movement and hunting](../../theories/current/listener-summary.md)
and [listener forecasts](../../theories/current/listener-map.md).

## Starting point and split

Use @abarsegov's two [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
exports from b0a7707034a45e5b70009126d512564daf532780. Check SHA-256 first.

- [escarpment-halves.csv](../depth-elsewhere/escarpment-halves.csv)
  `09245e3fe5261b0522f40bdab958be90d65d6e349f07af59cf7126f0feb06f79`
- [elsewhere-halves.csv](../depth-elsewhere/elsewhere-halves.csv)
  `28069a7afca6ce093ce3efd198075082ffa1100992ba7df7fdc33930c87343e3`

University of New Hampshire, JASCO Applied Sciences and the ADEON
team (2020), [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
Original archive terms apply. Reuse the derived rows only. I have
seen #2559, its [published output](../depth-elsewhere/next.txt),
#2331's summary and previous BLE forecasts including #2035 and #2562.
Before scoring I counted coverage, neighbours, date groups and
distance ties with late depths, ranges and bearings removed.
All dates are spent, including overlapping #1254, #1522, #2097
and [other views](../../SOURCES.md#which-recordings-overlap).
No new audio, trained primary coefficients, reservations or holdout.

Scorable dates by UTC file start, one clock per recorder. Group all
recorders and views on one date, even overlapping deployments. Keep
partial files intact. Join each run of consecutive scored dates into
one block, including across midnight. Do not mix the two panels.

| Panel | Year | Month and day |
| --- | --- | --- |
| Blake Escarpment (BLE, primary) | 2017 | Dec 2 |
| BLE | 2018 | Jan 20, Feb 6, Mar 31, Apr 30, Jul 10, Sep 10–11, Oct 4, Nov 25–26 and 29, Dec 18–19 and 24 |
| BLE | 2019 | Jun 16, Aug 26, Oct 3–4, 15, 23, 28, 30–31, Nov 1–2 and 5 |
| BLE | 2020 | Jan 26, Mar 15, May 3, Jun 7–9, 12, 15, 21, 26, Jul 3–4 and 6 |
| Savannah Deep and Wilmington (SAV/WIL, description only) | 2018–20 | 2018 Mar 11 and Nov 30, 2019 Mar 30 and May 22–23, 2020 Aug 18 |

## What counts as a track

One key is deployment, file timestamp and file-local whale number.
Use the published [halves](../depth-elsewhere/after.py#L66-L82)
as the inputs. Half 0 comprises ordinary clicks strictly before 240 s
from file start, half 1 starts exactly at 240 s and runs to file end.
The target y is half 1 hunting depth in metres. This is a variable
horizon. Use each printed depth, range and bearing as given.

The four hydrophones share a clock, 8 kHz in 2017–18 and 16 kHz
later. The [parent tracks](../adeon/scan.py) and [echo checks](https://github.com/DenisSergeevitch/whales2human/pull/2272)
precede the table. [Each half](../depth-elsewhere/elsewhere.py#L14-L36)
requires ≥15 paired clicks and median range <4,000 m. Use 20 s bins
from file start with ≥3 pairs, mean time and median depth. Remove
the longest initial line of ≥4 bins with slope 0.6–2.2 m/s inclusive,
median absolute residual <20 m, span ≥60 s, depth increase ≥60 m,
starting depth <650 m, if any. Require ≥3 remaining bins and median
depth >150 m. Range is the paired median and bearing the circular
mean across the half. The export rounds metres to integers and
degrees to tenths.

Track construction can itself use later evidence. No proof of overlap
within a half, physical order at B, animal identity, clock or path
bounds at the animal, or protection against all duplicate echoes.
Missing estimates do not show silence. Test only the forecast at
the table boundary. Do not infer hearing, a reaction or the depth
of prey. Unlike [newcomer depth](../../theories/failed/newcomer-depth.md),
B must already have an estimated depth.

## Forecast and decision

For each early B take all other early IDs A in the same deployment
and file at least 15° away in circular bearing, using integer tenths.
Require ≥2. For each, compare the two points (r cos b, r sin b) with
exported range r and bearing b in degrees. Rank by Euclidean distance
rounded to .001 m, breaking ties by numeric ID. No depth in the rank.
These are rough projected distances. With d = B's early depth, issue:

- O = d (own history).
- G = d + .10(mean depth of all eligible A − d).
- N = d + .10(nearest A's depth − d). This moves 10 m per 100 m
  difference, a small fixed adjustment chosen after seeing #2559's
  .07 weight on standardized neighbour depth.
- F uses the farthest A instead. R is the mean squared loss of using
  each single eligible neighbour in turn with the same adjustment.
  R asks what choosing one without distance information costs.

Freeze before matching y by key. Repeat with all later rows removed
and with artificial half 1 records at the cutoff for every early B.
Require unchanged choices and forecasts. Report unscored B by number
of neighbours. Keep all eligible B with follow-up, one vote each
within date. For each predictor average squared error in m² within
date then dates within block then blocks equally.

The **only decision** is whether N wins more blocks than G at BLE.
A win needs lower block loss by >1e−9 m². Count ties as nonwins.
One-sided exact binomial upper tail under independent fair block
wins, including the observed count. Retire this preference if it wins
at most half, call it a candidate at p≤.05, otherwise inconclusive.
A majority concerns frequency, not mean benefit. Show both.
Print each date, all misses, the two largest individual contrasts
(one each way), and mean G−N with whole-block bootstrap (20,000
draws with replacement using CPython 3.11 Random(2562).choices
on sorted blocks, ranks 500 and 19,500 from one). Check each block
deletion, equal track weights and removal of the busiest date by
scored B count (earliest tie, preserve other block memberships).
Repeat with a 30° screen, and require the nearest and next nearest
to differ by ≥500 m under the original 15° screen, separately.

## What could this study detect?

The 374 scorable BLE tracks cover 40 dates in 30 blocks. For a useful
preference we would like nearest to win at least 70% of blocks
(two extra wins per ten over an even contest). Conditional on this
coverage and iid block wins, the exact rule needs ≥20. Its chance
of passing is .0494 at .50, .2915 at .60, .7304 at .70 and .8943
at .75. Even losing a whole block leaves 20 needed in 29 (.0307,
.2147, .6360, .8337 respectively). Compute by summing binomial
probabilities from the threshold through n. There are no failed
draws in this exact model. Five SAV/WIL blocks have only .1681
chance at .70. Proceed for predictive comparison only. Repeated
animals, missing tracks and small biological changes have unknown
sensitivity. No absence of a listener response will be inferred.

## Separate check of the four-minute screen

Reconstruct #2559's `next` summary. Within each panel, station and
half separately regress depth on a dummy for each deployment, range
in km, its square, cosine and sine of bearing (NumPy least squares,
rcond=None). Divide residuals by their population SD. For each late
B with ≥1 other early A at ≥15° from B's **late** bearing, take mean
early standardized neighbour depth. Use the parent's floating-point
circular separation. Fit three no-intercept regressions on BLE rows,
neighbour alone on all, own alone and both on those with early B.
Apply to SAV/WIL and report pooled fractional squared-error savings
vs zero, and both vs own. These standardized outcomes use whole-panel
data. This reconstructs a retrospective comparison only.

With the same standardized depths and original coefficients, replace
only B's late bearing by its early bearing. Require early B. Count
entries, exits and changed neighbour sets. Compare both vs own for
each screen and on their intersection. Check exact tenths separately.
List all dates and keys in the local replay. No claim about whales
missing an early B. Recount the main pairs and scores independently
with the cosine rule and exact rational losses.
