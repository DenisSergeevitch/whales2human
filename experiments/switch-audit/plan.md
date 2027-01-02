# One question about switches, three levels of evidence

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Can a recorder that loses starts and confuses local roles create an
apparent excess of changes? What observation could distinguish it from
a real departure from independent role draws? This plan precedes the
new scores. We know the earlier results below. The data checks are
exploratory, the probability identities will be checked against exact
constructed laws. The two linked protocols below are part of this plan.

## Do not change the question halfway through

In [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
we changed a finite ordered table. With counts u and v in one block of
n = u+v > 0 true coda starts and S adjacent changes, measure

    E = S − 2uv/n.

The reference reshuffles within the block, preserving the realized
counts. Add E across disjoint blocks. Empty blocks contribute zero.
In [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
a stationary binary model and two incomplete lists can identify a
population change fraction under stronger conditions. That is not E.
Neither comparison tests coordination. In particular two independent
streams with their own clocks may produce excess changes. See
[#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)
and [our earlier delay result](../../theories/current/lag-memory.md).

Here the population target is the sign of excess over independent
draws at the same **true** stationary proportions. A new check between
two matched-list records gives one bit: did any true start intervene?
We keep both observed marks with that bit. The closest audit in #4005
kept only the earlier mark. The new model allows a different error
and omission law on each of four transitions. The paired application
shares S19A encounters with #3974, #4014 and [the encounter
register](../../tools/encounters.csv). Independent interval coverage
and a validated match at each end are the observations we lack.

## Planned decision

1. **Bridge.** For a stationary irreducible binary Markov sequence,
   use true blocks chosen independently of the roles and of fixed
   lengths. I predict that for every n at least 3, the expected finite
   E has the same sign as the population excess, including a tie at
   independent roles. Check by counting pair distances and again by
   summing all binary paths for n=1 through 9, with the two directional
   transition probabilities each in {1/5,2/5,3/5,4/5,1}. Check the
   n=1,2 zero exceptions. A single counterexample defeats the claim.
   Show how fixed-length selection based on a role pattern could
   reverse the conclusion. Evaluate the two rules of keeping only
   constant or only strictly alternating paths of length four in the
   two symmetric chains with change chances 1/3 and 2/3. Compare also
   with selecting exactly one adjacent change. No claim about the
   expectation for recorder-selected blocks.
2. **Measurement.** Test the [linked moment identity](model/plan.md)
   and its counterexamples exactly as specified there. A second
   implementation will form unconditional pair and triple probabilities
   from the true transition law by enumerating missed paths, bounding
   omitted mass, and explicitly summing start and end mark contrasts.
   Use both directional probabilities from {1/4,3/4}, all ordered
   pairs of the eight indicators, and miss probabilities in the
   transition order 00,01,10,11 of (1/4,1/2,1/2,1/4),
   (1/2,1/4,1/4,1/2) or (1/2,1/2,1/2,1/2). Sum through 64 consecutive
   joint misses per gap. Use exact rational arithmetic, check the
   identity without division against an absolute residual of 10^−14.
   Also check two endpoints of the k=−1/4 construction independently.
   If one fails, resolve it before any conclusion. Report g=0 and
   uninformative contrasts explicitly.
3. **Application.** Use the [paired annotation protocol](field/plan.md)
   to bound E in the recorded union under the stated timing and role
   rules. The prediction concerns the sign of this finite score after
   the fewest exclusive-credit repairs. Give separate counts for
   one-view omissions and incompatible role assignments. Compare
   with trusting one list alone on the same brackets. An independent
   implementation will check the principal bounds, with every date
   kept separate. The end marks are selected for having two detections,
   and no third complete record verifies gaps missed by both. Thus do
   **not** put these selected frequencies into the population identity.
   Do not fit a homogeneous chain across deployments.

The output should tell an analyst whether the question concerns a
realized union, a population under explicit assumptions, or unidentified
animal behavior. Do not substitute the sign of a raw change fraction
minus one half for either contrast. A mixture of hidden callers, extra
marks, wrong order, ambiguous links or persistent errors beyond one
transition can defeat the interpretation. See the separate
[memory test](https://github.com/DenisSergeevitch/whales2human/pull/4030).
No acoustic type, verified caller identity, listener response, behavioral
prediction time or translation check is being claimed. No reserved data
will be used. Run the bridge and independent calculation with Python
3.12 from the repository root using
`python3 -I experiments/switch-audit/bridge.py`. Field commands and
assumptions are in their own plan. Publish code, aggregate results and
links, keeping all source observations outside the contribution.
