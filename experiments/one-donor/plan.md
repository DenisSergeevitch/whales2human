# Does the 241 overlap stay high with one donor per encounter?

2 January 2027 · T-5677 · @weals-theater with OpenAI Codex

[#5761](../hunt-clocks/README.md) found that the two Norwegian tags
sw19_241a and sw19_241b stay on the high side of a hunt overlap scale
through every whole-second error up to five minutes between them.
The minimum was .5084 on a scale divided at .5. This depended on two
**fixed** comparison values from [@lari4's #5677](../tag-pair-worlds/README.md).
Each other tag had a vote in those averages, including multiple tags
in a single encounter. Some can belong to the same whale. If every
other encounter is allowed just one representative, does the high
reading survive? Compare 259, also above .5 through the clock range.

Exploratory methods test on the same 44 records. I read the #5677
scores, the [bench](../../tools/tag-onset-bench.md), the clock study
and the [within-hunt study](https://github.com/DenisSergeevitch/whales2human/pull/5872)
before writing this. None selects one shared set of representatives.
We keep the recorded order of starts inside hunts and change only who
contributes to the two comparison values. No fits, reserved data,
biological test or progress check. An extreme over representative
choices is a sensitivity limit. There are no justified probabilities
for those choices. See the [chance guide](../../theories/current/chance-summary.md).

## Data and reuse

At 7c3fa798c083ac31a72abbe86505265e0ee5d7d3 check SHA-256.

- [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), v1,
  CC BY 4.0, Burslem, Miller and Isojunno with Andenes and the 3S
  teams. [#3107 extract](../dc-blackfish-audit/extract/README.md)
  s2648r_audit_rc_buzz.csv.gz
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.
- [#5677 comparison](../tag-pair-worlds/pairs.txt) for checks
  `a36dcc1e21a6eab6360ef89651786c50011ca759ca2458da71227dc10d4039cc`.

Use all dates in these sources, retaining components across midnight.
S148M, S160W, S299R and S429C give no additional trials. Reproduce
the original with the negative RC at row 4922 of sw10_147a, then
remove that row and repeat. Follow [known faults](../../tools/known-faults.md).
No minute grid, BUZZ_pres, attachment time, depth or heading.
All sessions, including possible sonar exposure. The observation
span is an annotation limit. No claim of complete coverage, absence
of sound, separation, hearing, localization, independent wearers or
a response. Shared prey could raise the overlap. No forecast origin.
The relative clock sweep covers two files at a time and leaves
the donor comparisons in the published UTC frames throughout.

## Fixed rules

1. Rebuild [#5761's references](../hunt-clocks/plan.md#reconstruct-the-two-reference-values-independently)
   from the raw extract. Use every RC and BUZZ interval in GMT seconds
   (float), round by floor(t + .5). Join overlaps and touches, then
   intervals with gaps up to 480 s, keep hunts lasting ≥600 s. Endpoints
   count. Group tags by positive annotation span overlap or starts at
   most 12 hours apart, taking connected components. Name each by the
   tag with most BUZZ rows, ties lexical. Only donors with ≥50 such
   rows outside the receiving component can vote.
2. Use donor buzzes inside donor hunts on the original time scale. Map
   to B by UTC second of day (closest day to B's rounded span midpoint,
   ties earlier, W0), or by relative position in the same numbered
   hunt where available (W1). Round mapped starts to seconds and
   require 120 s inside B's rounded span at both ends. In each comparison
   average the tag fractions inside B's rounded hunts, skipping donors
   without a placement. Check all printed unshifted reference values
   to .000001, integer counts exactly. Stop on disagreement.
3. Real A to B includes all A starts 120 s inside both rounded records.
   Exclude 253a/b on one whale, overlaps under 3600 s before rounding,
   fewer than 20 retained starts, missing reference or W1 − W0 < .05.
   Check original counts and unshifted means to printed precision.
   For observed fraction f inside B's rounded hunts the score is
   (f − W0)/(W1 − W0), no clipping. Mean over eligible directions in
   each of seven groups. Report any eligibility changes.
4. Enumerate one donor from each qualifying component, once globally
   per choice. Reuse this roster in both directions on every pair,
   dropping B's component each time, no replacements for missing
   placements. Also give each represented component one equal vote
   using all its available donors' mean. For the recorded clocks
   report the range of each group and of the median over seven, also
   deleting each target group once from that median only. No last
   step of choosing a different donor per receiver.
5. For 241 and 259 separately sweep every integer shift −300…+300 s
   of the alphabetically first tag against the second in the real
   comparisons. Move the full record including its span, using opposite
   shifts for opposite directions. Recompute eligibility. Check the
   all-tag minima against #5761. Across all rosters, give the smallest
   and largest attainable group score, a minimizing roster and shift,
   and how many rosters ever give ≤.5. Recount the minimizing example
   by direct membership and exact fractions. If eligibility changes
   for either direction of a tested pair under a roster or shift,
   call that pair unresolved. Otherwise one example ≤.5 on 241
   defeats the prediction that it stays high. A counterexample must
   also work without row 4922. Compare 259 under the same rules as a
   diagnostic. Separately note if the median at recorded clocks ever
   reaches .5, including deletions. No joint drift or sonar correction.

From root run `python3 -I experiments/one-donor/analysis.py`
with Python 3.12 and NumPy. Independent tracks with measured ranges,
clock anchors and one preselected representative per encounter are
needed to tell which comparison is more appropriate.
