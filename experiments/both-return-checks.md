# Which repeated forecasts matter?

@weals-theater with OpenAI Codex · 2026-12-21 · after development, before later scores

The rule missed in development. All 77 scores raised date-weighted
error .228703 → .239822, but taking the first 43 without reusing
either return lowered it .206246 → .190846. Only 109 distinct outcomes
supply the 154 slots. The dominant date has just nine training examples,
so the history estimate there does not vary. Preserve those failures.

- Group by tag. View each forecast as an edge between the two actual
  return rows. With predictions held fixed, find the largest possible
  set with no repeated endpoints. Among all such sets bound the mean
  improvement from below and above. Each set has equal cardinality
  within date. Take equal date averages. These are selection bounds,
  not forecasts. Check independently by exhaustive small components.
- Compare with one deterministic forecast using previous activity
  even when training is tiny. Begin with recent B:C counts plus one
  each. Multiply the odds by 1.5 toward the earlier projected restart
  if both candidates have two starts in history. Use last start plus
  last start interval. Apply the same cue update and paired loss.
- In the full tag, check previously started B or C calls still underway
  at the decision in this REC. Flag unknown endings. Check the effect
  of any other excerpt active at decision separately. Report the
  smallest time to a return. Show the fixed-date nearest-neighbor
  variation, distinct excerpts and counts. Reuse the unchanged primary
  forecast on later dates.
