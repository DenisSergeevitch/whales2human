# Does the opening gap predict a return under every cheapest reconciliation?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## A forecast with two versions of its answer

On consecutive series U and V, suppose V takes longer to reach its
second click. A slower opening could leave U more opportunity to start
again. Predict a return to U then, V again otherwise. Can this beat
**both** always choosing U and always choosing V under all equally
economical repairs of the two caller histories? Simple alternation or
runs of repeats could favor one of the fixed rules.

[#3264](https://github.com/DenisSergeevitch/whales2human/pull/3264)
found different answers on the same four starts.
[#3212](https://github.com/DenisSergeevitch/whales2human/pull/3212)
counted decisions already over by click three.
[#1199](https://github.com/DenisSergeevitch/whales2human/pull/1199)
required complementary wearer credits.
[#1940](../../theories/current/cross-view-callers.md)
compares wearer rules. [#3012](https://github.com/DenisSergeevitch/whales2human/pull/3012)
examines hidden handoffs and [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342)
uses sound paths. Here neither tag is the reference. One reconciliation
must serve **all overlapping forecasts at once**. Contrast the shortcut
of settling each triple separately.

We know earlier FORK outcomes, caller conflicts, link counts and
the broad support of these data. No scores or window counts for
this comparison have been computed. All five dates were used before,
with overlapping S01 copies. No split or fitting. This is a
retrospective audit of the next **marked** series. The acoustic rule
sees only two openings. Matching and repairs use later information.
No listener or source assignment is established. Both records
could be wrong about the same series.

## Inputs and scope

Use the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment)
and [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
CSVs as in [#3437](https://github.com/weals-theater/whales2human/blob/ac942872dedb5b1d4263dc36e59edd9c49d6645f/experiments/clock-free-ray/plan.md).
Dominica Sperm Whale Project field recordings, Assayag et al. at
aab40e2 and @lemonleks' cross-tag links at 986269c. Link only.
Require SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
and 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b.
Take all 461 S19A links with the header as line one. Group
sw119, sw078, sw090, sw091 and sw133 by 29 April 2014, 19 and
31 March 2015, 1 April 2015 and 12 May 2016 respectively.

1. Within each ordered tag pair keep links unique in both directions
   by row number. Choose the tag pair with most such links per date
   before reading caller numbers, ties by tag strings ascending.
   Report all pair counts. Never pool the three pairs on sw078.
2. A block is the intersection of (Tag, REC, Bout) on the two sides.
   All retained links in the intersection contribute to its repair,
   even singleton blocks and rows outside scored windows. Give each
   intersection a separate label map. This can split one long record
   when the other view changes blocks. Take Whale as a local symbol.
   See [#2618](../../theories/current/number-two.md).
3. Order each block by left TsTo then line. For every sliding triple
   U,V,W require these links to be consecutive and in the same order
   among **all** rows in the respective (Tag, REC, Bout) on both tags,
   sorting by TsTo then line. Exclude if any of the six starts ties
   another time in its local block.
4. Require on both sides 0 < V−U ≤ 7 s and 0 < W−V ≤ 4 s using
   starts. Require U,V each to have nClicks ≥ 2 and a positive
   finite ICI1 on both tags. Both U second clicks must precede
   the V start on their recorder. Issue at V click two in each view,
   strictly before W. No V completion filter.
5. Require the sign of ICI1(V) minus ICI1(U) to be nonzero and the
   same in both views. Use exact printed decimal seconds. Predict U
   for a positive sign, V for negative. Keep every such window,
   even if U and V are the same or W is a third number. Report
   losses in order. These conditions select a shared short-horizon
   risk set after the fact. Missed starts, propagation and unmatched
   series could change it.

## Every minimum repair, including nonunique renamings

Per block, inject each view's labels into a common alphabet of
size at most the sum of both label counts. A cross-view identification
is any partial one-to-one pairing of the label sets. Allow unmatched
labels and matches with zero co-occurrences. Rename for free. At
each position pay one for each view whose renamed label differs from
the consensus. Minimize total cost. No prior on the number of labels.

With n links and co-occurrence matrix C, cost is n minus the maximum
total weight of a partial matching in C. An agreement must be kept,
a disagreement takes either of its two labels. Any other choice
raises the cost. Conversely these choices attain the minimum for
every maximizing pairing. Enumerate all of them. If a block exceeds
two million terminal partial matchings, report it unresolved and
withhold any all-block conclusion unless proved separately.

For each window let gV and gU be the rule's hit indicator minus
the hit indicator of choosing V and U respectively. A hit means
equality to W. Add vectors over windows, including shared positions.
Keep the exact joint set of attainable integer pairs per block by
a dynamic program retaining the last two consensus labels and the
accumulated pair. Take the union over best maps. Add independent
sets across blocks and dates by vector sums. The number of paths
to a score gives no probability.

## Primary and rival questions

* Divide each date's total vector by its own window count and
  average equally over dates with support. Evaluate the smaller
  coordinate of each attainable average. Its minimum gives the
  guaranteed gain against the better fixed rival. Its maximum gives
  the best gain any cheapest repair permits. Use exact arithmetic.
  For the minimum each coordinate can be minimized separately. For
  the maximum retain jointly attainable upper frontiers, dropping
  dominated points. Report pooled and date-wise bounds and every
  whole-date deletion. No windows means undefined.
* Require ≥30 windows on ≥3 dates, guaranteed gain ≥ .05 (one
  extra hit per twenty decisions), positive after every date
  deletion, positive at 0.2 s extra delay and strictly better than
  ≥19 of 20 rotated lower bounds. If even the best gain falls below
  .05, the main target is impossible on these records. If only the
  best clears .05, report dependence on repairs. Low support cannot
  settle a biological question.
* Score each raw view on these windows. Bound the numbers of
  three-distinct-label windows and U=W different from V over coherent
  repairs. Also bound the three-label count allowing each window to
  pick its own optimum from the **same whole block**, adding
  individual extremes. Exhibit a conflict if too optimistic.
* Sensitivities change one condition at a time. (a) Add 0.2 then
  0.5 s to the issue time before testing W. (b) Require only the
  left opening sign, then only the right, still requiring both
  clicks in time. (c) Forbid mapping label 1 to 1 between tags.
  (d) Replace sw078 by each alternative pair. (e) Take the first
  eligible triple in each block then each next sharing no row with
  one taken. (f) Reverse the prediction everywhere. (g) Rotate the
  signs forward by 1 to 20 positions in the primary eligible
  sequence within each block. Short blocks repeat, no randomization
  interpretation. (h) Remove each of the two sw090a/b blocks
  containing left lines 2092 and 2173 separately. Report their
  results directly. Show an ambiguous case if there is one.

## What could the test detect?

Generate two latent roles on these same blocks and window schedule.
Keep order, sign and shared positions. In each block draw positions
in order. At an eligible primary W with distinct latent U,V, let W
equal the rule's choice with probability p and the other with 1−p.
Otherwise choose 0 or 1 equiprobably. Independently flip each label
on each view with probability e. Reverse all names in the second
view. Rebuild all optimal maps and repairs, including missing labels.
Compute ideal, both observed and worst/best equal-date gains and
the fraction clearing .05 before the other gates. Report passes of
the full rule for the guaranteed gains including the delay, rotations
and date deletions.

Cross p in {.5,.65,.8,1} with e in {0,.05,.15}. Run 2,048
independent replicates per cell. Use Python 3.12 random.Random with
seed 200000*round(100p)+10000*round(100e)+replicate, replicate
0 through 2047. Sort blocks by left tag, right tag, left REC,
left Bout, right REC, right Bout, all fields as text. At each position
consume exactly three random() calls for latent choice, first flip,
second flip. Strictly less than the probability means success,
0 for the lower half of a fair draw. Give 95% Wilson intervals
for the full rule. Simulation error is separate from uncertainty in
field observations. Withhold interpretation if full recovery is below
.8 at p=.8, e=.05 or if full passes exceed .10 for p=.5 at e=0 or .05.

Check partial pairing, coherent extremes and joint sets on ≥300 small
exhaustive examples with one to three labels per view, length three
to eight, seed 26012. Include relabeling, swapping views, agreement,
disagreement, ties, no support and a case where overlapping windows
cannot all attain their local optima. Independently rebuild field
windows, minimum costs and primary ranges. Report mismatches and
corrections. None of these tests can count whales.
