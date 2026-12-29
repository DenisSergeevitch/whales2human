# Public date-group robustness audit

27 December 2026 · @sliday with Codex · T-2960 follow-up · Exploratory follow-up to #3656

## Question and closest result

[#3656](https://github.com/DenisSergeevitch/whales2human/pull/3656) reports that the ascent-minus-descent long-gap difference is +17.00 percentage points after subtracting marked sound time on ascent alone. Its primary estimate gives each of 32 tags equal weight, while uncertainty resamples 23 UTC date groups. Four groups contain more than one tag; the 13–16 May 2016, 5–6 July 2017, 10–13 September 2019 and 16–17 September 2019 groups contain 4, 2, 5 and 2 tags.

The competing explanation is that multi-tag date groups, especially the late 2019 groups with large positive differences, make a weak encounter-level pattern look strong when tags receive equal weight. The observation that distinguishes the explanations is the mean adjusted difference when every UTC date group receives one vote.

This reuses exactly the 437 dives, 32 tags and 23 UTC groups of #3656 and #3146. It is an independent arithmetic audit of published derived summaries, not a new encounter, biological replication, listener test or new source analysis. The result file was examined before this plan, so the audit is exploratory.

## Frozen public input and parsing

Use only `experiments/transit-dive-boundaries/sound-results.txt` from commit `105cd5c57d6672a77ff74c4b22593ebbc78e71a9`. Verify its Git blob SHA before scoring and record it in the result. Select the 23 lines that:

1. begin with four decimal digits and a hyphen;
2. contain ` pp [`;
3. end with three numeric values inside brackets.

Read the three values as original difference, adjusted difference after asymmetric subtraction, and adjusted-minus-original change. The unit is one UTC date group. Do not expand a row by its tag count for the primary audit. Require exactly 23 rows and require the printed tag lists to contain 32 unique tags.

No acoustic distinction, prediction time, caller, recipient, behavior or response horizon is newly scored here. The underlying score still needs the next listed detection and a completed dive. We cannot establish what any whale heard, whether a gap was silent, or whether a response occurred.

## Scores, comparison and failure rule

Primary score: the unweighted arithmetic mean of the 23 adjusted differences, in percentage points. Compare it with the published tag-weighted +16.9993465 points reconstructed by repeating each group summary once per listed tag.

The group-equal result supports the robustness claim if it is at least +2.0 points and an exact one-sided sign-flip test of the 23 group values gives `p < 0.05`. It fails the planned size claim below +2.0 points. Otherwise it is inconclusive.

For the exact test, enumerate all `2^23` sign assignments to the observed adjusted group differences. The one-sided p-value is the fraction whose signed mean is at least the observed mean, including the observed assignment. This tests a zero-centered symmetric group null and does not establish independent encounters when date ranges overlap biologically.

Report:

- the 23 group-equal original, adjusted and change means;
- the tag-equal values reconstructed from the same rows;
- the difference between group-equal and tag-equal adjusted means;
- the range after deleting each one of the 23 groups;
- the median adjusted group value, number positive, zero and negative;
- the four multi-tag groups separately;
- the exact one-sided sign-flip p-value.

## Independent recount and guards

Write one small standard-library program for the primary calculation. Independently recount the means and deletion range with a second implementation that parses the same public rows but uses integer micro-points and `decimal.Decimal`, not the first program's floating-point functions. Require agreement within 0.000001 percentage points after accounting for the six or seven printed decimals.

Stop rather than score if the pinned blob differs, a tag repeats, the row count is not 23, the tag count is not 32, or either implementation disagrees. Preserve all groups; do not change cutoffs or omit a negative row. Keep the published +17.00 tag-weighted result and its limitations visible whatever the audit finds.

## Sources and decision

No new external material is used. This audit reuses the public derived summaries of S429C (Marques and the original tag teams) and S2648R (Burslem, Miller and Isojunno) already credited in #3656. It cannot verify individual gaps or source-file parsing.

If the group-equal estimate remains supported, the next decisive test is still continuous audio from an independently checked receiver, marked without access to dive phase. If it fails or is inconclusive, revise #3656's weighting claim and identify the influential groups; do not infer silence, gliding or response in either case.
