# Can two sides of a delay trace reflect a single separation?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory physical audit.** [#3790](https://github.com/DenisSergeevitch/whales2human/pull/3790)
allowed two unrelated delay curves on linked Dominica codas. I know
its 455 unique links, the 15 mismatched openings, the earlier
[#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674)
forecast and the [#4441](https://github.com/DenisSergeevitch/whales2human/pull/4441)
nearer-recorder check. With one source near either tag, the positive
and negative delays must be compatible with the **same distance**
between the two receivers. Can any clock offset make that work?

No new radius, overlap or deletion calculation has been run. This
reuses the same paired dates as #3790 and the links of
[@lemonleks's #3074](../../tools/coda-pairs.md), including the
three-view group of [#4440](https://github.com/DenisSergeevitch/whales2human/pull/4440).
No train/test split or independent confirmation. The
[start guide](../../theories/current/start-detection-guide.md)
and [shared rhythm](../../theories/current/shared-rhythm.md)
require additional validation to identify a caller or recipient.
We test direct-path feasibility only. No prediction of perception,
behavior, response time or direction of turn.

## Material and alignment

Use the original pinned [S19A](../../SOURCES.md#s19a-retagged-deployment)
CSV, Dominica Sperm Whale Project via Assayag, Gero, Paradise and
Diamant. Separate data terms unclear. Use the project tables at
[2e5a86e73](https://github.com/DenisSergeevitch/whales2human/tree/2e5a86e73c55a3440f3fdb70a5be36c2e52375ce/tools).
Verify SHA-256, normalizing CRLF to LF for the project files only.

| Input | SHA-256 |
| --- | --- |
| S19A | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| tools/coda-pairs.csv | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| tools/encounters.csv | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| tools/known-faults.csv | `54864a47240eaf80df818539d0e5b7bc33b62a68853243b73a6e3b44582fd1fb` |

1. Group S19A views by date using encounters.csv suffixes. Count
   support by registered encounter, pooling simultaneous views and
   rotations. For each unordered tag pair use its linked S19A
   rows from coda-pairs.csv (header line 1), ordered by tag name.
   Require part=0 and neither row reused within that tag pair
   anywhere in the list. Stop unless 461 original links.
2. Use exact decimal TsTo and the first nClicks−1 ICI fields. Require
   3–41 clicks, each gap finite and ≥.015 s and no tied start on
   its own tag. Add consecutive gaps to the first time. Discard
   the entire [#4389 tail](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
   from 30,625 s on the one view with 50 Focal=1 over the file and
   25 ones and 34 zeros at or after that time. Use no Focal or
   identity labels to assign a source.
3. As in [#3790](../../theories/current/alternation-cost.md),
   consider all ordered one-to-one click matchings with lag spread
   at most 5 ms, no absolute clock screen. Require ≥3 matches and
   at least 60% of the shorter call. In each **maximum** admissible
   matching use its earliest matched pair as the anchor. Keep a link
   for the main panel only if that pair is unique across maximizers.
   Count openings for which the two first listed clicks are changed.
4. A block shares (Tag, REC, Bout) on both sides. Use every unordered
   pair of retained links inside it. Each block gets its own free
   clock offset h. Ignore any extra constraints from outside the
   block or from unmatched marks. Singletons are retained. Repeat
   omitting the two full dates with clock skips in #3790 (the
   three-view date and the 70-link date before screening). No field
   rows or identities in the output.

## Physical challenge

Use c=1500 m/s, receiver speeds at most v=4.5 m/s and source
position at emission within R metres of **at least one receiver
position at direct arrival**. Either side can be nearer on every
click. Allow any orientation and no constraint on how a sender
moves between emissions. For arrival pair x,y set d=y−x and correct
by subtracting h. True x and y may differ from the clock model by
independent errors of at most σ=.5 ms per arrival plus ρ=20 ppm
times elapsed distance on that clock from the midpoint between
earliest and latest retained anchors of the block on that clock.
Fix those midpoints before any deletions. This deliberately allows
more freedom than a common affine skew. The scales follow the
1 ms delay and 6 ms/s allowances of #3790 and #3074 clock scale.
They are sensitivity settings.

Let E_i be the sum of the two error allowances on anchor i. The
receiver separation at its two arrival times is between c times
the absolute true delay and that distance plus 2R by the triangle
inequality. Its change between i,j is at most v times the sum of
the two elapsed times. Consequently require

$$
\min(|d_i-d_j|,|d_i+d_j-2h|)
\le (v/c)(|x_i-x_j|+|y_i-y_j|)+(1+v/c)(E_i+E_j)+2R/c .
$$

For fixed R each pair either leaves h unrestricted or requires it
inside one closed interval. Test common intersection exactly. This
is a **necessary screen**. Passing gives no joint physical path.
Minimize arbitrary link deletions for this screen by branching on the
endpoints of disjoint intervals, retaining ties. Report exact least R
to pass per block before deletion, largest of these by anonymous group
and the leave-one-group-out range. For constraints i,j each activating
interval expands equally with R until it disappears. Use exact
rational arithmetic and a separate check of boundaries. Verify small
deletion counts by exhaustive subsets and check an attaining offset.

Predict infeasibility at **R=5 m** on at least two encounter groups
in the main panel, so one group cannot account for every rejection.
This is a mounting-scale challenge, without a measured tag-to-source
distance. Fewer groups retire the prediction. At R=0, 1, 5 and 10 m
report conflicting blocks, groups and minimum deletions. Compare at
5 m with the unrelated-curve screen, coloring links with two colors
so that within a color every absolute lag change meets the right-hand
side. An odd cycle rules this weaker model out. Do not assert that
an arbitrary coloring is a pair of physical tracks.

## Sensitivity to clocks, path speed and pulse choice

Report challenges at 5 m plus the required radius.

* Remove drift, then separately expand ρ to 1000 ppm. Double the
  speed cap in a separate run. Raise σ to 2.5 ms separately to
  allow competing direct peaks. If compression or peak error has
  no supplied bound explain why this calculation can lose force.
* Instead allow each direct path to have effective speed in
  [1450,1550] m/s. Bound the true arrival difference by 0.2 s
  as a separate conditional challenge, the scale in #3074. Take
  c=1450 in the formula, add (1550−1450)·0.2/c to its right side
  and replace 2R/c by [2+3(1550−1450)/c]R/c. Derive this bound.
  Use the cap only in the error allowance. Explain the limit with
  unconstrained offset and no delay cap.
* On exactly the main rows compare simply taking the listed
  onsets. Then allow all admissible matchings reaching the above
  60% and three-click threshold, including suboptimal ones. Use
  every possible first matched pair. For this relaxation, set each
  clock midpoint from all candidate times. Give each pair of links
  the convex hull of its intervals over all independent choices,
  unrestricted if any choice is unrestricted. Failure remains a
  certificate even with different choices per comparison. Passing
  need not give a consistent choice. Repeat this relaxation jointly
  with σ=2.5 ms, ρ=1000 ppm, v=9 m/s and the variable-speed check.

The tests cannot decide which marks were copies, echoes or shared
calls, or measure sensitivity to unobserved events. Missing
intervening starts alone cannot invalidate a necessary comparison
between retained direct arrivals. A rejection may point to wrong
anchors or another source. The next step would be independently
localized emissions, measured source-to-receiver separation and
a direct-path clock reference.
