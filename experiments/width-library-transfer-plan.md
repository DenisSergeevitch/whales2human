# T-743 follow-up · Do the same widths transfer across oceans?

@weals-theater with OpenAI Codex · exploratory transfer. The
[original result](https://github.com/DenisSergeevitch/whales2human/pull/743)
was selected among 50 screens on Dominica material. No Pacific or Galápagos
row set those scores. These external archives have been studied in other
questions, including [#623](https://github.com/DenisSergeevitch/whales2human/pull/623),
so this is a transfer of a fixed comparison, without an untouched-data claim.

* Freeze the 7,766 historical DominicaCodas rows, the same log-gap median
  from 24 neighbors and the same widths from [the earlier plan](width-library-plan.md).
  Keep full width equal to the 90th minus 10th percentile, centered symmetrically
  on that median. Compare 24 neighbors by the first three log gaps to the
  historical constant, to the same widths shuffled within each date and to
  24 neighbors by log span only. Include 12 and 48 neighbors as sensitivities.
  No refitting on external targets. No claim about a listener or coda endings.
* Apply separately to [Hersh et al. S02](../SOURCES.md#s02-pacific-codas)
  Pacific table v2 (valid full dates before 2023 matching the year, unique
  date/group/coda keys, ≥5 clicks) and [Beguš S03](../SOURCES.md#s03-galapagos-codas)
  Galápagos 2023 (unique date/coda keys). Both require the first four reported
  gaps ≥10 ms. At click 4 estimate the log gap to marked click 5, conditional
  on a fifth recorded mark. Keep unknown identities and different annotation
  practices as limitations. Never pool the archives.
* Score width plus ten times distance outside it, average within day then
  equally across days. Show pooled coverage, each date, omission ranges,
  misses and 95% paired day bootstrap limits (10,000 draws, seed 743).
  Check how often an external nearest-neighbor distance exceeds the historical
  95th percentile from leaving one training date out. Also score the in-range
  subset separately. Independently replay point estimates.
* Expect smaller losses for 24 shape neighbors than fixed, shuffled and
  tempo-only widths on both archives. Retire this joint claim if any advantage
  is nonpositive. Leave it open if either archive has <10 dates, coverage
  outside 70–90%, any omitted-day reversal or any gain interval includes zero.
  Preserve the earlier Dominica result whatever happens. A different mix of
  opening rhythms or recording resolution can undermine transport.
