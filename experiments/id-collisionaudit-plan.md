# Does cepstral agreement reduce wrong recording links?

Exploratory on [#2227](https://github.com/DenisSergeevitch/whales2human/pull/2227)
with its known linkage outcomes. @rskvazh's #2222 checked cepstral
estimates for day summaries. Here test whether two rankings of the
same references nominate the same recording. The estimates share
selected clicks and a cepstral score. The joint curve adds half the
envelope autocorrelation score and rescales. This is a perturbation
of one measurement, never independent confirmation.

## Support before scoring

Freeze all 107 late queries and 826 candidate comparisons in #2227,
with 71 eligible partners, 36 naturally missing and three empty pools.
Both interval columns exist for every query and reference. They agree
exactly on 93 queries and 734 candidate comparisons. Only 89 queries
and 744 comparisons on the reference side reach the upstream 4.5
cepstral score cutoff. Substantial dependence limits discrimination.

## Rules and checks

Replay #2227 excluding DEV, respecting independent per-side joint
eligibility, chronology, site, season and AMAR. Primary gate keeps
the unique nearest within 0.25 ms only if the cepstral-only unique
nearest in the identical pool within 0.25 ms is the same candidate.
Never resolve ties using the other view. Missing measurements entail
abstention. Secondary analysis applies the same agreement requirement
to singleton-in-radius rules. Separately require cepstral scores >=4.5
on the selected query and reference as a veto, without changing pools.
No new cutoffs. Repeat excluding BLIND_PEEKED and rebuilding pools.

Within each instrument, site and season match each gate volume to
the smallest corresponding single-view distances among that view's
issued calls, and uniform retention of joint calls. Split boundary
ties proportionally. Show correct links, wrong when available, issued
missing, abstentions, eligible partner and missing denominators,
alternate nominations, ties and veto causes. Report all, galleries
with three or more references, each site and season and their omissions.
Rematch within subsets. Ask whether primary agreement reduces missing
issues without fewer hits or extra present errors against both single
views overall and after each site or season omission. No biological
attribution, tuning or independence claim on reused deployments.

## Post-score review correction

The [review](https://github.com/DenisSergeevitch/whales2human/pull/2237#pullrequestreview-6488459599)
already reports an approximate 0 to 9 range. Keep all original scores
and pools. Distinguish filtering the 90 joint calls from comparing
different ways to keep 62. Verify the input digests at merged main
and replay the existing arithmetic. No new audio check.

For the primary nondev nearest panel resample complete station-day
queries with replacement within each (site, season, AMAR), retaining
each stratum's original size. Use 20,000 draws from Python's
random.Random(2237), sorted strata, original row order and randrange
per draw. Preserve each query's original pool, partner status and
paired nominations. Within each draw rematch both distance budgets
to the resampled agreement count per stratum with fractional boundary
ties. Also recompute expected missing links under uniform retention
of joint calls in each stratum. Report observed agreement minus each
control in missing links and the nearest-rank 2.5% and 97.5%
percentiles of those count contrasts. Verify original site and season
omissions for both distance comparisons. This is a descriptive check
conditional on shared pools and instruments, with no independent
sampling of deployments or validation of interval extraction.
