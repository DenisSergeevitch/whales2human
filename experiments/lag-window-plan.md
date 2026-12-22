# Can two earlier links narrow a calibrated arrival window?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory

We know the close examples in #81, #395 and #638, depth-sample
agreement in #616, and the bracketing counts in #655. Here forecast a
**time interval** for B's marked start at A's marked start, given a
log of earlier confirmed links. No later anchor (#655), interpolation
(#638), sensor sample (#596) or forecast of a speaker label (#647).
A and B denote instruments, not known callers or recipients.

- Use [S19A](../SOURCES.md#s19a-retagged-deployment). Form the offline
  reference log from full positive trains with at least four clicks,
  equal count and every gap within 2 ms. Require unique matches both
  ways within each same-date tag pair. Use only alphabetically earlier
  tag A to later B. Report all shared views and missing links. This
  conditions on previously supplied correspondences, not a live matcher.
- Use the latest link ending at least 1 s before the query on A and
  the latest earlier one starting at least 10 s before that link.
  Both starts within 90 s of query on A. Require the older link to
  finish before the newer one starts on both clocks and their offsets
  to agree within 100 ms. Never screen on the target lag. Check actual
  prior completion on B after scoring. No roles or target gaps as inputs.
- Predict B minus A offset by extrapolating the linear trend of those
  two links versus holding the latest offset. Motion or clock drift
  could favor trend, while path changes or copied marks favor holding.
  Use a symmetric window for each method with the smallest half-width
  covering 90% of absolute errors on dates through March 2015, equal
  date weights. Freeze before scoring later dates. Report median of all
  prior eligible offsets in 90 s as a control. Try the opposite trend.
- Score width plus 20 times distance outside (zero inside), in ms.
  Average within date then equally over dates. Require at least 30 early
  and 20 later targets with two dates each, else inconclusive. Require
  ≥90% later date-balanced coverage and ≥10% score reduction vs holding,
  lower score than both controls and an advantage over holding after
  dropping each later date. Retire a miss. Report every miss, date
  effects, influence of removing each early date before recalibration,
  and a check excluding links credited to both wearers from the log.
  Check independently. No inference about hearing, identity or range.
