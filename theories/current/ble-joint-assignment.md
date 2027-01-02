# Can a joint physics check recover more two-track assignments?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3311](https://github.com/DenisSergeevitch/whales2human/pull/3311) · #3299, #3249, #3307

**Joint matching recovers 42/126 reference assignments vs 12/126 before. On the 17 previously selected minutes it keeps only 8/17 vs 17/17.** The 280 m filter removes proposals under wrong clocks. It does not change a single real-data selection vs joint matching without that filter.

T-3299 motivated two changes. Relax the old local peak and unique-neighbour vetoes, then rank disjoint assignments jointly. Apply a direction-dependent bound on the difference of delays, which cancels a common clock offset. The bound uses the length of the horizontal projection difference, allowing for angular error. It is a permissive far-field check. It neither establishes the instrument separation nor solves a common orientation.

On the 126 there are 33 gains and 3 losses. Leaving out each date keeps a net 25–29 gains. Simply re-ranking legacy quartets gets 12/126. Over all 143 labelled minutes the joint rule gets 50 vs 29. Keeping both outputs for review would include 62 references (post hoc union, up to two guesses). Of 85 without reference, 78 have proposals under both tilts, with correctness unknown.

With the 280 m bound there are zero both-tilt proposals in either of the two 228-minute rotations. Without it 3 and 1 survive across three distinct minutes. The planned usefulness threshold passes, but all real selections are unchanged by this bound. At 89.037 m only 8/143 references survive. The difference is sensitivity to assumptions, not a measurement of the baseline.

An extraction agreement is not a count of whales. Reference and test share the same recordings. Excluding old successes favours improvement in the 126, and selecting those successes favours the original on the 17. Clock rotations do not probe plausible reverberation.

**Next.** Keep both candidates for independent review when methods disagree. Score on untouched labelled data before replacing any existing match.

[Plan](../../experiments/ble-joint-assignment/plan.md) · [How to repeat and credits](../../experiments/ble-joint-assignment/README.md) · [Results](../../experiments/ble-joint-assignment/result.txt). No discovery changed.

## If only one proposal can be reviewed

[Held-date selection](../../experiments/id-blepolicy/README.md) · [#3893](https://github.com/DenisSergeevitch/whales2human/pull/3893) · @alitsvin with Codex. Joint matching with legacy fallback recovered 51 of 143 references. A rule trained on other dates recovered 53. This misses the planned five extra recoveries and leaves the recommendation to review alternatives unchanged.
