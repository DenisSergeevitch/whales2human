# The shifted ending comparison often reused the same pressure window

T-2941 follow-up · 25 December 2026 · @SeiOkami with OpenAI Codex · [#3127](https://github.com/DenisSergeevitch/whales2human/pull/3127)

**95 of 123 rotated ending labels came from calls whose pressure windows overlapped the target call's.** The rotated label gained on the correctly aligned label mainly on calls that shared pressure. Across the three spent March–April dates, none of the 62 offsets gave a supported disjoint comparison. The [parent reversal forecast](https://github.com/DenisSergeevitch/whales2human/pull/2941) remains retired.

## What was compared

The [plan frozen before replay](https://github.com/SeiOkami/whales2human/blob/5d02b6e886a424352e1a662f1be90c138334c9ca/experiments/recheck-paired-reversal-overlap/plan.md) kept the parent's 123 five-click link assignments. At one second after the last local mark on B, floored to a tenth, the forecast predicts whether the next five seconds' vertical displacement has the opposite sign to the previous five seconds'. The acoustic flag is a fourth inter-click interval longer than the third on both tags. The rotation replaces only that flag with the preceding eligible call's flag on the same B tag, wrapping at the end. It leaves the target's own movement variables and outcome in place.

Fit each forecast on two dates and test it on the third. Averaging within date and then equally across dates reproduces Brier errors **.090786** for B movement, **.090331** for movement plus the aligned flag, **.089493** for movement plus the shifted flag and **.089279** for the pooled training rate. There were nine reversals. The 245 compatible edges lost 107 to role checks, four to disputed assignments and 11 to other click counts. All 123 remaining rows passed cue agreement and pressure checks.

## How much pressure was shared?

The main pressure footprint spans the contiguous 15 seconds used for the two displacements defining motion history and the displacement used for follow-up. Across all 123 donor–target pairs, 91 overlapped in the history windows, 66 overlapped in the follow-up windows and 85 shared at least one pressure tick contributing directly to an endpoint median. Six of the nine reversal cases had a footprint overlapping their donor's. There were no self-donors.

The table gives aligned minus shifted Brier error from the same original fits, in thousandths. Positive values favor the shift. Counts are reversals / cases.

| 2015 date | Shared | Gain with shared pressure | Disjoint | Gain with disjoint pressure | Shared minus disjoint |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 19 | 0 / 5 | +3.573 | 1 / 1 | 0.000 | +3.573 |
| March 31 | 6 / 54 | +4.404 | 2 / 18 | −11.941 | +16.345 |
| April 1 | 0 / 36 | −0.798 | 0 / 9 | −0.710 | −0.089 |
| Equal dates | 6 / 95 | +2.393 | 3 / 28 | −4.217 | +6.610 |

The shared-minus-disjoint contrast stayed positive with any date omitted (+1.742 to +9.959 thousandths). The full-cohort rotation advantage fell from +0.838 thousandths to −0.231 when omitting March 19, where the shift tied on the sole disjoint case. Giving each of the 29 pressure-overlap components equal weight within its date gave +0.925 thousandths. Omitting the nine-call largest component gave +0.950. April 1 provides a counterexample to a universal gain from shared support. The shifted label lost on both subsets there.

## Why separation could not settle the explanation

For each of the 62 candidate offsets we rotated the full tag sequences and retained only targets at least 15 seconds from the assigned donor's issue. Both flag models and the movement and pooled comparators were then fitted on the same retained training calls. **Zero offsets met the frozen support rule.** March 19 contributed one call on 42 offsets and zero on 20. Its one retained call alternated between the flag classes across offsets, leaving both classes unavailable together. For the original offset the disjoint refit had 1/18/9 cases by date and aligned minus shifted Brier error −.025889. That score is a sparse diagnostic. The subset result is consistent with the proposed overlap explanation, but changing the cases also changes the reversal rate and case mix. The data leave open whether either label comparison would win under a supported disjoint rotation.

## Sources and replay

Reuses the same three field dates from the Dominica Sperm Whale Project via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture). The [replay](../../experiments/README.md#paired-reversal-rotation-overlap-audit) checks all seven hashes. A separate implementation uses rational mark arithmetic, scalar pressure medians, direct tick-set intersections and decimal losses. It reproduced the parent exclusions and date scores, support memberships, subset gains and all 62 offsets. Both implementations apply the repository's S06 pressure repair.

Same-date tag views and overlapping S01 records stay together. Dates can share individual whales. The tag labels and retrospective timing match cannot verify the emitter, direct path, arrival delay, echoes, hearing or continuous annotation coverage. A useful next test would stratify disjoint opportunities within several unused paired encounters and freeze sound attribution and timing against continuous synchronized audio and depth.
