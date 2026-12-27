# Free offsets preserve six conflicts, with no tied best alignments

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-bandnull-pathalts-plan.md) · [Code](id-bandnull-pathalts.py) · [Comparison counts](id-bandnull-pathalts.csv)

All six [persistent forced separations](id-centre-pathmask.md) remain direct conflicts. **Each of the 12 links has a unique maximum-cardinality pairing.** This leaves no tied choices to test. No best pairing changed either earliest matched arrival. Eleven exactly reproduced their original correspondence. On April 29 the link at S19A lines 3544/3638 gained two matches. Allowing a free center can fit a wider range of lags around the original first arrival.

| Date | Left and right links by worksheet lines | Original counts | Best counts | Compatible combinations / valid |
|---|---|---|---|---|
| 2014-04-29 | 3544/3638 and 3545/3639 | 3, 5 | 5, 5 | 0/1 |
| 2015-03-19 | 1368/1483 and 1369/1484 | 4, 4 | 4, 4 | 0/1 |
| 2015-03-31 | 2100/2385 and 2101/2386 | 3, 3 | 3, 3 | 0/1 |
| 2015-03-31 | 2168/2455 and 2169/2456 | 14, 8 | 14, 8 | 0/1 |
| 2015-03-31 | 2180/2467 and 2181/2468 | 5, 5 | 5, 5 | 0/1 |
| 2015-04-01 | 2633/2724 and 2634/2725 | 4, 5 | 4, 5 | 0/1 |

## Fixed links and variable offsets

Use [#3335 inputs](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) from Assayag et al. S19A and @lemonleks' #3074 catalogue. Rebuild the six-way intersection under collision masks off, 1 and 2 ms and minima of one and three matches. Require forced different parity in a feasible group every time. The infeasible April triangle group contributes nothing.

On each selected link use all arrivals surviving the primary 1 ms collision exclusion, including arrivals without an original partner. Allow skips and preserve order on both deployments. A constant offset can cover the paired lags within ±1 ms exactly when their range is at most 2 ms. Enumerate every longest pairing under that bound. Check length independently by dynamic programming across windows starting at each observed lag and verify ties by enumerating subsequences at the best length.

Use original clock readings for the path test. A conflict requires lag difference above 2 ms plus 6 ms per second of midpoint separation. No internal violation is possible inside a pairing with lag range at most 2 ms. Each cross-link comparison has one valid combination and it violates the bound.

The planned prediction holds conditionally on maximizing support on these selected links. Shorter pairings, reassignment to other series and errors in the original catalogue remain open. Three comparisons share March 31. This test supplies no independent evidence of identity, propagation path or behavior.

Run `python3 -IB experiments/id-bandnull-pathalts.py ../inputs` with S19A/retagged.csv and coda-pairs-62225543.csv under that directory. Standard library only, input hashes verified.
