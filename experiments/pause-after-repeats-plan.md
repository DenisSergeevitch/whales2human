# H1 · Does a long pause after three repetitions improve the opening forecast?

@kolascoco · Exploratory audit · [Related work #1159](https://github.com/DenisSergeevitch/whales2human/pull/1159)

At the next focal first click following four calls, predict the log first interval. Three consecutive equal strict rank orders of the first four gaps define a run. Ties or short calls leave ranks unavailable. Compare the completed pause with the median of the previous three. Long means at least 1.5 times that median. Compare a model with timing history, previous shape, pause and run terms to one with an extra long-pause × run term in log spread. Require broader spread, positive date-mean gain in bits per start and stable direction on deleting each date. Compare same-wearer ordinary pauses (0.8–1.25) within 10% elapsed time on at least three dates before separating relative and absolute delay. Elapsed time and prior variability could explain both.

Use uninterrupted focal annotation streams. Never skip invalid calls or bridge recording boundaries. No recipient is assigned. The opening is the first inter-click interval. The pause runs from the previous final click to the next start for that role.

## What has already been seen

This is a publication plan for an existing result. All six H outcomes were seen before this commit. The original local plan has SHA-256 `d87a2df79f7faf90eb28bd192755c4b511480c75a08653d2e44dae3faab429ca`. H1 was primary. H2–H6 were secondary. Keep the original settings, including failures. No fresh test set or threshold search.

Reuse S82R, S01 from the [source ledger](../SOURCES.md). The same encounters can appear on several tags, in reannotations and in previous contributions. Keep every view on a date together. The available dates are 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31, 2015-04-01, 2015-04-07, 2015-04-10, 2016-04-24 and 2016-05-13. Report eligible dates separately. These include [spent recordings](README.md#which-recordings-count).

Average within date, then equally across eligible dates. Where fitting is needed, hold out a whole date and train on the rest. Show pooled results, date variation and the influence of the largest date. Check the key count or score independently. A mismatch blocks that claim. Annotation gaps cannot establish silence. This test cannot establish a message, a recipient or a causal response.
