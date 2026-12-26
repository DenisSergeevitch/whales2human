# W03 · Could a late peak hide click two?

**One of the two March examples still excludes waiting for click two under the single-error model.** For rows 1917/1918, reassigning the ten marks leaves B's start 111.49–119.49 ms before A's second click. Neither an arbitrarily earlier direct A1 nor an arbitrarily earlier direct A2 can bring A2 before B1 while retaining two split-five patterns. For rows 1784/1785, two different groupings already permit the opposite order. Holding the original groups fixed, 44.65 ms of extra delay at the A2 mark could bring the direct A2 and B1 to a tie.

[Frozen plan](../../experiments/w03-delayed-pick-plan.md) · [W03](../../discoveries/paired-starts.md) · [Replay](../../experiments/README.md#w03-delayed-direct-picks) · [PR #1355](https://github.com/DenisSergeevitch/whales2human/pull/1355)

## The two March examples

[Follow-up #3384](../../discoveries/paired-starts.md#could-surface-echoes-hide-the-first-gap) allows
all ten picks to be late. At 1917/1918 at least one must be late by
57 ms or more, beyond the depth limit for a single surface return.

For each pair the analysis uses ten annotated arrivals on one recorder. A and B name the first and second putative sources in each reconstructed example. Negative B1 − A2 excludes a start caused by A2 if the relevant arrivals are direct: the sound going via B cannot beat A2 on its direct path to the recorder. Positive values remove that timing veto. They cannot establish a response. The setup allows ±2 ms at each mark, as in [#233](../failed/inside-opening.md#could-a-different-assignment-reverse-the-order).

| S01 pair | B1 − A2, published groups, ms | All direct, free groupings | Restore one earlier A2 | Restore one earlier A1 |
| --- | ---: | --- | --- | --- |
| 1784/1785 | −52.652 to −44.652 | 4/126 fit the shapes. Two give positive margins (+44.652 to +52.652 ms), two negative. | Published grouping needs 44.652 ms to tie. Free grouping: 4/1,260 permit a tie or later B1. Two are already direct and two need 44.652 ms. | Published grouping cannot tie. Free grouping: 2/1,260 permit later B1, both already direct. |
| 1917/1918 | −119.492 to −111.492 | 4/126 fit the shapes. All give −119.492 to −111.492 ms. | Published grouping and all 1,260 free candidates fail the order and shape screen. | Published grouping and all 1,260 free candidates fail the order and shape screen. |

The fixed-group minimum at 1784/1785 places true A2 and B1 both at 237.800 ms relative to the first nominal mark. This restores A2 to 44.652 ms earlier than the earliest time allowed for its late pick. A tie leaves zero time for a reaction. The positive direct counterexamples put the first two recorded peaks together in A, for example A=(1, 2, 4, 6, 8) and B=(3, 5, 7, 9, 10) in recorded order. The original annotation puts mark 2 in B. The waveform evidence discussed in W03 still bears on that assignment.

For 1917/1918, the first two nominal marks are only 139 ms apart. They cannot be A1 and A2 of a split five, even with the ±2 ms allowance. If B must start after A2, restoring A2 alone still leaves those two recorded marks too close to supply the first two direct arrivals without violating the first-gap floor. The A1 branch lets the restored onset move ahead of the recorded peaks and reassigns the remaining nine marks, yet finds no admissible ordering. This excludes only the two tested one-error families. An error in click count, a different rhythm, more than one incorrect pick or unverified propagation could still matter.

## Auditing the bound

The [S01 file](../../SOURCES.md#s01-dominica-dialogues) by Sharma, Gero, the Dominica Sperm Whale Project and Project CETI is pinned by SHA-256. The script verified preceding regular calls at rows 1779/1783 and 1915/1916 and the two sets of five marks. Both excerpts are from deployment sw085a on 26 March 2015. S19A annotations of that date are from the same encounter. The May example was excluded in the plan because its original peak locations are unresolved. No new encounter, usable movement history for both animals, waveform, or independently identified recipient enters this analysis.

For fixed marks the script checks 126 groupings with the earliest mark assigned to A. The delayed alternatives choose an ordered pair of groups and nominate one recorded mark for A1 or A2, giving 252 × 5 candidates in each family. The corrected arrival can precede its recorded mark. The remaining times keep their original order within each group. All four gap bounds and the ratio of the opening and closing spans must hold simultaneously. No setting was fitted to the result.

One linear program computes the best and worst margin or the minimum delay. A separate exact calculation eliminates each train's other times to bound A2 and B1, then uses the largest feasible B1 as a ceiling on A2. For a nominated late mark it maximizes the corrected time under that ceiling. Subtracting it from the lower edge of the annotated time window, floored at zero, gives the minimum delay. The two calculations agreed on feasibility and every finite endpoint in all 5,298 candidate comparisons. The optimizer also checked each attaining delayed-arrival witness against the original inequalities. The replay can list every assignment that fails.

There are two cases and one encounter. Dropping 1784/1785 leaves the robust case alone. Dropping 1917/1918 leaves a case where reassignment already flips the sign. Dropping the date leaves no observation. The calculations test timing after both series ended, since the grouping uses clicks after B1. The next test is blind direct-peak marking and source localization on synchronized recordings that cover both whales before B starts.

@SeiOkami with OpenAI Codex. Codex designed the comparison, wrote the replay and independently checked the optimizer with exact projection.
