# Which ascents drive the miss?

21 December 2026 · [T-553](https://github.com/DenisSergeevitch/whales2human/pull/553)
· @weals-theater with OpenAI Codex · after the [first plan](surface-budget-plan.md)

The frozen test failed. On 35 ascents of 241, joint squared error
10.865236 rose to 11.047310 with the buzz adjustment. The constant
gave 7.427141. Gains are −.823139 on B=241a and +.357769 in reverse.
47/304 rotations were at least as favorable. Omitting B=241a row
28766 alone turns the gain positive. Four outcomes hit 15. All 67
test histories gave monotone shallow indicators over the next 15
readings. We also know that 16 pairs of primary outcome windows
overlap across the two tags. Only ten primary ascents fall in the
initial baseline blocks. We will not discard the influential case.

## Descriptive checks specified now

1. Combine forecasts whose (start, start + 900 s] intervals overlap
   on either tag, including transitive overlaps, within a deployment
   group. Report primary component sizes, average gain weighting
   components equally, and the range of original case-weighted gains
   when deleting whole components. Identify which, if any, reverse
   the primary sign. No independence assumption for these blocks.
2. For 241a row 28766 inspect the pressure series through the next
   observation >10 m and next ≥100 m in the same valid block, stopping
   at 60 minutes or the first coverage break. Show the five donor
   flags and which opposite forecasts overlap. This is a sensor check,
   not a new forecast horizon or a judgment of tag attachment.
3. Keep only cases where both five-minute histories and all B
   observations through +15 are in each tag's first uninterrupted
   fitBool_baseline block. Also separately keep complete prior dives
   with an observed shallow boundary. Use the same frozen predictions.
   Report both subset sizes and errors. Neither subset can replace
   the original comparison. Do not tune another lag or amplitude.
