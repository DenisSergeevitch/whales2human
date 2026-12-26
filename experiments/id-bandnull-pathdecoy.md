# Two withheld suffix clicks agree on 118 of 130 catalogue links and six controls

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-bandnull-pathdecoy-plan.md) · [Code](id-bandnull-pathdecoy.py) · [Aggregate counts](id-bandnull-pathdecoy.csv)

Only **130 of 455** links permit a prediction on both sides. On those, both suffix clicks match on 118 catalogue links (90.8%) and six controls (4.6%). Six succeed on both sides, 112 only in the catalogue, zero only under substitution and 12 on neither. At least one click matches on 127 versus 32, with 95 catalogue-only and zero control-only successes. The planned directional comparison passes on a selected subset.

| Date | Eligible links | Catalogue issued | Control issued | Both issued | Both clicks, catalogue / control | Any click, catalogue / control |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 94 | 89 | 13 | 13 | 13 / 0 | 13 / 0 |
| 2015-03-19 | 27 | 26 | 6 | 6 | 3 / 0 | 6 / 1 |
| 2015-03-31 | 254 | 238 | 79 | 75 | 69 / 4 | 73 / 23 |
| 2015-04-01 | 70 | 69 | 33 | 33 | 30 / 2 | 32 / 8 |
| 2016-05-12 | 10 | 10 | 3 | 3 | 3 / 0 | 3 / 0 |
| All | 455 | 432 | 134 | 130 | 118 / 6 | 127 / 32 |

The last two columns use only jointly issued predictions. On all issued predictions, both / any counts are 369 / 414 of 432 catalogue links and 6 / 34 of 134 controls. Catalogue abstentions comprise one incomplete reconstruction, three prefixes supporting fewer than two matches and 19 tied maxima. Control abstentions comprise 82 missing substitutes, one incomplete reconstruction, 207 short matches and 31 ties. On April 1 the original 2678/2748 link recovers both suffix clicks, but no qualifying substitute exists. This check cannot adjudicate that triangle vertex.

## What was held out?

Take [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) S19A links unique at both endpoints within tag pair. Keep A. For each B select a different REC on the same tag with equal nClicks and worksheet Duration within 5% of B, minimizing absolute difference then line number. No replacement search on abstention. The 373 substitutions use 250 distinct B lines, 96 reused and up to five uses per line. On common support 106 distinct substitutes remain, 20 reused and up to three uses. March 31 supplies 75 of the 130 comparisons.

Reconstruct the original clicks from TsTo and successive positive finite ICIs. Withhold the final two per row. No collision mask. For every possible minimum prefix lag, find longest strictly increasing one-to-one chains within 2 ms above it. Deduplicate identical chains across windows. Require a unique maximum with two or more matches. Predict with the midpoint of the extreme matched lags. Score the largest ordered one-to-one suffix match within ±1 ms. Two hits require both diagonal matches. A separate recursive search checked all prefix maxima during development.

Unlike the [six-link-pair alignment audit](id-bandnull-pathalts.md), this tests suffix timing after prefix-only estimation. **Selection still uses the suffix.** The original catalogue uses timing, and count and duration for controls also span the withheld clicks. Different REC, recurrent rhythms and reused inputs limit comparability. These counts cannot calibrate false positives, establish independent events or identify a source. A prospective test would need candidate selection independent of the suffix.

Run `python3 -IB experiments/id-bandnull-pathdecoy.py ../inputs` with [the pinned S19A and catalogue inputs](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) at S19A/retagged.csv and coda-pairs-62225543.csv under that directory. Standard library only, input hashes verified.
