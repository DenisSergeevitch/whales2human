# Can every maximal pairing within tag and click count retain a fast-opening descent advantage?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#3120](https://github.com/DenisSergeevitch/whales2human/pull/3120), [#3482](https://github.com/DenisSergeevitch/whales2human/pull/3482), [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592), [#5693](https://github.com/DenisSergeevitch/whales2human/pull/5693) and the [question guide](../../theories/current/dive-intention.md).

#3120 reports 270 tagged descents in 289 fast openings, and #3482 asks about families. Large differences in click count and in how much each animal calls could create a pooled contrast. Test support and the full range under one-to-one matching without choosing convenient slow calls.

Keep only S19A rows labelled by tag in calls.csv, at least five clicks, known diving or not diving, and fast_start 0 or 1. Exclude all S5064R line numbers, sw106a (detachment risk), sw133a and sw133b (timing or credit). Compare to all otherwise eligible tag labels before these exclusions. Treat exact file as tag and numeric day code inside swNNNx as one deployment day, keeping letter suffixes together even for uncertain dates. Inherit #3120's exclusion of dual wearer credits. The printed fast label means five clicks in under 0.5 s, diving means downward speed above 0.2 m/s at the call. This is the provisional caller's contemporaneous state, without a future horizon or identified recipient. Incomplete surface listing, clock faults, repeated views and uncertain assignments preclude an estimate for all calls.

Within file × clicks take min(fast, slow) pairs using each row once, requiring opposite speeds of opening. Include all such strata. Compute the smallest and largest possible fast minus slow diving fractions globally by selecting that many rows of each arm in each stratum, adverse labels first then favourable. Compare pooled unmatched rates, print per-day bounds and repeat dropping each day. Verify attainable extremes by building witness selections and by counts of labelled cases forced into each side. Require strictly positive lower bound overall and on every nonempty omission. Report unmatched rows and any day allowing reversal. Shared submergences remain dependent.

## Reproduction

[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, DSWP) and [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al., v2), masked using [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev via @crimeacs’s #3120 calls.csv. Bound the contemporaneous descent contrast over all largest matching sets. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [dive-call-labels/calls.csv](../dive-call-labels/calls.csv), SHA-256 `935b8ec2140bb9c41e790b3ab2dd9996e8282bf7998fa693c2f8e5b4a2fc0c18`
- [s19a-rows/rows.csv](../s19a-rows/rows.csv), SHA-256 `cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494`

From the repository root run `python3 -I experiments/matched-openings/analysis.py` with Python 3.11 and the standard library. No manual selection.
