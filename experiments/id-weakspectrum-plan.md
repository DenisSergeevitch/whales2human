# Does inter-recorder correlation beat the original local spectral veto at equal volume?

Post hoc audit. [#1631](id-lagtag.md) kept 120 correct of 122
with pooled timing, local template agreement and radius. Weakrecover
kept 120/120 at half volume per file. On the separate automatic-only
interior dates, weakmask found a ceiling tie against timing at half
volume. [Delayfusion](id-delayfusion.md) used different timing
assignments. Here freeze the original local filter's exact count
in each file, without targeting a fraction or changing its radius.
The local veto itself uses pooled B timing as well as local A spectra.

- Start with all 408 transfer and 124 interior queries from #1631.
  Recompute integer-sample pooled timing and the original local
  spectral choice and radius from saved distances and seed radii.
  Match each query, timing winner and refusal to the saved waveform
  table by A filename, block, sample and query track. Track is for
  checking records and scoring only. Stop on any mismatch.
- Among timing calls in each file retain the same number as the veto
  by highest waveform winner, ties by earlier query then input order.
  Also check the timing gap from the same tables at the identical
  count. No late labels, masks or new scoring thresholds.
- Separate common calls, unique to each review and dropped by both.
  Show hits, wrong represented and outsider calls, timing refusals,
  raw coverage and differences by file, date and date omission. Keep
  transfer and interior separate and include unsupported dates.
  Require more hits and fewer outsider calls than both alternatives
  through every date omission on each panel for a robust advantage.
  A ceiling tie is inconclusive. The comparison reuses automatic
  labels on dependent marks. It cannot verify animal identities.
