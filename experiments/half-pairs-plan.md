# Do the two halves of a five-click coda act like two linked pairs?

@weals-theater with OpenAI Codex, 2026-12-21. Exploratory. #607 tested forward order, #635 rotated calls and #754 looked for edge triplets. Here we compare three competing ways to pair four gaps, distinguish clock jitter from proportional variation and reconstruct hidden timing without choosing a peak.

I saw the headers, initial examples, length counts and previous work in these archives, including #754, #755 and #761. No scores for the four planned tests seen. No fit or holdout claim.

Use [Dominica S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2005–12, [Pacific S02](../SOURCES.md#s02-pacific-codas) v2 with complete calendar dates agreeing with year and [Galápagos S03](../SOURCES.md#s03-galapagos-codas) with count from the last nonzero gap. Keep exactly five clicks. Exclude rows with any expected gap below 15 ms. Within calendar date and count skip a row within 2 ms on every gap of an earlier retained row. Test the impact of this copy screen separately. Average within date then equally over dates in each archive.

Write the four gaps as a,b,c,d. The shared middle click splits them into two blocks. No templates, labels or inferred tempo classes. Use half credit for sign ties, equal credit among tied maxima.

1. **H1. Block organization.** The biggest split of the four gaps by absolute difference in pair totals should be ab|cd in at least 45% of calls, ahead of ac|bd (alternation) and ad|bc (outer vs inner). Exchangeability predicts a third. A smooth trend can also win this comparison. Repeat descriptively after removing the least-squares linear trend.
2. **H2. Fixed timing noise.** Relative unevenness inside the longer block should be smaller in at least 57% of cases, versus 50% for equal relative jitter. Use absolute pair difference divided by its sum and count equal sums as half. Also check absolute differences as a diagnostic of the fixed-noise account.
3. **H3. Pair orientation.** If each half accelerates or decelerates alike, knowing the first pair should identify which way round to put the two gaps in the second pair. Predict sign(d−c) by sign(b−a), require 58% accuracy and a lead of at least three points over both constant orders and sign(c+d−a−b). This is reconstruction with the last two gaps supplied unordered.
4. **H4. Locate the shared click from the other four.** With b+c known, the two pairs might expand by different overall factors. Predict the fraction b/(b+c) as a/(a+d) assuming matching inner/outer proportions. Require 5% lower mean absolute fraction error than equal spacing, reversed weights d/(a+d), and equal block totals, the last clipped to the possible interval.

For each test require ≥50 calls on ≥8 dates in every archive, otherwise inconclusive. Apply the numerical gates to S02. Every gain over a control must stay strictly positive in S01, S03 and after each S02 year omission. For H1 these include both rival partitions and 1/3, for H3 include 1/2 as well. Report paired date resampling, omit one Pacific year at a time and verify by a second calculation. Preserve all failures.

Condition on complete marked rows. One putative source per row. These archives cannot reliably identify speakers, recipients, echoes, missing detections or who heard a signal. Shared animals, annotation practice and repertoire mixtures may mimic a pattern. No test of meaning or subsequent behavior.
