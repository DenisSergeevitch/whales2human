# Do unclassified five-click rhythms form recurring families across dates?

2026-12-21 · @weals-theater with OpenAI Codex · exploratory

Use the historical keys 1–4930 in
[S82R](../SOURCES.md#s82r-recording-identifiers). Treat ELKI2name
ending in NOISE (case insensitive) as a classification outcome.
This has no assumed relation to URN, sound quality or exposure.
Use labelled five-click trains with four positive intervals. Start
with a gallery through 2009 and evaluate all dates from 2010. Keep
every recording of a date together. No model fitting.

At completion of each later rejected train find the closest earlier
gallery row by Euclidean distance between gap vectors divided by
their own sum. Restrict to gallery spans within ±10% of query span.
Match a rival by nearest total span alone from the same pool.
Break ties by key. Predict a ≥10 point advantage in fraction of
rejected neighbours for normalized gaps, with equal target date
weights and positive advantage after dropping each target date.

As a rival, randomize gallery labels within date and 100 ms span
bins. Require one-sided p ≤.05 in 1,999 shuffles with seed 817.
Also check removing each gallery year and excluding the target's
own social unit. Report reuse of favourite neighbours. Require
≥25 matched rejected targets from ≥4 dates else inconclusive.
Failure retires this transfer prediction. Repeated rejection could
reflect common decision boundaries or timing artefacts even if real.

Reused recordings and inspected field names and label vocabularies. No
new encounter or biological replication. Report date influence, individual
exceptions and a separate computation. Tag and role labels alone cannot
identify a speaker or a recipient. No hearing or behavior inference.
