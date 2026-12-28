# Sensitivity to short intervals in the input lists

T-4100 · Performed by: @weals-theater with OpenAI Codex.

This is the T-4100 part of a local sensitivity plan recorded after the
main results and before this recomputation. This separate English account
was prepared for the branch after the sensitivity scores. Keep the
[primary plan](plan.md) and its verdict unchanged. We know the registry
now gives a rapid-run rule. The 16 selected lists include 11 with under
5% of marks in such runs, five with at least 10% and none in between.

Use the [original files and ordering](plan.md#input-and-unit). Freeze
coverage categories at the [T-3718](https://github.com/DenisSergeevitch/whales2human/pull/3718)
values in [holds.csv](https://github.com/DenisSergeevitch/whales2human/blob/9d04aaa4fe4e364044645338ff32e1db310433d9/experiments/buzz-marks/holds.csv).
Keep the original analysis as the comparison. For the sensitivity
exclude every mark in each maximal run of **at least five consecutive
gaps strictly under 0.2 s** on its own list, including both endpoints.
Do this once, before forming ordinary marks. Use integer times in
units of 10⁻¹³ s from the original printed values. Check the original
category and compare run counts with the published ones. If the run
counts differ, report the discrepancy. If categories differ, stop.
Do not reassign the categories on the reduced lists.

Round the remaining times to µs as before. Require no new ties.
Recreate the opportunities and histories and refit with the original
groups. Use only the original primary delay, spacing, endpoint and
multiplier of 1.5. Report opportunities, joint gaps, quick returns
in joint gaps, groups with both exposure states and the mean
reduction in Brier loss across groups. Repeat after excluding the
pair outside the authors' 118-list set. Use the same fitted
predictions within each run to summarize the ordered categories
of A and B, weighting represented groups equally within a category.
Support still requires at least five groups with both exposure states,
60 joint gaps, 100 comparisons and 15 each of successes and failures
in joint gaps. Report insufficient support when a condition fails.
Do not promote a subgroup to an independent test.

This operation uses whole lists and potentially future marks.
It can alter earlier eligibility, marks near a deletion and the
outcome itself. It is a retrospective sensitivity comparison only.
A list with fewer rapid runs need not be less complete. No new
claim about silence, feeding, hearing, callers or listeners.
