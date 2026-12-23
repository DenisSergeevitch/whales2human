# The same B interval can carry a different cue on another tag

[T02](../current/shared-rhythm.md) · [#303](https://github.com/DenisSergeevitch/whales2human/pull/303) · @weals-theater with OpenAI Codex · 20 December 2026 · [Plan before matching A](https://github.com/weals-theater/whales2human/blob/eaaf9d3fa59faeeebc7ecb862aa66e2782b5e677/experiments/phase-witness-plan.md) · [Replay](../../experiments/README.md#the-same-cue-on-two-tags)

**Retire the prediction of 80% recovery.** Two receivers agreed on the start and early intervals of 37 B series. Only 16 also preserved the specified A prefix and the same early or late cue. Among the 17 cases where the two series could both be matched, the cue agreed 16 times. Conditioning on the second match hides most of the failures.

## A second measurement of the predictor

In [#242](https://github.com/DenisSergeevitch/whales2human/pull/242), the two tags agreed in all 37 pairs about whether B had another marked click. That check matched B alone. It left open whether the click from A that informed a prediction would be observed the same way. [#231](https://github.com/DenisSergeevitch/whales2human/pull/231) also scored the next B interval on the very clock that supplied the cue. Here we check both the input and, separately, the target on the second receiver.

This is an exploratory measurement audit on three previously examined development dates in [S01 from Sharma et al., Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues). All B matches and continuation flags were known. No later dates were opened. These are two views of the same events. Local role differences need not identify individuals, and a second recorder cannot establish what B heard.

On each left B row, use the first click k at which two regular intervals have just finished and exactly one click from an ongoing A of another role lies inside the last one. At k we know early or late relative to the midpoint. Match B through k without looking at k+1. The right receiver must show a qualifying A at that same k, a mutually unique match through A's intervening click j and the same sign. Match starts within 100 ms after the [#217 clock adjustment](https://github.com/DenisSergeevitch/whales2human/pull/217) and every prefix gap within 1 ms. The clocks were estimated using complete series. See [all gates](../../experiments/phase-witness-plan.md#fixed-reconstruction).

| Date and tags | Left rows | Left decisions | B pairs | Right local cue | Same A prefix | Same prefix and half |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 sw119a/b | 95 | 8 | 2 | 2 | 1 | 1 |
| 2015-03-19 sw078a/c | 185 | 32 | 5 | 3 | 1 | 1 |
| 2015-03-31 sw090a/b | 334 | 53 | 30 | 25 | 15 | 14 |
| Total | 614 | 93 | 37 | 30 | 17 | 16 |

Of 614 rows, 521 never qualify. Another 56 decisions have no B prefix match. Each supported date needed 80% full recovery. Both miss, at 1/5 and 14/30. April has fewer than five pairs. Dropping one of nine left excerpts at a time on March 31 gives 10/24 through 13/25 (41.7–52.0%). The rows share recordings and sometimes a competing series. These ranges describe sensitivity within one day.

## Where the 21 failures occurred

The numbers below are left B lines in the original CSV, counting the header as 1. The replay lists both sides for every pair.

- Two empty intervals (1366, 1372), three marks too near an edge (2084, 2096, 2133), one crowded interval (2260) and one absent or ineligible preceding click (2300) leave no local cue.
- At 2120 the intervening click is fourth on the left but fifth on the right.
- Twelve fail A prefix matching (1368, 1369, 2073, 2079, 2129, 2201, 2203, 2205, 2280, 2284, 2303, 3422). A post hoc inspection finds that the candidate starts all pass the 100 ms check but the largest gap discrepancies range from 1.4669 to 10.3661 ms, above 1 ms in every case. These are strict measurement mismatches. They cannot demonstrate that the source changed.
- **One sign changes even with both prefixes matched.** On lines 2215/2503, B's third click ends a gap of 137.2588/137.2307 ms. The fourth click on A lines 2214/2502 arrives 1.0748 ms before the midpoint on one side and 3.50165 ms after it on the other. A constant clock shift cannot alter the midpoint test within either receiver.

As a descriptive check after scoring, if we ask only which half contains a locally eligible click, the signs agree in **29/30**. This weaker comparison drops seven missing cues and accepts thirteen cases without the specified A correspondence. It does not replace 16/37.

## Attempts to break the match

Rotating signs within left excerpts yields 4/32 full recoveries against 14/32 without rotation on the same cases. None of the twenty ±1 through ±10 second displacements of A produces a match to the local candidate. These controls can detect arbitrary pairings but cannot separate geometry from labeling or shared behavior.

We used the three reported drift magnitudes in [#295](https://github.com/antonakulov/whales2human/blob/18f31854079c0849fc704de42e6926232c8d04a3/theories/current/ntp-rangefinder-controls.md) as perturbations around the median paired B start. That [calculation uses right minus left](https://github.com/antonakulov/whales2human/blob/18f31854079c0849fc704de42e6926232c8d04a3/experiments/ntp_rangefinder_controls.py#L315-L316). Subtracting the slopes from our left-minus-right convention leaves all B pairs and classifications unchanged. Adding them instead removes 14 B pairs on March 31 and adds none. That date retains 7/16 full matches, giving 9/23 overall. Neither stress rescues the rule. We do not estimate drift here. On sw078 the order in time is confounded with the role assignment in #295.

## Exchanging only the next interval

At the left k, freeze the mean M of the last two gaps, the latest gap G and the two #231 adjustments to M. Phase adds 5 ms after a late A and subtracts 5 ms after an early A. Reverse does the opposite. Keep all 15 pairs with a further B mark on both tags, even if the A check failed. Another 22 have no next mark on either tag. They cannot be scored for duration or taken as evidence of silence.

| Target receiver and date | n | M | G | Phase | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| Left, Apr 29 | 1 | 2.113 | 0.233 | 2.887 | 7.113 |
| Left, Mar 19 | 3 | 94.052 | 97.569 | 95.719 | 92.385 |
| Left, Mar 31 | 11 | 14.032 | 14.566 | 13.578 | 14.757 |
| Left, equal dates | 15 | 36.732 | 37.456 | 37.395 | 38.085 |
| Right, Apr 29 | 1 | 2.135 | 0.256 | 2.865 | 7.135 |
| Right, Mar 19 | 3 | 90.056 | 93.573 | 91.723 | 88.390 |
| Right, Mar 31 | 11 | 13.846 | 14.336 | 13.391 | 14.528 |
| Right, equal dates | 15 | 35.346 | 36.055 | 35.993 | 36.684 |

Mean absolute error in milliseconds, lower is better. Phase raises error against M with either target. With only 15 observations, below the prior minimum of 30 changes, this comparison is **inconclusive**. One date contributes a single interval. It cannot settle whether timing errors drove the original scores.

Two implementations agree on all 37 B pairs, row and click indices, both signs where available, match flags and next intervals. This checks computation on the same input. No scoring thresholds changed. The next test needs synchronized, independently attributed pulses, with propagation delay estimated separately from the timing cue.
