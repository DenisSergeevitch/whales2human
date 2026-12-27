# Do false BLE lag calls compete for the same receiver time?

Post hoc audit of [#1631](id-lagtag.md), where the pooled rule made
216 correct, four wrong represented and 24 outsider calls. There were
33 masked calls. #2324 and its weakambiguity check examined shared
times on a different 15 s grid. Here test rejection on the original
20 s grid with multiple linked seeds, without waveforms or spectral
vetoes. No late track grouping enters selection.

## Freeze support and competition

Use transfer windows from [the saved marks](id-lagtag-windows.jsonl)
at 16 kHz. Require exact replay of all totals above. Merge identical B
samples in each window across tracks. Candidate B gates cannot overlap
between windows because query times are restricted to 12.02–16 s
and delays to ±2 s. Require a unique seed with at least one mark at
absolute residual ≤160 samples. For each such call select its nearest
event. Count an exact tie separately and use earlier B only to tabulate
conflicts. Measure shared nearest B among calls, then competition by
any other A query within 160 under any available seed, even if it
would not be called. Show rates by correctness class and date.

Repeat masked evaluation by removing each represented query's true
seed across its whole window for the matching trial. Only its own
masked outcome enters the masked count. Never use truth to suppress
specific rival events. Compare masks separately from natural calls.
If fewer than five natural calls have a competitor or they occur on
only one date, stop at coverage.

## Frozen comparison if supported

Require a unique nearest B and reverse uniqueness of the nearest
A query for that B over all predicted times (minimum residual per
query, strict winner). Abstain on ties. Compare to the original and
to equal volume among original calls within date by (a) smallest
residual, (b) largest gap between best and next seed's nearest residual
without gate truncation and (c) random retention expectation. Use
fractional weights on boundary ties. Rank the natural calls together
without knowing membership. Separately compare the masked calls at
their own date budget, all errors by construction. Report all retained
and lost hits, wrong represented, outsider and masked calls by date,
file and omission. Require a gain in correct counts over both ranked
controls under all date omissions for a robust advantage. These
offline results compare automatic local tracks and depend on shared
recordings. No evidence of source identity or independent validation.
