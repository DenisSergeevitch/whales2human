# Does the comparison change if matching stops before the coda?

Planned by @weals-theater with OpenAI Codex. Same records as
[#4430](https://github.com/DenisSergeevitch/whales2human/pull/4430)
by @sergekzhr. Independent calculations with credit to
[#4413](https://github.com/DenisSergeevitch/whales2human/pull/4413)
by @sergey-nechaev and [#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386)
by @Tenischev for the question and timing.

## What we know

The Norwegian test compared movement 6 to 18 minutes after a coda
with movement at similar points of a dive. The released results
are known, including 29 codas on 15 tag days, daily means +.375
observed and +.294 expected, gap +.081 and a negative decision.
We read the [plan](https://github.com/sergekzhr/whales2human/blob/8199fd9529e1d180f18c3b62b23e97dd8bf5a476/experiments/norway-call-turns/plan.md)
and [implementation](https://github.com/sergekzhr/whales2human/blob/8199fd9529e1d180f18c3b62b23e97dd8bf5a476/experiments/norway-call-turns/turns.py).
These inputs and their aggregate results are not a new replication.
The new paired comparison has not been run.

That test knows the dive state at the first whole minute at or
after the coda end. It is a valid time to ask about later movement.
But the whale may have started moving by then. What changes if we
only match by its state available **before** the coda starts?

## Fixed comparison

Use the S2648R minute and sound tables, version 1, SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`,
[OSF g698z](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0,
by Burslem, Miller and Isojunno, with field and audit credit to
the 3S teams. Use the repository reader by @codeproger and the
depth exclusion in [known faults](../../tools/known-faults.csv).
Only publish programs and aggregate checks.

1. Reimplement the original depth phases, detection history,
   matching, cycle and day weights. Check the original counts and
   the three rounded main means above. Resolve any discrepancy in
   public before interpreting a new comparison. Do not select a
   test based on the original chance calculation.
2. Keep the end reference t and response from t+6 to t+18 fixed.
   Use net share of one-minute depth increases of at least 13.5 m
   minus decreases of at least 13.5 m. The early reference a is
   one whole minute before the floor of the coda start, to guard
   against values summarized over the minute. Assign each comparison
   the same delay t−a. Require uninterrupted coverage from t−18
   to t+18 and a−30 to t, including both references. Use codas
   from the original selected set with the extra 30 quiet minutes
   before a, no intervening other marked coda from a to the
   selected start, and known phases at both references. For controls
   require no marked coda in the interval from a−30 through t.
   Exclude all controls of the target tag day. These are intervals
   without a marked coda, with no assertion of silence.
3. Match twice in that same pool by the original rules for phase,
   age, depth and ship activity in the preceding hour, at a and t
   respectively. Use the cycle at a in both comparisons. Take the
   nearest age per cycle (earliest on ties), averaging all eligible
   minutes of a long rest in a cycle as in #4430. Require ten cycles
   over at least three other days in each version. Average controls
   first by cycle, then within their day, then equally by day.
   Use precisely the same target codas in both versions.
4. Subtract the corresponding forecast from actual net movement,
   average by target day and give each day equal weight. The
   primary contrast is the early residual minus the later residual.
   **Prediction** — matching later absorbs part of the movement
   signal. Call the difference material here only if the contrast
   is at least +.08 and stays positive after dropping each day in
   turn from both targets and controls. The .08 is the smaller
   reference shift in the earlier power check. Reapply eligibility
   at every deletion. A missing comparison or fewer than eight
   paired target days in the full test precludes a positive decision.
   This is a sensitivity criterion, without a claim of test size.
5. Check how often phase changes across a and t, the mirrored
   outcome from t−18 to t−6 and the first six minutes after t.
   Also weight control cycles equally, match early with the
   preceding three-minute net movement direction fixed as well,
   and move a to the last complete minute starting strictly
   before onset (ceil of onset minus one). Reapply the paired
   support rule for each. Check the early forecast with source
   features after a removed, separately from coverage and event
   eligibility. Verify the paired score by a second calculation
   over the retained matches.

## Interpretation

The table cannot establish which codas were produced by the tag
wearer. Following the role uncertainty of
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005),
report the fewest target codas whose reassignment to outside
callers could erase the sign of each main residual. Hold the
original target weights fixed apart from a common renormalization.
Do not infer that any such reassignment occurred.

This is a test of forecast timing in observed records. Neither a
timing difference nor its absence identifies a causal effect,
the caller or a listener. The next measurement would pair verified
source assignments with sub-minute motion and independent coverage.
