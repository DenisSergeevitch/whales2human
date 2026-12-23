# Can clan transfer survive a new target area without local history?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [first test](donorpairs-plan.md) and its [type exclusion](../theories/current/donorpairs.md)
were already scored. With the target coda type removed, a same-clan
library beat other clans by .809 bits on 44 dates. This question
was selected after screening 50 ideas. We now ask about a different
set of target dates, allowing areas without local reference calls.

No second compatible catalogue has been established. The supplied
[S03 table](../SOURCES.md#s03-galapagos-codas) lacks clan_name and
coda_type. In [S01](../SOURCES.md#s01-dominica-dialogues) Dominica is
a single region. Published regional aggregates cannot reconstruct
individual opening intervals. We will reuse [Hersh et al. S02 v2](../SOURCES.md#s02-pacific-codas),
SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Dates can have supplied historical data to other projects, including
pooled comparisons in #680. This is a within-archive challenge,
without a new population or independent clan assignment.

Rebuild the original area × year × clan cells with ≥20 calls from
unique (date, grpvar, coda_number) and positive first four intervals
within the declared count. Exclude as targets all 59 dates scored
in [#680](https://github.com/DenisSergeevitch/whales2human/pull/680)
and all dates of the earlier matched donors used for #690. Keep
only cells with ≥20 remaining calls of known type. Drop #680's
requirement for earlier **local** other-clan history. The #690
outside-area comparison itself does not require that pool. Prior
support checks counted at most 1,571 typed rows across 43 possible
dates before the size floor and type-specific matching. No new
forecast was scored.

Use only #690's original donor area-years. For each target exclude
unknown types and the target type from all prior outside-region
donors. Recheck ≥20 calls per donor cell. Require a matched donor
area-year with both the target clan and another. Compare equal
libraries as in #690, capped at 200, with half a count per shape,
averaging log2 loss over all subsets, then donor blocks, calls and
dates. Target shapes retain the .90 and 1.10 ratio boundaries.
This is retrospective since type is needed for exclusion. No
individual, recipient, echo or hearing inference is possible.

Require ≥8 dates, ≥2 clans, ≥3 donor blocks. With support retire
transfer on these dates for no gain against other clans. Advance
only with ≥.02 bits gained, a positive 95% lower limit from 10,000
paired date bootstrap samples, better than the union, and positive
gain on every date, donor-block and target-clan omission. Otherwise
leave open. Report exclusions, overlaps, examples and an independent
recount. Preserve previous scores regardless of outcome.
