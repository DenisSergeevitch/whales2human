# H3 · Does a large opening change rescale a whole five-click call?

@kolascoco · Exploratory audit · [Related work #595](https://github.com/DenisSergeevitch/whales2human/pull/595)

Compare adjacent annotated focal calls of exactly five clicks at completion. When the first interval changes by a factor of at least 1.25, test whether total duration and the sum of the other gaps both change by that factor or more in the same direction. Also require identical strict ranks and total variation of gap shares at most 0.05. Count unrankable pairs separately. Compare smaller changes, normalized shapes and 0.1, 1 and 2 ms clocks. Frequent rank or share changes oppose simple scaling. A switch of call form could reshape the opening.

Use uninterrupted focal annotation streams. Never skip invalid calls or bridge recording boundaries. No recipient is assigned. The opening is the first inter-click interval. The pause runs from the previous final click to the next start for that role.

## What has already been seen

This is a publication plan for an existing result. All six H outcomes were seen before this commit. The original local plan has SHA-256 `d87a2df79f7faf90eb28bd192755c4b511480c75a08653d2e44dae3faab429ca`. H1 was primary. H2–H6 were secondary. Keep the original settings, including failures. No fresh test set or threshold search.

Reuse S82R, S01 from the [source ledger](../SOURCES.md). The same encounters can appear on several tags, in reannotations and in previous contributions. Keep every view on a date together. The available dates are 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31, 2015-04-01, 2015-04-07, 2015-04-10, 2016-04-24 and 2016-05-13. Report eligible dates separately. These include [spent recordings](README.md#which-recordings-count).

Average within date, then equally across eligible dates. Where fitting is needed, hold out a whole date and train on the rest. Show pooled results, date variation and the influence of the largest date. Check the key count or score independently. A mismatch blocks that claim. Annotation gaps cannot establish silence. This test cannot establish a message, a recipient or a causal response.
