# Does splitting a fixed annotation budget cover more later types?

@weals-theater with OpenAI Codex. Exploratory. Saw header, boundary rows,
label vocabulary and prior studies on S01. No scores yet. [#808](https://github.com/DenisSergeevitch/whales2human/pull/808)
tests history and missing types. Here the target is the value of **allocation**
at constant cost. [#805](https://github.com/DenisSergeevitch/whales2human/pull/805)
suggests clustering within files. Recency could still make a single date better.

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas
keys 1–4930 only. Remove NOISE classes. Within Unit, before each dated sample
with at least one retained coda, take the two most recent strictly earlier
dates each with at least ten retained codas. Otherwise abstain. Compare
ten random codas from the latest qualifying date to five from each without
replacement. Calculate exactly the expected fraction of target codas whose
CodaType is represented. Use the next observed sample at each decision,
not a fixed time horizon. No temporal ordering within date. This is a
catalogue resampling exercise conditioned on archived labels and availability,
not an online classification or a forecast of an identified caller or listener.

Expect at least two percentage points gain, with the equal-date mean positive
after dropping any one unit or calendar year. Average units within target date.
Require 12 target dates and three units, else inconclusive. Print each contrast
and a year-block bootstrap interval for description. Also compare a fair coin
choosing either donor for all ten (same expected exposure to each date), and
ten from their pooled calls. Repeat on five-click codas only, and separately
with 20 calls versus 10+10, reselecting donors. Diagnose whether any gain is
simply more distinct training types. Recount by a separate algorithm.
No new encounter or translation claim. A future test needs blind labels on
unseen recordings with known effort and caller composition.
