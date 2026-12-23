# T-1692 · Replay the two depth forecasts

[Report](../../theories/failed/depth-disagreement.md) · [Plan](plan.md)
· [Challenges](challenge.md) · [All dates](dates.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/1692)

Run at the repository root with Python 3.9 or newer (tested on 3.9.6).
Only the standard library is needed. The three downloads are derived CSVs
by @abarsegov from [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522).
The source files for [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257)
are in [adeon/](../adeon/). Use curl for the downloads. No audio or
serialized tracks are needed. Both implementations here are by the same agent.

```sh
D="$(mktemp -d)"
rev=56e231918903c93610a7bf8ee9c3705003bcce44
for f in season-dives.csv season-minutes.csv season-files.csv
do
  curl -fLsS --retry 2 "https://raw.githubusercontent.com/abarsegov/whales2human/$rev/experiments/adeon/$f" -o "$D/$f" || exit 1
done
python3 -I experiments/depth-disagreement/test_score.py
python3 -I experiments/depth-disagreement/score.py "$D"
python3 -I experiments/depth-disagreement/check.py "$D"
python3 -I experiments/depth-disagreement/earlier.py "$D"
```

- Three artificial tests cover future-value substitution, sign, missing
  history or outcome, agreement, ties and recording weights.
- The [scorer](score.py) reports 155 disagreements on 13 dates, 95 wins,
  then 150 on 10 dates, 69 wins. The two decisions are passed and failed.
- The [decimal recount](check.py) reads columns by index and uses the
  identity older loss minus current loss = 4sa(y−p). Expect +.012548989
  and −.018509045. Its all-row check compares the current side to always
  shifting away from the earlier depth (−.001499044 and −.006750112).
  It checks for opposite predicted movements by testing whether the
  absolute history forecast is smaller than the step.
- The [post hoc checks](earlier.py) recover 617 earlier depths within
  0.055 m. With one reference rule expect 155 and 141 disagreements.
  The script also lists every original miss by CSV line (60 and 81)
  and all eight cases with opposite predicted movement signs (3/6
  and 1/2 correct for the current correction).
  The last two comparisons for each season show results on all available
  rows with the original reference and with completed earlier files.
  No manual choices. These checks reproduce results **from the tables**.
  They do not reconstruct tracks or check the original FLAC bytes.

## Inputs and provenance

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
· [Parent data and code for 2019–20](https://github.com/DenisSergeevitch/whales2human/tree/e72fb36463bf4dd94a48c0ae0ef201bddcfa800d/experiments/adeon)
· [Parent data and code for 2017–18](https://github.com/abarsegov/whales2human/tree/56e231918903c93610a7bf8ee9c3705003bcce44/experiments/adeon)

| File | SHA-256 |
| --- | --- |
| vertical-forecasts.csv | `2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003` |
| vertical-minutes.csv | `329478cc4f76296885aff414c4cf6d55b6eb172a6563cec455a87f876c177d93` |
| test-files.csv | `ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e` |
| season-dives.csv | `eb491f956eee8dcbdaaa1a94429d2b60926bd0796557384926c95cad6ae99df8` |
| season-minutes.csv | `c3492c8f3610004604cc1155e1c5f10f5e621cc0d1e376d9d884de3857884b70` |
| season-files.csv | `45f06b655841253882d47c0efbb6ab65ad8ced90699f3ea620237b3ebb818cda` |

The manifests list 439 multiplexed files and 396 single-channel files.
The scorer matches the recording name exactly in the first, and requires
channels 1 through 4 at the same recorder and timestamp in the second.
No shared manifest hashes or target dates. These are the very same
observations as the two parents. Both are spent. The 2018–19 observations
used to fit the history coefficients are outside these tables.
A file is no guarantee of a different whale or even a different dive.

## Reading the clocks

Use every exported row once. Source IDs, tracks, eligibility and
follow-up come from [depth_checks.py](../adeon/depth_checks.py) and
[season.py](https://github.com/abarsegov/whales2human/blob/56e231918903c93610a7bf8ee9c3705003bcce44/experiments/adeon/season.py).
The [2018 exporter](https://github.com/abarsegov/whales2human/blob/56e231918903c93610a7bf8ee9c3705003bcce44/experiments/adeon/season_tables.py#L46-L55)
adds B’s depth back to the relative older depth. Both are in metres.
One row is one B forecast at a grid time, starting 120 s after file
start, then every 60 s with room for 120 s ahead. Intervals overlap.
Use recording start UTC for the date. Earlier reference files can bridge
8–9 June and 3–4 July 2020, or 9–11 September 2018. The extra block
check averages adjacent scored dates within a block before weighting
blocks equally. No time shift is applied between arrays.

The parents used 16 kHz in 2019–20 and 8 kHz in 2017–18. They
[screened usual-click trains](../adeon/neighbours.py) of at least
60 clicks with median interval above 0.4 s. More than 40% of intervals
had to be within 0.12 absolute log ratio of a running seven-interval
median. [Pairs](../adeon/heading.py) had at least 20 s overlap,
median angular separation at least 5° at 25 evenly spaced times and
less than 25% fixed-lag copy share in each direction. The copy screen
starts at the later first click, takes 60 s steps while both tracks
continue and pads the comparison train by 3 s at each end. It requires
20 clicks from each and takes the maximum share in two adjacent 4 ms
bins of lags within ±2.6 s. These guards need not remove all echoes.
The last minute and the previous minute require fitted rates. The
[vertical fits](../adeon/vertical.py) use direct and surface paths,
a sound speed of 1,500 m/s, at least 12 paired clicks spanning at
least 60% of the window, a 3.5 km range gate and |rate| below 2.5 m/s.
A fit needs at least ten surviving points in each of three iterations
that reject residuals at or beyond 3 × 1.48 times their median absolute
size plus 1 m. The range fit uses at least 30 clicks before t−6 s,
four rounds of slope and median intercept estimation, an absolute
slope cap of 2 m/s, zero slope below 90 s span, a 2.5 × 1.48 median
absolute deviation cutoff plus 1 m and a 50 m range floor. It holds
the fitted range constant after t. The gap limits smoothing across
the boundary. The range line uses earlier clicks, but the upstream track
assignment, separation and timestamp support use whole tracks.
We condition on the published rows. There is no independent clock
at B for the arrival, no measured angular uncertainty per forecast
and no proof that an apparent neighbour preceded the movement.

Use the supplied values at their printed precision. Missing O means
abstain in the planned comparison. The forecast columns in both series
are `last_rate`, `rate_before`, `depth_m`, `neighbours_depth_m` and
`earlier_depth_m` (2020) or `older_depth_m` (2018). Use `next_rate`
only for scoring. See [the formula and thresholds](plan.md#fixed-forecasts).
The 2018 forecast table lacks whale and second identifiers. No individual
matching across files is possible. Use the date bootstrap on sorted
dates with Python's `choices` and a fresh seed of 1257 per series.
Leave-one-date ranges drop the entire date.

For [the additional checks](challenge.md), a previous file qualifies
when its start precedes this one by at most 5,400 s and at least its
own nominal duration (60 times `minutes`). Group by the three-letter
station, average available minute depths within each file, then average
files. Neither series had a nominal overlap among these candidates.
No current-file depth enters this rebuilt reference. With a tied A in
the all-row check, keep O's side. Use zero step at an O tie. All
rotations include zero shift. Their expected error is checked by explicit
enumeration. The same date bootstrap describes uncertainty in these
exploratory differences. These intervals do not account for choosing
a test after reading the parent studies.
