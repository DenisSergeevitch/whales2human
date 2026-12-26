# How many moving lag paths do these clicks require?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## What distinguishes two paths from three?

For [#759](../../theories/current/braided-paths.md) one common delay
failed on three overlaps even under free reassignment. In
[#726](../../theories/current/third-path.md) the two tag wearers
were candidate endpoints. [#3290](https://github.com/DenisSergeevitch/whales2human/pull/3290)
colored series by pulse spacing and overlap. [#3302](https://github.com/DenisSergeevitch/whales2human/pull/3302)
asked about a static separation within each quartet.
[#3277](https://github.com/DenisSergeevitch/whales2human/pull/3277)
found that lag can fail as a known caller reference. [#3332](https://github.com/DenisSergeevitch/whales2human/pull/3332)
compared forward lag predictions. This time use **all matched times
over an entire conversation**, ask for the minimum errors to allow
one, two or three unnamed paths and test when a third could have
been detected. A local lag gap does not answer that question.
The calculation is retrospective after the last mark.

Same two sw090 conversations off Dominica on 31 March 2015. We have
seen IPI values, ordinal labels, timing slopes and lag ranges,
including the two quartets, in previous work and scratch analyses.
These geometric optima and shift sets have not been calculated.
One spent date, shared with S01, no new encounter, training or
behavioral test. We test the limits of a model of observations.
Several paths might come from a single animal or from reflections,
and a single curve can connect marks from different whales.
No progress, identity, attachment, hearing or silence inference.

## Which marks?

Use the [same inputs](https://github.com/weals-theater/whales2human/blob/7d46b48b4c5aed122b003bf6d005efe2fb375c4a/experiments/disjoint-clicks/README.md)
and timing reconstruction as #3302. Assayag et al. S19A at
aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93, @lemonleks' #3074
pairs at 986269cf39559b823b2d07670f07982158bcd7b7. Header line
one. Only S19A links between sw090a (A) and sw090b (B), used
once per endpoint within this tag pair. Require matching (Tag, REC,
Bout) on each side with 2092/2377 or 2173/2460. These and the next
three rows on each side define the two quartets. No IPI, focal
flags, roles or caller labels used. For each row add successive
positive finite gaps ICI1 onward to TsTo in seconds until nClicks
or the first failed gap. Match offsets from each row's own first
mark within 1 ms inclusive, unique both ways. After matching drop
a pair if either mark lies within 1 ms inclusive of a mark in any
other row on that tag over the deployment. Retain each link with
at least one pair. Give the number with fewer than three.

## Geometry


A matched click has measured arrival times A and B expressed in
milliseconds on two unsynchronized clocks. Write t = (A+B)/2 and
y = B−A. A candidate path has absolute rate of lag change at most
r per unit of midpoint time (r = .006 for 6 ms/s, for example).
An unknown constant offset has no effect and clock drift uses
part of the rate budget. This is a mathematical model of marked
times. There is no claim that all paths are direct or that the
rate is measured.

If each mark can move by at most δ on either clock, the possible
changes u in midpoint and z in lag satisfy |u|+|z|/2 ≤ δ, since
max(|u−z/2|, |u+z/2|) = |u|+|z|/2. Hence for any r in [0,2] a
common path needs

    |y_i−y_j| ≤ r |t_i−t_j| + 4 δ

for all pairs. In fact the path gives at most r (|t_i−t_j| + |u_i|
+ |u_j|) of lag change, and each r |u_i| + |z_i| costs at most 2 δ.
Conversely take f(t)=min_j (y_j + 2 δ + r |t−t_j|). Its rate is
bounded by r. Every pair inequality gives f(t_i) ≥ y_i − 2 δ,
and the term j=i gives f(t_i) ≤ y_i+2 δ. Leave midpoints unchanged
and move both marks by half the required lag correction, with
opposite signs. This fits the original per-mark uncertainty box.
Thus there is no need to pretend either clock supplied exact times.
For r<2, the corrected times on both receivers increase strictly
with midpoint. Equal midpoints remain coincident, so the timing
criterion alone does not rule out a duplicate click.

The resulting threshold between series s and k is

    w_sk = max_{i in s, j in k} (|y_i−y_j|−r|t_i−t_j|)_+ / 4.

Retain a series intact in one path. At δ below max_s w_ss an
internal conflict exists even with arbitrarily many paths.
Otherwise join two series with w_sk > δ. A path corresponds to
an independent set, and assigning two paths amounts to a bipartite
test, including the possibility of an unused path. The least δ
for two paths is the larger of the internal floor and the largest
weakest edge of an odd cycle. A violating odd cycle and a valid
two-way coloring at equality supply certificates on both sides.
For one path take the largest threshold overall. This extends
the cone construction of [#759](../../theories/current/braided-paths.md) to two uncertain arrival coordinates
and consistent assignments spanning the whole bout. Earlier #3290
used different edges based on pulse spacing and linked overlaps.

## Detection limit for one suspect series

Let a hypothetical displacement h add to all the lags in series q
at fixed midpoints and fixed pair masks. This changes measured times
on the two tags by opposite h/2 shifts. For every other series k the
set of h allowing a shared path is

    I_k = intersection_{i in q, j in k}
          [y_j−y_i−r|t_i−t_j|−4δ, y_j−y_i+r|t_i−t_j|+4δ].

An interval may be empty. First test the internal floor, which h
cannot change. Remove q. If the remaining graph is not bipartite,
there is no admissible h. Otherwise write X_C and Y_C for the color
classes in each connected component C of the remaining graph. The
exact admissible set for h under two paths is

    intersection over C of
      ( (intersection_{k in X_C} I_k) union (intersection_{k in Y_C} I_k) ).

An empty color class gives the entire real line. Proof: fix q on
path one. A connected bipartite component can place either X_C or
Y_C with q, with the opposite side on path two. Different components
have no cross constraints. Every selected path then fits by the cone
construction above. In particular, if the other series already fit
one path, no displacement of q alone can require three paths. This
concerns a conditional simulation of lag shifts on fixed matches,
not the reliability of rediscovering a changed signal.


## Decisions, alternatives and checks

* Primary r = .006 (6 ms per second, motivated by the allowance in
  [#81](../../theories/current/two-tag-order.md), here applied to
  midpoint time), δ = 0.5 ms **per mark** (1 ms per observed
  difference). Both are hypothetical. Compute the internal floor,
  then least δ for at most 1, 2, 3 paths on each full bout. Restrict
  colors to whole links, no switching mid-series. If impossible
  report infinity. Include a fitting partition and the limiting
  edge or odd cycle just below the two-path threshold when it
  exceeds the floor. Compare strict inequalities before rounding.
  Also inspect r = 0, .001, .012 and fixed δ = 0, .05, .5 and
  1 ms. Show how many edges are incompatible, whether a within-link
  failure invalidates the comparison, and where possible the exact
  number of two-color assignments up to a global swap.
* At each fixed combination when two paths fit, list **all**
  possible binary strings on the four linked rows in the quartet
  up to swapping labels that extend to the whole bout. Include
  the one-path string if feasible. If a link is missing abstain.
  Repeat thresholds and counts imposing the additional constraint
  that series whose first-to-last surviving spans strictly overlap
  on **both** original tag clocks must use different colors. This
  separate assumption applies to measured spans only and can fail
  if either series is a composite or echo. No timing adjustment
  can remove such an edge. Assess the set of possible strings also
  for each quartet in isolation at the primary settings.
* For the second bout at each fixed combination give the entire
  set of h for 2184/2471 and 2193/2480 separately that still
  permits two paths, without the extra overlap rule. Check all
  interval boundaries, intervening open cells and both tails by
  direct coloring. Keep the pairing and midpoint fixed. These are
  tests of resolution conditional on already having paired clicks.
* Repeat primary optima and fixed-budget feasibility with a 10 ms
  competing-mark radius and separately requiring three surviving
  pairs per link. For the primary masks at 6 ms/s remove each
  whole link in turn and recompute the internal floor and the
  first two thresholds. Separately remove every one and every two
  matched click pairs from the retained list within each bout and
  recompute these three thresholds. Keep the other matches fixed,
  drop any link left empty. For click deletions report ranges,
  and the numbers requiring more than one and more than two paths
  at δ = .5 and .05 ms with the internal failures separate. Run
  deletions without the extra overlap rule. No resampling inference.
* Only call a third path required at the primary settings when
  the internal floor is met, two paths fail and three fit. A
  requirement lost under any one-link deletion, one- or two-click
  deletion or either alternate mask is fragile. If two fit, the
  whole-bout binary strings state which alternatives can already
  explain the marked times. A path count supplies no upper or
  lower bound on actual whales without independent path validation.

Have a second implementation reconstruct the primary thresholds
and check interval endpoints. Stop after these comparisons. Do
not tune an error budget to manufacture a third path.
