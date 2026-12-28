# Do shared photo-ID unit labels improve coda-length forecasts within Regular?

2026-12-26 · @SeiOkami with OpenAI Codex · exploratory reuse

[GAL-SST and #686](https://github.com/DenisSergeevitch/whales2human/pull/686) tested whether prior sea-temperature differences improve forecasts of coda-length distances after place, timing and sampling controls. Its later photo-ID join described overlap without testing whether it improves repertoire forecasts. The same nine Regular recording dates in 1987 are our only documented within-clan opportunity with both photo-ID overlap states. [#1699](https://github.com/DenisSergeevitch/whales2human/pull/1699) compared repertoire across sites without the photo-ID join. [#1016](https://github.com/DenisSergeevitch/whales2human/pull/1016) compared social-unit classifiers in Dominica. The open [#1719](https://github.com/DenisSergeevitch/whales2human/pull/1719) compares Pacific tempo by clan and area.

## Opportunity and rival

For a recorded Galápagos day assigned to Regular in 1987, predict the distribution of its coda lengths from a strictly earlier day with at least one shared selected photo-ID unit label. Compare with a strictly earlier day whose selected labels are known and disjoint, at similar age and distance from the target. The rival is that daily samples differ with time, location or recording circumstances and the recorded unit intersection adds no reliable advantage.

The forecast is retrospective. Donor sound summaries must be from earlier calendar dates. The target's catalogue clan, date, survey location and selected photo-ID labels are granted at the comparison point, and its coda histogram remains hidden to donor selection. These date summaries could be available only after same-day observation or later catalogue work. The test therefore concerns predicting a withheld daily acoustic summary, with the target day as the horizon. It does not reconstruct what was known before a particular coda. A photo-ID match is about observed units on a calendar day, and neither proves a caller's identity nor establishes that disjoint lists contain all units present. The clan assignment uses repertoires. The emitting individuals, possible recipients, their actions and their opportunity to hear are unobserved.

## Frozen comparison

1. Use the existing #686 year/clan/date-pair screen and join its pair and social tables by `(year,clan,date_a,date_b)`. Require exactly one row per key in each and equality of key sets. Limit to 1987 Regular (`REG`). The donor is `date_a` and target is `date_b`. Require `date_a < date_b` and the ISO difference to equal `days`. Treat missing photo coverage, unusable or missing labels as unknown. Only `both_photo = both_unit = 1` with `shared_unit` exactly 0 or 1 can supply a donor. Each day used must have exactly one matching summary for its clan. Stop visibly on a missing match, inconsistent flags, duplicate key, invalid distance or malformed histogram.
2. For each target enumerate all pairs of one earlier donor in each overlap state. Keep donor pairs with absolute differences of at most seven calendar days in age and 25 km in published distance from the same target. These calipers bound the imbalances in observed opportunities. Use the lexicographic minimum of absolute age difference, absolute distance difference, sum of ages, shared-donor ISO date and disjoint-donor ISO date. Compare published distance values as written. Reuse of donor days is allowed and counted. Targets without two supported donors abstain. Report an exhaustive target list including dates with no eligible earlier pair or no donor satisfying the calipers.
3. Normalize the nine bins, lengths 2 to 9 and 10 or more, by their sum, checking the sum against the published total for the primary histogram. If `p` is the target distribution and `q` the donor distribution, squared Hellinger error is `0.5 * sum((sqrt(p_i) - sqrt(q_i))**2)`. The primary contrast is the mean of disjoint-minus-shared errors, with equal target weights. Report both mean errors, the paired contrast, each target and donor pair, individual gains, ties and losses. Treat absolute contrasts of at most `1e-12` as zero. The comparator forecasts directly from the disjoint donor using the same bins, metric and target. Matching is based on age and distance imbalances, without fitting or using histogram values.
4. Require at least three targets and two distinct dates in each donor role. Otherwise report a coverage audit. A positive contrast on an eligible panel is a candidate advantage only if every one-day deletion remains eligible and positive. Delete each date in all roles and redo selection from the surviving rows. A nonpositive primary contrast is a miss. An unstable sign or an ineligible deletion leaves robustness unresolved. Tabulate every deletion and its support instead of treating dependent triples as independent trials. Also repeat the fixed comparison without calipers, after excluding photo-pair flags with fewer than three photo-identifications on either date, and using the published unique-vector bins. The latter changes histogram weights only, with the original eligible days retained. Each check changes one choice and has no vote in the primary result. Neither a missed prediction nor a positive contrast settles a population claim.
5. A separate implementation enumerates all opportunities from the original three CSV blobs and independently checks the digest, attrition, chosen donors, per-target errors, aggregate score and deletions. It can compute squared Hellinger as one minus the affinity between normalized profiles. Keep the full opportunity and miss list in the local replay.

## Inputs and prior exposure

Only three published derived tables are needed. Read exact bytes via `git show b03d103cabc09ad190b9404eef9f31bd250adbb5:experiments/galapagos-ocean/<file>` and verify SHA-256 before analysis.

| File relative to source experiment | SHA-256 |
| --- | --- |
| `data/codas.csv` | `503c982ccb7ee25097d26415f39f8c3d7edb9f255d3a73b0a2308d2b3b7d2709` |
| `data/pairs.csv` | `73bab2daf8c91be2c163a2bd0af3593bf69ea2812aeb9fc574978cca6d918774` |
| `context/social_pairs.csv` | `29ed7161e8d2d01a5d934029cb82e8e9b14a3945c0af6037ec75ec1d342e3d01` |

The acoustic source is [S02 Pacific v2](https://github.com/DenisSergeevitch/whales2human/blob/b03d103cabc09ad190b9404eef9f31bd250adbb5/SOURCES.md#s02-pacific-codas), credited to Hersh, Gero, Rendell, Cantor, Weilgart and colleagues and the Pacific field and archive teams. A separate data license was not apparent. The [corrected GAL-PHOTO S1 workbook](https://doi.org/10.1371/journal.pone.0353342.s001) by Whitehead, Clarke and Eguiguren and the contributing field/photo teams is CC BY 4.0. Reuse the published join and summaries with attribution, code and aggregate outputs. Keep raw excerpts and source rows out of this contribution.

The [#686 context documentation](https://github.com/DenisSergeevitch/whales2human/blob/b03d103cabc09ad190b9404eef9f31bd250adbb5/experiments/galapagos-ocean/context/README.md) reports 12 shared and 24 disjoint pair opportunities among the nine Regular dates before chronological and matching restrictions. This coverage and the 1999 unit T example were known before the plan. The 1999 sample is outside the comparison. All scored dates will be reused, with no unseen groups reserved. Observation effort, recorder setup and individual overlap are incompletely represented. A stronger test requires synchronized acoustic and photo-ID evidence, independent clan assignment, and comparable days with identified calling groups.

Replay from the repository root with Python 3.11+ and Git, using the standard library and no network.

```text
python -I experiments/recheck-galapagos-regular-photo-unit/score.py
python -I experiments/recheck-galapagos-regular-photo-unit/check.py
```
