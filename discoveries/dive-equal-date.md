# W02 sensitivity: equal weight for each recording date

**Exploratory derived-data sensitivity, not a new listener result.** This reuses
the 45 derived events in [dive-events.csv](../experiments/dive-events.csv), whose
published outcomes were already viewed before the [frozen
plan](../experiments/dive-equal-date-plan.md) was committed in
`3152f1c48f2f41b02fbcf79d3a232c0412ff09ae`. It adds no encounter or biological
replication. [PR #802](https://github.com/DenisSergeevitch/whales2human/pull/802)
is the submission.

## Question and method

Does the W02 fast five-click forecast retain an advantage over the exact
within-tag exchange null when each recording date has equal weight? At click
five, `away` means no sustained visit to the top 10 m for at least 20 minutes.
The sound forecast is `fast == away`; earlier descent (`descending == away`) is
reported separately. The caller is a provisional tag wearer, not a demonstrated
listener.

Within each tag, fast labels are exchanged while preserving the numbers of fast
and away events. All events of one tag remain in the same null group, even if a
tag spans dates. For each date, the observed correct count minus the exact
exchange expectation is divided by that date's event count; the seven date
gains are then averaged equally. The movement forecast is scored on the same
opportunities.

| Date | Events | Sound correct | Exact null expected | Gain/event | Movement correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 2 | 2 | 0 | 2 |
| 2014-04-24 | 3 | 3 | 5/3 | 4/9 | 3 |
| 2014-04-29 | 2 | 2 | 2 | 0 | 2 |
| 2015-03-02 | 9 | 7 | 41/9 | 22/81 | 8 |
| 2015-03-19 | 7 | 7 | 11/3 | 10/21 | 7 |
| 2015-03-26 | 10 | 10 | 29/5 | 21/50 | 10 |
| 2015-03-31 | 12 | 11 | 59/9 | 10/27 | 11 |

The equal-date averages below are **not pooled event counts**. The published
pooled baseline remains 42/45 sound hits and 43/45 movement hits.

- Equal-date observed sound rate: **241/252 = 0.956349**.
- Exact within-tag expected rate: **267161/396900 = 0.673119**.
- Sound gain: **56207/198450 = +0.283230 per event**.
- Equal-date movement rate: **35/36 = 0.972222**; sound minus movement:
  **−1/63 = −0.015873 per event**.

Leaving out one date at a time leaves the sound gain positive, from
**+0.251070** (omit 2015-03-19) to **+0.330435** (omit either zero-gain 2014
date). The largest date contribution is **2015-03-19**: gain/event **10/21**, and
contribution to the seven-date mean **10/147 = +0.068027**.

Whole-date sign flips give **4 favorable of 128 raw arrangements**, reducing to
**1/32**; the two zero-gain dates are included in that enumeration. Restricting
to the five nonzero dates gives **1 favorable of 32 raw arrangements**, also
**1/32**, but its observed mean gain is **56207/141750 = 0.396522**, a different
target. These are descriptive sign-flip counts, not independent replication or
a formal p-value.

## Claim limit and next test

The positive sound-versus-null contrast survives equal date weighting and every
date deletion, but earlier descent is slightly better on the same equal-date
scale. This reanalysis does not change W02's published caller association,
resolve T01, or move the progress bar. The next decisive evidence is independent
encounters with identified callers and recipients, adequate follow-up, and the
listener's own prior behavior.

## Reproduce

From the repository root, with Python 3.11+ and only the standard library:

```sh
python3 -I experiments/dive_equal_date.py
python3 -IB experiments/test_dive_equal_date.py
python3 -I experiments/dive_equal_date_check.py
```

The independent checker does not import `dive_equal_date.py`; it directly
enumerates fast-label placements and checks the exact aggregate, every per-date
gain, the leave-one-out range, and the published baseline counts. Input SHA-256
is `12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429`; the frozen
plan SHA-256 is `d233a2873e6bc1ef89a77f029c15702978085233ef15d3e0ff0bc5a9c4e575ef`.

Original replay and source terms remain in [Dive forecasts](../experiments/README.md#dive-forecasts)
and the [source ledger](../SOURCES.md): [S01, Sharma et al. (2024)](../SOURCES.md#s01-dominica-dialogues)
and [S06, Jacobs et al. (2024), Mendeley Data version 2, CC BY 4.0](../SOURCES.md#s06-depth-and-posture).
Only the tracked derived manifest is used here; no raw audio, annotations, or
sensor traces are redistributed.
