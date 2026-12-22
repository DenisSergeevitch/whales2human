# Does an opening travel better with the clan or the place?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Given catalogue area, year and clan before inspecting an opening,
predict the distribution of its first three changes in spacing. I
expect earlier codas from this clan elsewhere to beat earlier codas
of other clans locally. Local conditions and archive protocols could
instead favor place. Clan assignment can already encode repertoire.
This is a retrospective catalogue comparison with no independently
assigned caller, listener, acoustic exposure or behavioral target.

Use [Hersh et al. S02 v2](https://osf.io/download/9hwmj/?version=2),
SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
These are reused dates. [#659](https://github.com/DenisSergeevitch/whales2human/pull/659)
matched years within type and count. Here the rivals have disjoint
histories and no type or final length is supplied. [#623](https://github.com/DenisSergeevitch/whales2human/pull/623)
tested a single gap. Feasibility work found 20 possible target groups
with 7,347 keys over 59 dates before scoring.

Check complete dates, unique (date, grpvar, coda_number), known clan
and area, and four positive intervals within the declared click count.
Code three successive ratios in decimal as <0.90, 0.90 through 1.10
inclusive or >1.10. Keep area × clan × year cells of ≥20 calls.
For each target cell pool all qualifying strictly earlier years by
each rule. Exclude targets lacking either pool. Draw equal libraries
of min(200, smaller pool size) without replacement 200 times per cell.
For each library use (count+0.5)/(size+13.5) over 27 shapes. Average
negative log2 probability over draws, then calls within date, then
dates equally. Include a same-size pooled earlier-history benchmark.
Evaluate again excluding GAL target cells while preserving history.

Give date-wise scores, example misses, each target-date omission,
95% intervals resampling target dates 10,000 times conditional on
the libraries and an area breakdown. On area-years with multiple
eligible target clans, permute labels between whole target cells
999 times with all histories fixed. Report support and the upper
tail for the place-minus-clan loss difference. Recheck primary
scores independently. Dates can recur as donors for later years.

Require ≥8 target dates in each panel. With support, no gain over
place in either panel retires this rule. To advance require ≥0.02
bits per coda against place and positive gains on each date omission,
at the lower bootstrap limit and against pooling in both panels.
Also require ≥3 swappable area-years and tail ≤0.05 in the full
sample's permutation check. Otherwise inconclusive. A new population
and independent clan assignments are needed for biological inference.
