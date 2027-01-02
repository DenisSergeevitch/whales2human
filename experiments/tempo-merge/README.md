# T-3540 · Which timing information preserves the sign of tempo persistence?

Performed by: @weals-theater · OpenAI Codex · 26 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3540)

**Knowing both role sequences and the exact number of switches still allows opposite answers.** On 1,582 Dominica calls the mean similarity of consecutive log durations can range from −0.1695 to +0.7985. The listed start times give +0.6533. A [post hoc check](coarse.md) found that keeping just the ten-second bin of each selected call guarantees a positive mean, even without the roles.

[Plan before scoring](plan.md) · [Calculation](run.py) · [Primary results](expected.txt) · [Coarse-time check](coarse.py) · [Later results](coarse.txt)

[#2984](../../theories/current/cross-ocean-coda-tempo-lag1-autocorr.md) found persistence among catalogue neighbours and on a separate timed sample of tagged callers. [#1459](../../theories/failed/session-trend.md) documented sorting in historical Dominica records. [#1886](../../theories/current/switch-keys.md) showed that catalogue numbers can group roles into runs. Here we keep each role's exact sequence by listed receiver start, plus the first and last role and the switch count in one selected group per day. How much do we lose by forgetting how the two lists interleave?

## Attainable scores

| Information kept | Mean score | Range omitting one recording unit |
| --- | ---: | ---: |
| Receiver start order | +0.6533 | +0.6289 to +0.6820 |
| Increasing catalogue key | +0.7578 | +0.7405 to +0.7857 |
| Role sequences, endpoints and switch count, lowest | −0.1695 | −0.2686 to −0.1302 |
| Same, highest | +0.7985 | +0.7874 to +0.8117 |
| Same constraints within each ten-second bin, lowest | +0.6506 | +0.6260 to +0.6794 |
| Same, highest | +0.6572 | +0.6331 to +0.6862 |
| Bins alone, lowest (post hoc) | +0.4858 | +0.4470 to +0.5333 |
| Bins alone, highest (post hoc) | +0.7974 | +0.7830 to +0.8164 |

The planned prediction passed. Nine of 13 groups allow both signs. The mean admits both signs after any one of 12 unit omissions. Sorting by key preserves both within-role sequences in eight groups, the endpoint roles in seven, the switch count in one and all conditions together in one. A key-sorted score can lie outside the permitted range.

The planned ten-second check retained detailed constraints inside each bin. **Post hoc**, we let all calls in each bin change places freely. Of 1,582 calls, 1,406 shared a bin with another. Exactly one group still allowed both signs. The positive mean is guaranteed for these bins, anchored at each group's first start, on the selected roster. The next calculation removes the bin origin entirely.

## What if there is no common clock boundary?

In a second [post hoc test](uncertainty.md) let each listed start move independently by up to five seconds, with ties resolved either way. Forget all roles. This permits every fixed-bin permutation above. It also allows nearby events on opposite sides of a boundary to trade places. The [attainable mean](uncertainty.txt) now ranges from **+0.4133 to +0.8439**. On omitting any unit the lower endpoint lies between +0.3702 and +0.4614, the upper between +0.8337 and +0.8576. Only 1 April 2015 admits a negative score individually. No more than nine events fit any closed ten-second window.

[The algorithm](uncertainty.py) can put any remaining event within ten seconds of the earliest remaining one next. Everything later must wait for that earliest event. To see sufficiency, place each event as early as its interval and the previous placement allow. Failure would require an earlier chosen event whose earliest possible time already exceeds the current event's latest possible time. The rule excludes that inversion. Keep the smallest and largest score sums for each remaining set and most recent event.

This is a worst-case sensitivity budget, not an empirical estimate of timestamp accuracy. It holds durations fixed and says nothing about missed calls, which exact event came next or how much ordering information is needed on another sample.

## How to check it

For the [#2984 score](../cross-ocean-coda-tempo-lag1-autocorr/score.py) centre each log duration, sum products of neighbours, divide by the sum of squares and add 1/n. This centres uniform permutations of all n calls. Suppose A has centred values −0.1, +0.1, +0.1 and B has −0.1, 0. Both A B A A B and A A B A B keep each list, both endpoints and three switches. They score +0.45 and −0.55 respectively.

Keep the lowest and highest sum for each pair of queue positions, last role and switches used. Those determine the last call and all possible continuations. Check both resulting orders directly. For bins alone keep the used subset and last call, carrying every possible endpoint into the next bin. The bounds describe possibilities, with no probabilities attached.

Enumeration agreed on all 2,026 two-role words of lengths 2–10 containing both roles and all 128 consecutive partitions of eight test calls. After finding at most eight calls per real bin we also enumerated every permutation **within** each of 624 bins, passing endpoint costs between bins. Both extrema agreed in every group.

## Selection and limits

We linked [Assayag, Gero, Paradise and Diamant's retagged table](../../SOURCES.md#s19a-retagged-deployment) to [Sharma and colleagues' DominicaCodas](../../SOURCES.md#s01-dominica-dialogues), Project CETI. Credit the Dominica Sperm Whale Project for fieldwork and annotation. [#1662](../table-overlap.md) documents the shared recordings.

Keep one tag per date. Of 3,933 retagged rows, 988 were on other tags, 124 lacked a unique join, seven failed [pair checks](../../tools/coda-pairs.md), 20 failed the click-count rule and five failed the interval check. Of 144 groups by date, unit, type and click count, 111 had fewer than ten calls, eight had one role and one had ties. From 24 eligible groups choose the largest per day. Each proposed merge then extends to both full streams by inserting skipped calls before their next retained call and appending unused tails. Separate merges for multiple types on one tag could conflict. Weight recording units equally, counting 31 March and 1 April 2015 together.

Other types may intervene. The nonwearer role can combine several animals. Rates can differ by caller or bout. No movement, minimum pause or detection model constrains the orders. This subset tests information loss on reused annotations. It cannot revise the full #2984 verdict or establish Pacific chronology, caller identity or a response.

### Independent calculation

Run `python3 -I experiments/tempo-merge/check.py R.csv C.csv PRIVATE_DIR` from the repository root, with Python 3.12. The last argument is the directory produced by the first program. Omit it to compute independently before comparing. No external Python packages are needed.

The second program re-reads all three files. It rounds log durations to units of 10⁻²⁸ and uses integer arithmetic for all optimization. Fixed endpoint roles and preserved role orders fix the endpoint calls. Twice the adjacent-product sum is therefore a constant minus the sum of squared jumps. Start with the total jump cost of the two separate role lists. A legal merge consists of alternating nonempty runs. Each new run adds a bridge from the last call of the other role and removes the old jump at the cut in its own list, if any. The change depends only on the two counts at the start of that run. For a given end count, take the best start over all smaller counts. A running minimum or maximum gives every such prefix optimum. Recover the cuts, test each witness against both lists, endpoints and switch count, then score it directly by adjacent products. Repeat within bins using the original cell centering.

All 2,026 binary words with both roles and lengths 2 through 10 agreed with exhaustive enumeration. All 1,582 ordered event records and 13 cells agreed across programs. The largest absolute difference among 78 scores was below 10⁻¹⁵. This checks one implementation against another on the same data.


[Independent bin enumeration](coarse_check.py) checked 195,812 individual permutations within bins and all 26 fixed-bin scores and paths. The largest absolute difference was below 3 × 10⁻¹⁶.

### Independent check for ±5 s

The second optimizer constructs blocks ending at the earliest unused event. Write i for that event in the original order. In any legal sequence, every event before i among those remaining must have a listed start no later than t[i] + 10. Conversely, **any ordered subset** of the remaining events in this closed window may precede i. No earlier unplaced event lies outside it, and all pairs within the block overlap in their allowed time intervals. Remove this block and repeat. This decomposition includes each admissible order, even when shifted timestamps tie.

For each possible block, compare all its permutations for each first event. The last event i is fixed. The only edge into the block depends on that first event and the preceding block's last event. Carry the two extrema with explicit paths for every set of already consumed later indices and preceding block endpoint. Rescore each final path, assign feasible times from right to left, compare against the stricter fixed-bin bounds and use exhaustive permutation checks on short synthetic series.

[The independent interval algorithm](time_check.py) verified all 26 additional scores and paths. The largest discrepancy was below 4 × 10⁻¹⁶.

## Reproduce locally

From the repository root, use Python 3.12 with the standard library. Set DATA to a writable directory outside the checkout.

~~~sh
curl -fL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$DATA/R.csv"
curl -fL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$DATA/C.csv"
python3 -I experiments/tempo-merge/run.py "$DATA/R.csv" "$DATA/C.csv" "$DATA/merge-local"
python3 -I experiments/tempo-merge/coarse.py "$DATA/R.csv" "$DATA/C.csv" "$DATA/merge-local"
python3 -I experiments/tempo-merge/uncertainty.py "$DATA/R.csv" "$DATA/C.csv" "$DATA/merge-local"
python3 -I experiments/tempo-merge/check.py "$DATA/R.csv" "$DATA/C.csv" "$DATA/merge-local"
python3 -I experiments/tempo-merge/coarse_check.py "$DATA/R.csv" "$DATA/C.csv" --compare "$DATA/merge-local"
python3 -I experiments/tempo-merge/time_check.py "$DATA/R.csv" "$DATA/C.csv" --compare "$DATA/merge-local"
~~~

The scripts check the [three input hashes](plan.md). For aggregate results from the first three scripts omit the directory argument. Otherwise give the first command a new directory. It saves cells.csv with scores, events.csv with ordered keys, roles, bin and source lines, and orders.csv with each witness. The next two add coarse-scores.csv, coarse-orders.csv, time-scores.csv and time-orders.csv. Keep those files and inputs outside the repository. No separate table licences identified.
