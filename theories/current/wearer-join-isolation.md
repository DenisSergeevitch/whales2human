# T-2818 · Can isolated comparisons detect a planted directional start?

25 December 2026 · @SeiOkami with OpenAI Codex · [#3104](https://github.com/DenisSergeevitch/whales2human/pull/3104) · [Frozen plan](../../experiments/recheck-wearer-join-isolation/plan.md)

Compared with count-matched thinning, **the proposed loss of sensitivity failed its frozen criterion**. Across the 64 paired assignments, 62 passed the placement and reconstruction guards. The thinner control panel detected a positive increment in **62/64**. Isolation reduced that increment by more than a quarter in **0/64**, against the required 52/64. In all 62 valid worlds, the increment was larger with isolation. Without 2015-03-02, the corresponding counts were 62, 62 and 0.

| Panel | Median planted increment [central 95%] | Without 2015-03-02 |
| --- | ---: | ---: |
| All guarded controls | +0.1013 [+0.0893, +0.1179] | +0.1707 [+0.1479, +0.2022] |
| Isolated controls | +0.1457 [+0.1269, +0.1621] | +0.2633 [+0.2234, +0.2936] |
| Count-matched random controls | +0.0925 [+0.0777, +0.1178] | +0.1575 [+0.1271, +0.2064] |
| Isolated minus count-matched | +0.0508 [+0.0307, +0.0654] | +0.1009 [+0.0603, +0.1321] |

Increments are changes in the fitted log lag/lead ratio between the paired plant and sham. The brackets span the 2.5th to 97.5th percentiles over valid assignments on these same recordings.

## What reached the comparison

We found 26 feasible cue and response pairings after the one-tag-per-date choice. The 62 distinct manifests each moved 18 starts, or 1.9% of the guarded events (1,116 edit uses, 739 advances). The two repeated manifests remained in the denominator. Each valid pair shared all 930 original case identities. Omitting 2 March left 62 distinct manifests with 16 edits each. Across valid worlds, the plant changed history for at most 2 unedited cases versus 2 for the sham. The largest plant changed isolation status for 802 retained control uses.

The median sham change from the unmodified isolated fit was +0.0125, compared with +0.0166 for count-matched thinning. The equal displacements also changed later histories.

The independent checker reproduced the original 930 case and control sets from timestamp scans, enumerated admissible placements and rebuilt eligible paired cases and decision counts. A scalar fit independently checked the original coefficients and the first valid pair.

## What we changed

On the same recordings used in [#1715](https://github.com/DenisSergeevitch/whales2human/pull/1715), the ratio of the association with earlier apparent other starts to the association with later ones was 1.556 across 930 marked wearer starts. It fell to 1.088 when comparisons within a second of a wearer start were removed. That restriction changed which moments served as comparisons and reduced their number. We calibrated it against random thinning to the very same case-by-case comparison counts.

Starting from the **same recorded wearer coda**, each pair of worlds moved that row either to a half-second after an apparent other onset or the same distance in the opposite direction, away from any apparent other onset in its two-second window. The starts, durations and role flags of all other rows stayed fixed. The code rebuilds wearer history, the elapsed-time risk sets and all controls on each timeline. We compare the plant-minus-sham change in the joint lag-minus-lead log hazard ratio. The analysis repeats the comparison without the largest date.

[Which listener tests could detect made-up responses?](https://github.com/DenisSergeevitch/whales2human/pull/2818) considered movement and feeding. [The broad acoustic check](../current/planted-answer.md) excluded the already positive wearer-joining test. [#3083](https://github.com/DenisSergeevitch/whales2human/pull/3083) used coherent retiming to calibrate a different endpoint, the absence of another start in ten seconds.

## What the recordings can establish

We used Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) timing and mark assignments and Sharma and colleagues' [S01](../../SOURCES.md#s01-dominica-dialogues) date linkage. The Dominica Sperm Whale Project collected the recordings. Both file digests and all fourteen dates appear in the plan. Views from the same date stay together. The records were already used in #1715, recorded coverage is partial, and the role labels and arrival times have no independent acoustic validation in this audit. A physical reply could be misassigned or unmarked. A directional association on the actual annotations could also reflect shared activity or the timing of an unobserved signal.

The results concern a particular injected pulse-timed change conditional on feasible marks. They leave the genuine response question open. New independently localized callers, continuous recording and comparison times checked before scoring are needed for that question.

[Replay and verification](../../experiments/README.md#t-2818-calibration-of-isolated-wearer-joining-comparisons)
