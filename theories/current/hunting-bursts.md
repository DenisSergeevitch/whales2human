# In the first Pacific test 18 of 27 top hunting detections fall in one piece of sound

T-5971 · [#5971](https://github.com/DenisSergeevitch/whales2human/pull/5971) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/d9d0ae3fcddc094ebf0acd6dc58e9d3a516bc1f5/experiments/hunting-bursts/plan.md) · [Analysis](../../experiments/hunting-bursts/analysis.py) · [Output](../../experiments/hunting-bursts/result.txt) · Related [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722), [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)

## At a fixed candidate budget do hunting detections cluster in fewer pieces than exposure alone predicts?

**The full finder yields 56, 162, 77 and 69 same-piece pairs among its highest scoring hunting detections, against 7.16 to 8.55 expected under uniform exposure.**

[#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) · [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)

[The catalogue](../../discoveries/coda-catalogue.md) measures finds per hour. If a reviewer works one piece at a time, that rate misses how often many detections arrive together. We counted how many pairs of selected detections share a piece after removing overlapping windows. The baseline assigns the same number of detections independently in proportion to retained seconds.

| Round and sea | Pieces retained | Budget | Occupied vs expected | Full finder pairs vs expected | Click-only pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 Gulf | 58/60 | 32 | 12 vs 24.75 | 56 vs 8.55 | 52 |
| 1 Pacific | 49/58 | 27 | 5 vs 20.92 | 162 vs 7.16 | 43 |
| 2 Gulf | 55/60 | 30 | 8 vs 23.28 | 77 vs 7.91 | 68 |
| 2 Pacific | 56/59 | 31 | 10 vs 23.97 | 69 vs 8.30 | 128 |

The budget selects the highest listed scores at ten per hour, rounded down separately in each sea and round. No tie crosses the cutoff. Of 477 pieces, 237 are labeled hunting controls. Earliest-finish selection leaves 218. A single round-one Pacific piece (1-150) accounts for 153 of the 162 pairs, yet removing its whole recording date and resetting the budget still leaves an excess. In the second Pacific round the click-only method clusters more than the full one. There is no consistent ordering of methods across panels.

The direction survives every date omission, with 36, 21, 30 and 21 supported dates respectively. The [earlier transfer check](https://github.com/DenisSergeevitch/whales2human/pull/5791) concerns fixed thresholds. Here we fix a budget, avoiding a claim that thresholds travel or that the two rounds are independent.

## Scope and next test

Candidate scores are truncated in the source and hunting controls can contain real calls. These are review loads, not biological false-positive probabilities. Retain all proposals on independent continuous recordings and report alarms per recording, affected minutes and independently verified events.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) via @Tenischev #5722, grouping the top hunting finds by nonoverlapping sound piece. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/hunting-bursts/analysis.py | diff -u experiments/hunting-bursts/result.txt -
```

Expect no differences. The [plan](../../experiments/hunting-bursts/plan.md) pins inputs and rules. The [program](../../experiments/hunting-bursts/analysis.py) checks file digests before counting. Explicit pairs and grouped counts agree. The smallest excess after any date omission remains 27.23 pairs across all four panels. See the [complete output](../../experiments/hunting-bursts/result.txt).
