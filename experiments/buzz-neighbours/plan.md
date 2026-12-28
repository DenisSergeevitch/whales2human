# Do like hunting buzzes recur more often than their own dive predicts?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory order test and independent graph check.** A tag wearer's
hunting buzz is a fast click train used in pursuit. Zaffina and colleagues
classify buzzes using build-up duration and swimming speed. Type B has
the higher speed. Their [graph](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/results/dswp/buzz_markov_transitions.csv)
gives 535 AA, 375 AB, 383 BA and 359 BB transitions. **894 of 1,652**
successive classified pairs agree. Does this require extra clustering
in the order *within* a dive? A whale may hunt in patches or phases
favouring one type most of the time. Different mixtures between whales
and between dives could lift the pooled rate without local repetition.

[T-2660](../../theories/current/last-tactic.md) by @solucas1 studies which
type ends a dive and motivates an endpoint control. This question is
about internal transitions. We use the authors' graph construction and
add a comparison with random orders at fixed composition. No assertion
that they interpreted their graph as evidence for memory. See the
[chance guide](../../theories/current/chance-summary.md).

## Already seen

Read the published graph, [classification and gap rules](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/docs/dswp_pipeline.md),
[transition code](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/src/dswp/statistics.py)
and project studies on these events. Checked headers, first row, digests,
marginal label and direction counts, dive lengths and start-time uniqueness.
No within-dive agreement baseline or test calculated yet.

[S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes) · Zaffina et al.
(2026), Dominica Sperm Whale Project field and annotation teams.
[Release v1.0.0](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e),
two files under `results/dswp/`, SHA-256:

- `buzz_events_labelled.csv` · `390cceb2dd5bf21c4d41544200f6036419ca21ff27c7c35ec318c9fbd7cbcc74`
- `buzz_markov_transitions.csv` · `c7f7f967e8377447fca31685df2590a9c13a8812a78c57014037d8c56e0c978a`

All 3,686 DSWP 2014–18 rows, 243 dives, 34 deployments, 20 individual IDs.
No date key in these files. Treat all as one reused sample including
possible matches to other Dominica releases. No holdout, split, training,
new clock, trigger, behaviour prediction or listener. No CETI 2024 or
external records. No row redistribution or attempt to recover identities.

## Complete counting rule

1. Group by deployment_id and dive_id. Sort by numeric buzz_start_s,
   abort on ties. Require one individual_id per group. Use buzz_type A
   or B as given. Every other position is a gap. Include the 1,198 gaps.
   Never create extra slots from missing order numbers.
2. Recreate the eight counts S to A/B, A/B to A/B, and A/B to E, with
   S just before the first listed row and E after the last. Omit edges
   touching a gap. Stop and report if counts disagree. Only the four
   internal edges decide the order test. Define K = AA + BB summed over
   dives, L = all four internal counts. Shared middle buzzes are allowed.
3. For the **primary comparison**, keep every gap in place. Allocate
   each dive's observed A and B counts uniformly to its classified slots,
   separately for every dive, including short and homogeneous dives.
   No transitions across dives, even on the same tag. Test K against
   this exact reference. Count assignments by scanning in order, storing
   A count, previous label or gap, and agreements. Combine per-dive
   integer histograms by convolution. Check with a second method.
4. Report K/L and the chance fraction keeping A and B totals first
   release-wide, then per individual, then per dive. In each stratum of
   n classified slots, a of them A, each scored edge has expectation
   [a(a−1)+(n−a)(n−a−1)]/[n(n−1)]. Weight by the number of scored
   edges in that stratum. These chance means need not be ordered.
   Report residual contributions and leave-one-individual-out fractions.

## What could this study detect?

I expect some of the pooled excess to disappear with dive-specific
mixtures. The primary decision is two-sided. Double the smaller inclusive
tail at K, capped at one. At ≤.05 call an order excess if K exceeds
its conditional expectation, an order deficit if below. Otherwise leave
local repetition unresolved. This is the only test. A sign change on
removing any one individual makes the direction fragile.

Also report what the count resolves in an explicit family: weight each
allowed order by θ^K with a common positive θ. Thus at equal composition
one extra equal edge multiplies relative weight by θ. Invert the two
inclusive .025 tails for a conservative 95% interval. Report power of
the main rule at θ = 6/5 and 5/6, a round 20% relative preference per
extra agreement or disagreement. Only call either scale excluded in this
model if the entire interval lies on the other side of it. This does
not estimate a whale's transition probability. The reference assumes
independent allocations conditional on the fixed counts and masks.
Repeated individuals, shared conditions and movement may violate the
model. Omission checks cannot establish independent recording days.

## Fixed challenges, no additional decisions

- Repeat the conditional calculation freezing the actual first and
  last listed slot of each dive, including when unclassified. Keep all
  scored edges. Then also fix A/B totals separately in each dive's
  remaining slots with vertical_direction_before = −1 versus +1.
  No pooling across directions or dives.
- As an intentionally different observation rule, delete all gaps,
  join neighbouring remaining labels and repeat the basic order
  calculation. These new neighbours need not be successive events.
- Instead give every gap either label, keeping known labels fixed. Bound
  the signed excess over uniform within-dive order across **all** such
  completions. For each possible final A count in a dive of n listed
  events, find minimum and maximum K and subtract
  [a(a−1)+(n−a)(n−a−1)]/n. Optimize separately per dive, sum and divide
  by the total number of within-dive edges after completion. Report the
  exact range endpoints. No claim that unclassified events have a true
  binary type or that wholly missed events are covered.

An effect could reflect shared prey, an ascent already underway, depth,
speed in the label itself or temporally patterned classification error.
Conditioning on each dive's mixture may also absorb genuine long states.
A next test needs separated, dated dives with independently checked
click coverage and movement measures.
