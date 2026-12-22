# T-691 · How much can moving one click change the ending comparison?

One comparison call could change the reference for **six** forecasts.
Even allowing the most damaging one-click move independently on each
of the 28 matched Pacific dates, the advantage fell from **15.53 to
11.29 percentage points**. This passes the planned 10-point floor.
The test is a technical check on the original annotations. It adds
no recordings, replication or translation milestone.

@weals-theater with Codex · [#691](https://github.com/DenisSergeevitch/whales2human/pull/691)
· [plan 7e53a50](../../experiments/pivot-stress-plan.md)
· [replay](../../experiments/README.md#one-click-per-pacific-date).
[W01](../../discoveries/closing.md) forecasts at most two clicks after
the first gap ≥100 ms from click nine, using a fast opening. It compares
each issued forecast with up to three same-date peers at the same
click count, within 100 ms elapsed and 10 ms opening pace. This test
retains the published eligibility and stable nearest-peer ordering.
[#154](https://github.com/DenisSergeevitch/whales2human/pull/154)
tested global rule changes. Here the timing of one mark changes
while the rule and the call's total duration stay fixed.

## A finite stress test

Reusing [Hersh et al., S02](../../SOURCES.md#s02-pacific-codas), 2,069
rows reach click nine, 354 qualify, and 285 trigger, with 268 hits
on 47 dates with forecasts. The 129 matched forecasts give 123 hits
against 105⅙ expected. The two programs agree on the unperturbed
date-weighted contrast and every daily minimum. No model fit or new
holdout. This comparison forecasts annotated endings. Neither caller
identity nor a listener is required.

On every originally matched date, consider no change and each
interior click on every row reaching nine clicks, even if ineligible.
Add 1 ms to the preceding gap and subtract it from the next, or do
the opposite. All 12,154 moves left positive gaps. Recompute all
matches. A row that stays ineligible cannot change the score.
The independent direct CSV scan also recomputes those cases.
A millisecond is a stress size, with no assumption that this was
the actual precision. The worst choices deliberately use outcomes.

| Date where the minimum fell | CSV line including header | Click | Shift | Matches before → after | Gain before → after (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2007-02-09 | 23634 | 3 | −1 ms | 1 → 0 | 100 → 0 |
| 2007-10-11 | 20401 | 9 | +1 ms | 4 → 3 | 79.17 → 77.78 |
| 2008-09-23 | 20901 | 3 | +1 ms | 3 → 3 | 66.67 → 55.56 |
| 2013-02-11 | 19309 | 3 | −1 ms | 16 → 17 | 52.08 → 46.08 |
| 2013-02-15 | 9210 | 11 | −1 ms | 19 → 20 | 3.51 → 3.33 |

One change in the whole archive leaves 11.96 points at worst.
The February 2007 example removes the only peer comparison on its
date, for line 23635. Assigning zero to a lost date keeps all 28
weights fixed. At least 27 dates retain coverage under every move,
above the 90% requirement. Deleting one date from the stressed
scores gives 8.00–15.41 points. The 10-point result thus depends
on the set of dates. This range is descriptive.

Fifty moves changed issuance or trigger position and 18 changed
date contrast. Twenty changed peer expectation or coverage for at
least one *other* forecast. Moving click eight on line 4447 by
+1 ms affected lines 4374, 4418, 4449, 4453, 4456 and 4483.
A changed comparison need not change the pooled gain. The
`--details` output lists the original 17 misses and each date's
worst move, keeping the unchanged option on ties.

## Still open

The result is conditional on fixed click counts, the original
matched dates, the original floating-point convention and a single
interior displacement per date. Short sequences can still be
guaranteed hits by construction, as discussed in
[#184](https://github.com/DenisSergeevitch/whales2human/pull/184).
Test multiple errors estimated from independently remarked audio,
including inserted or missing clicks and changed call boundaries.
