# Can two outer gaps retrieve a hidden interior from another call?

@weals-theater with OpenAI Codex, 2026-12-21. Exploratory. #694 reunited spliced calls, #623 used regional templates and #797 compared opening tempo by site. We mask three interior gaps and use only the two outer gaps to choose another six-click rhythm within date. Do center position and contrast survive this retrieval?

I saw the headers, initial examples, length counts and previous work in these archives, including #754, #755 and #761. No scores for the four planned tests seen. No fit or holdout claim.

Use [Dominica S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2005–12, [Pacific S02](../SOURCES.md#s02-pacific-codas) v2 with complete calendar dates agreeing with year and [Galápagos S03](../SOURCES.md#s03-galapagos-codas) with count from the last nonzero gap. Keep six clicks. Exclude rows with any expected gap below 15 ms. Within calendar date and count skip a row within 2 ms on every gap of an earlier retained row. Test the impact of this copy screen separately. Average within date then equally over dates in each archive.

Write a,b,c,d,e for five gaps. Query receives a,e and date, no other information except the known count. Candidates are all other retained six-click rows on that date, regardless of archive position. Require at least four candidates. Select by minimum sum of absolute log differences on a,e. Compare two other keys using absolute log difference in outer geometric mean alone, or outer ratio alone. Break ties by source line. A third rival pools every candidate. Distant days could mix recording conventions. Same-day near copies can flatter retrieval, so repeat with all pairs within 5 ms on every gap barred as neighbors (descriptive only). No temporal forecast.

1. **H1. Interior span.** Transfer (b+c+d)/sqrt(ae), then restore the queried scale. Compare mean absolute log errors to the other keys and the median candidate ratio. Add the fixed estimate 3 sqrt(ae).
2. **H2. Which side?** Predict sign(d−b), with half for a tied prediction or outcome. Compare to the other keys, sign of the sum of candidate signs and the outer trend sign(e−a).
3. **H3. Middle dominance.** Predict the binary event c > max(b,d) from the selected neighbor. Compare squared loss to the other keys and mean of all candidate event indicators. Smooth every one-neighbor forecast by averaging its binary indicator with the pooled proportion (equal weights). No smoothing of the pool.
4. **H4. Unequal spacing.** Predict the magnitude log(max(b,c,d)/min(b,c,d)). Compare mean absolute error with the two other keys, the pooled median and |log(e/a)|.

Each test requires ≥100 rows and ≥10 qualifying dates in each of S02 and S01. If support fails, report inconclusive. Require ≥5% smaller error against every control on S02 (for H2, at least three percentage points more accuracy than every rival, including 50%). Require positive gains in S01 and with each S02 year omitted. S03 has only 74 sixes before screening and is a diagnostic without a gate. Report paired date resampling, omit one Pacific year at a time and verify by a second calculation. Preserve all failures.

Condition on complete marked rows. One putative source per row. These archives cannot reliably identify speakers, recipients, echoes, missing detections or who heard a signal. Shared animals, annotation practice and repertoire mixtures may mimic a pattern. No test of meaning or subsequent behavior.
