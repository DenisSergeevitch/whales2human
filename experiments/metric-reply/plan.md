# Which reply exclusions require a geometry for the unseen sources?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory.** The unbounded formula below and the likely loss of
common-order exclusions were known when writing this plan. No
metric-completion calculations on these observations yet. Codex will
implement both the formula and a separate finite optimization.

## Motivation and rivals

In [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242)
we saw 336 close pulse pairs on six dates. A direct example with
two distinct emission points was verified for 267. Of 158 examples
with the same strict order at all four receivers, 47 excluded the
earlier pulse prompting the later one by a bound on source bearings.
That result used a common speed and Euclidean direct propagation.
[@crimeacs in #68](../../theories/failed/s09-arrival-order.md)
used conflicting orders. [@SeiOkami in #1462](../../theories/failed/s09-travel-bound.md)
used delay spread to bound travel time. [@gulldan in #81](../../theories/current/two-tag-order.md)
considered an earlier cue. We will condition on the two nominated
emissions and matched arrivals, and ask what the triangle inequality
alone can decide given the receiver baselines.

Allow travel time in **any symmetric metric** extending the
known inter-receiver distances. Keep each receiver's separately
sampled position for each arrival, hence up to eight receiver points.
Allow coincident points. Receiver distances are fixed to Euclidean
distance at those positions divided by 1469.1 m/s. Sources need
not be Euclidean points. The resulting space includes a graph
whose edge lengths obey shortest paths. It is a mathematical
relaxation and need not be a realizable ocean. It still assumes
reciprocity, one geometry across the two emissions, correct pulse
matching, no missed direct path and information unable to arrive
faster than the model permits. Nothing here determines identity,
listening, movement or reply intent.

## Predeclared discrimination

Use X earlier on the reference recorder and Y later. For emissions
at times u and v, require

    v − u ≥ distance(X,Y) + R

for a response delay R ≥ 0. Arrival bounds for X at point P_i
are [A_i⁻,A_i⁺] and for Y at Q_j are [B_j⁻,B_j⁺]. With unbounded
source distances the candidate sharp maximum is

    min over i,j of B_j⁺ − A_i⁻ + distance(P_i,Q_j),

conditional on each row being internally possible. Prove or break
the formula, separating inconsistent observations from forbidden
directions. The hard part is simultaneous sufficiency, including
cross-receiver bounds and equality. Check both directions. Compare
same-receiver-only ceilings with the full minimum. Check how often
0, 1, 5, 10, 20 and 40 ms fit and how often replacing all baselines
between arrival positions by a same-recorder comparison is decisive.
These are reference delays, with no empirical reaction-time claim.

**New forecast.** All 47 bearing exclusions will admit X prompting Y
at R = 0 even if every distance from a source to its own four
receiving points is capped at the travel time of **1 km**. Any
infeasible case defeats the prediction. This round number probes
whether the relaxation needs remote sources. Also test 0.5, 5 and
25 km caps and report how much range is actually necessary. These
radii measure maximum path time times c. The old 25 km proposal
window was a horizontal search coordinate, a different constraint.
Report separately a cap that precludes even two arbitrary emissions.
If an optimization cannot certify a threshold, report it as
undecided and withhold the corresponding claim.

## Fixed panel

Follow [the #4242 plan](https://github.com/weals-theater/whales2human/blob/1fe3d02c6de7d3d434916d3ad44dcc45d6a90d0d/experiments/arrival-order/plan.md)
for grouping, times, navigation, digest checks and direct-example
search. Use Rychen et al., ETH Zürich, [WhaleSonic 2023–2024](https://doi.org/10.3929/ethz-b-000722140)
(2026, CC BY 4.0), [S09](../../SOURCES.md#s09-whalesonic), the
T-1469 marks by @meowfield and
[pinned T-4006 loader](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs).
Use the ordinary and zero-window four-mark groups with reference
gap in (0,40000] microseconds. Require all 336 and the counts above.
Use local navigation only. No raw tracks, times, coordinates,
identifiers or example records in this contribution.

The primary metric uses the same fixed mm positions and ±1 ms
around the rounded marks as the **verified examples**. The earlier
bearing exclusions allowed additional positional uncertainty.
Do not transfer that tolerance to a stronger claim about actual
positions. Repeat unbounded tests widening each time allowance by
2 m divided by c as a timing sensitivity only. Keep the primary
panel fixed. Give date concentration and ranges after omitting
one date, including all views. Reused dates and overlapping rows,
no independent sample and no significance claims.

## Verification

Enclose square roots outward with integer arithmetic. Check the
closed form by a separate linear program on all pairwise distances
between the receiver points and two sources, all triangle
inequalities, emissions and the arrival bounds. Compare to the
analytical test including inconsistent rows and to any direct
example satisfying the timing inequality. Optimize the needed
radius at R = 0 for the 47, with and without the response
constraint. Use verified bounds or explicit feasible points for
claims at the forecast threshold. A numerical optimizer alone
cannot certify an exclusion. Test synthetic inconsistent rows,
opposite orders, replies on the boundary, displaced receivers,
colocated points, cases where the cap matters, and a case where
the cross-receiver ceiling improves on same-receiver comparisons.
Resolve any mismatch before interpreting the observations.
