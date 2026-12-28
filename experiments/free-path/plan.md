# Can one moving lag match as many clicks after every link is erased?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## Competing explanation

[#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
showed that two lag paths can fit K = 156 and 226 click pairs in
two conversations respectively at 6 ms/s without moving a single
mark. One path failed on those links even after deleting any two
pairs at up to 0.5 ms error per mark. But the assignments could
be wrong. The best single path should get to choose **all** its
partners, with free offset, free omissions anywhere on either tag,
no row boundaries and even the previously unused marks.

[#759](../../theories/current/braided-paths.md) already allowed
local rematching in three short overlaps, including lines
2180/2181. [#2895](https://github.com/DenisSergeevitch/whales2human/pull/2895)
tested delayed copies on one receiver. [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342)
studies relationships between linked rows on multiple dates.
Here the two lists can be unequal. No boundaries remain within
a conversation. It is the number of pairs we can explain globally
that matters. This test is after the last mark, on two spent sw090
conversations on 31 March 2015 off Dominica (one date, reused in
S01). No training, held-out recording, behavioral forecast, caller,
recipient, hearing, role, silence or progress claim. We know earlier
counts, lags, conflicts, possible duplicated annotations and local
fits. Only synthetic tests of the new algorithms so far.

## Selection

* Use [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag
  et al. at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. Header on line 1.
  Select every row matching (Tag, REC, Bout) of lines 2092 and 2377,
  then independently 2173 and 2460 (sw090a = A, sw090b = B).
  As in [#3335](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/plan.md),
  use TsTo then add positive finite ICI1, ICI2, ... in seconds
  through nClicks or stop before the first failed gap. Sort by
  time, CSV line and click ordinal. Use decimal values exactly.
  No IPI, credit, channel identity beyond tag, or presumed pair
  enters the solver. The primary pool includes every mark, ties
  as distinct annotations, allowing coincident corrected times.
* Reconstruct the K pairs separately from @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  catalogue at 986269cf39559b823b2d07670f07982158bcd7b7. Only S19A
  sw090a/b links unique on both endpoints within this tag pair,
  in those same blocks. Match click offsets from each row start
  within 1 ms inclusive, unique both ways. Drop a pair if either
  mark lies within 1 ms inclusive of another row on that tag
  anywhere in the deployment. Keep every remaining pair. Recheck
  the two-path witness with fixed partners and whole series on
  a path by bipartite coloring of conflicts at zero error and
  6 ms/s. Stop on discrepancy. Repeat the one-path test on just
  those K marks on each side with every pairing forgotten.
* Duplicate sensitivities on the complete lists, applied on each
  side separately. Collapse each maximal run with successive gaps
  ≤1 ms to the first mark, then separately to the last. Also drop
  every mark within 1 ms of another row over the deployment as
  above without requiring any link. In each case report how many
  old pairs survive with both endpoints intact. Only those pairs
  provide a directly transferable two-path witness.

## Primary comparison

Describe a path as a continuous lag B minus A with absolute change
bounded by v = 6 ms/s of midpoint. Permit each measured time to
move independently by up to δ = 0.5 ms on **each** recorder. Drift
uses some of the rate allowance. Neither constant is calibrated.
Both are inherited from #3335. No limit on acceleration.
Find the largest count M of pairs using each mark at most once.

The coverage obstruction survives in a conversation only if M < K
on the complete pool. If M ≥ K, the two-path witness loses this
advantage regardless of how implausible the new assignments look.
No averaging over conversations and no fallback on the smaller
pools. Report counts unmatched on both sides, min(n,m)−M beyond
length imbalance, and K−M. Unrestricted missing clicks always
permit a one-path account at low enough coverage. K is an attained
lower bound for two paths. We do not optimize their coverage.

## Exact calculation

For a fixed pair with t = (A+B)/2 and y = B−A, the lag at measured
t must lie within 2δ of y. As in #3335, moving the midpoint by u
and the lag by z costs |u|+|z|/2 ≤ δ. The rate r = v/1000 < 2
implies r|u|+|z| ≤ 2δ. Conversely split a vertical correction at
measured t equally between the two clocks with opposite signs.

Corrected A and B both increase with corrected midpoint. Given any
feasible matched subsets, assign their corrected times in increasing
order to the sorted measured times on each side. Uncrossing an
inversion of two corrected values cannot increase the largest
absolute error on that recorder. Thus a sorted optimum exists.

For target k use states with h pairs and i, j marks consumed.
Only 0 ≤ i−h ≤ n−k and 0 ≤ j−h ≤ m−k are needed. Store the union
of possible lag intervals at midpoint (A_i+B_j)/2 using one-based
indices and repeating the first times for index zero. Start with
all lags. Skip one mark on one side or pair the next two. Expand
the reachable intervals by r times the elapsed midpoint time on
any step. Intersect with [y−2δ,y+2δ] only on a paired step.
Unite all contributions, merging touching intervals and keeping
gaps. Each step can be linearly interpolated. Check the end at
h=k. Use exact integer arithmetic. Search for the largest k.

At the primary setting on complete and K-only pools, find the
possible and forced edges across all **sorted** optimum assignments.
Walk back from terminal intervals, intersect with a matching box
if required, expand by the step allowance and intersect with the
predecessor's attainable set. A feasible skip means optional use.
One required mark with exactly one possible partner forces the pair.
Distinguish forced, optional and impossible original links.
Report A rows for the quartets (first lines above and three following)
and 2100/2101, 2166/2167, 2168/2169, 2180/2181, 2186/2187, 2184
and 2193. Ties and marks within 2δ may exchange roles when unsorted.
Outputs describe annotations. They do not certify which peak is direct.

## Checks and failure modes

* For both complete and K-only pools give M at (v,δ) = (6,.05),
  (6,1), (12,.5). Also find the least δ at v=6 that supports K
  on the 0.0001 ms grid from 0 to 2 ms, and the least integer v
  at δ=.5 from 0 to 100 ms/s. Report if outside range. These are
  sensitivities only. For each primary shortfall derive the least
  total number of freely placed additional single-receiver marks
  needed to reach K, leaving all existing marks available.
* Compare exact counts and sorted support to exhaustive enumeration
  on tiny constructed lists and to a second implementation on the
  two principal pools. Check infeasible targets independently via
  pairwise compatibility. Every sorted solution of size k is a
  clique among cells in its skip band. Two cells must increase on
  both axes and have increments x,y satisfying
  2000|x−y| ≤ v(x+y)+8000δ. Coloring by increasing chain depth
  bounds clique size. If necessary, branch over the last cell.
  Check at M+1 wherever within list sizes. Cross-check feasible
  counts with an explicit matching.
* Use no synthetic assumptions about actual dropout rates. This
  experiment tests the best case for one lag curve. Independent
  localization and an error model for marking arrivals would be
  needed to link a deficit to a number of animals.
