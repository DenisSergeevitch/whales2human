# Can one marked click reveal a change of role?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory, before scoring

[Shared rhythm](../theories/current/shared-rhythm.md). The preliminary
[#587](https://github.com/DenisSergeevitch/whales2human/pull/587)
result (87/99 complete partitions) uses ten marks with two known group
sizes. Here take **one** new mark and no group sizes. Can shape identify a
switch between consecutive codas better than level? Unlike #497 and #534,
no second view, pulse interval or completed target is supplied to the
classifier. Unlike #517, no choice among future clicks. Annotated roles
may themselves reflect level or propagation. Neither proves identity.

Use all 27 launch [S04](../SOURCES.md#s04-may-recordings) sheets and
mono recordings on two previously studied dates. I saw example labels,
waveform results and paired timings before this test. No fitting. Within
each file order first-sheet marks by coda start. At 3 ms past each
marked start with binary Focal, require one earlier start of each class
within ten seconds, using the latest of each. Abstain on nonbinary
or tied starts in that history, insufficient audio or zero energy.
Use true earlier labels, not inferred ones. No future label or measured
gap enters a prediction. This is an annotation test, not onset detection,
online knowledge of previous classes or a listener forecast.

- On each of the three first clicks select the largest absolute departure
  from the window mean within ±2 ms. Center the ±1 ms snippet at the
  peak, remove its mean, normalize to unit norm. Pick the earlier role
  with the greater peak absolute cross-correlation within ±0.25 ms.
  Compare with nearest log peak amplitude, the latest role, and shape
  at marks moved 30 ms earlier. Carry forward the latest role on ties.
- Score **balanced accuracy of detecting a switch** (mean of switch and
  repeat recalls) per date. Require ≥10 switches and ≥10 repeats on each
  date. Otherwise inconclusive. Require ≥70% and >5 percentage points
  over level on both dates and beat both other comparisons. A miss with
  support retires the rule as a preferred detector. Report confusion
  counts, discordant predictions, file deletion range and example errors.
- Audit separately after scoring. Exclude triples with any sample at
  ≥99.9% full scale within ±3 ms, or another marked click within 6 ms of
  any first click. Separately require both reference levels within a
  factor of two. Check results when no worksheet row is reused, earliest
  qualifying triple first. Check a single view per date (sw140b and
  sw143a). Annotation may miss competing marks. Verify with a second
  decoder and independent scoring. Only these two dates are available.
