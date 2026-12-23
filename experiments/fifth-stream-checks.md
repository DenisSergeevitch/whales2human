# After 120 of 127 assignments agreed

Exploratory checks, after seeing the primary scores including 36
disagreements and the one-hit advantage over level without sw140b.
Keep the [plan](fifth-stream-plan.md), selection and verdict unchanged.

1. Could level and timing **together** supply the same gain? Add
   their row scores (both negative absolute log discrepancies).
   Then give those two scores any fixed nonnegative relative weight,
   optimized in hindsight over all the retained targets to bound
   this family. Use exact floating sign for this optimistic bound,
   with ties counted wrong. Include each pure rule.
2. Count paired wins and losses against level by date and file.
   Compare the first retained case per file. Drop third-row targets
   only as a sensitivity check. Look for any repeated mark in retained
   windows. Exclude the whole window if the next mark is within
   6 ms of the fifth or if a preceding control center is within
   6 ms of a worksheet mark, reporting each exclusion separately.
   These are retrospective filters.
3. Compare the gain when the two past same-position inter-row lags
   could **not** be constant (difference >8 ms, assuming each mark
   within ±2 ms). This cannot rule out paths with changing delay.
   A row may be a reflection or another annotation of a pulse.
4. If the isolated control still performs well, compare to the most
   common local choice implied by the prefix. For ABAB choose A,
   for ABBA choose B (alternate after the fourth). Compare this on
   all disagreements as well.
