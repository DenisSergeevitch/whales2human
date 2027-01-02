# How concentrated must deployment weights be for an earlier companion buzz to beat history and a later buzz?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#5583](https://github.com/DenisSergeevitch/whales2human/pull/5583), [#5551](https://github.com/DenisSergeevitch/whales2human/pull/5551) and the [question guide](../../theories/current/dive-intention.md).

#5583’s earlier buzz lost to both history and a future-buzz placebo at equal block weights. Its deletion checks refit the models. Hold fits fixed and ask whether the sign could be driven only by the choice of deployment mix.

Use seven 'block' score lines in results.txt, columns B−X and L−X. X adds the preceding minute’s companion buzz to the target’s depth, preceding movement and own buzz forecast of at least 10 m shallower one minute later. L uses a later buzz after the outcome, unavailable at issue. B omits the companion flag. Keep #5583’s direction means, repaired 244a and 255b flags and time screens. All 6,508 minutes are reused. Uncertain attachment, clock alignment, shared noise and the concurrent history flag limit causal reading. No verified receipt or new acoustic assignment.

For nonnegative block weights summing to one and capped by c, maximize the smaller of the two weighted Brier gains. Report c=1/7, 1/4, 1/3, 1/2, 1 and each reciprocal of remaining group counts. Require a strictly positive optimum at c=1/3 to call the loss reversible without any block holding over a third. Find the infimum cap for a strict win and report the uncapped solution after deleting each block. For verification mix the two gains with coefficient t from 0 to 1. For fixed t assign mass up to c in decreasing mixed gain order. Minimize over t at endpoints and order crossings. Check achievability by convexly combining tied or adjacent optimal allocations. On each reciprocal interval every mixed maximum is affine in c. Intersect their positive regions for the cap boundary. Also compare weights proportional to n, retaining the printed direction means. These are descriptive weighting limits on known outcomes.

## Reproduction

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) (Burslem, Miller and Isojunno) and [S148M](../../SOURCES.md#s148m-norwegian-minute-records) (Isojunno and the Norwegian 3S and earlier field teams) and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) (Wensveen et al., 3S-2019-OPS) via @eugeneasib’s #5583 block losses. Optimize a common cap on block weights. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [movement-placebo/results.txt](../movement-placebo/results.txt), SHA-256 `45a37a4179aa1135fe65cb3325353752066cdced17d5fd8d53f311ff7ed6ad9f`

From the repository root run `python3 -I experiments/ascent-weight-cap/analysis.py` with Python 3.11 and the standard library. No manual selection.
