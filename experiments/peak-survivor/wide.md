# Does the same train retain a mark across receivers?

Of 230 local events, 77 had at least one close and one wide receiver each representing exactly one train. These gave 95 of 344 possible receiver comparisons across 58 train pairs. Both receivers retained the same train in **63/95**. Giving each event equal weight yields 62.3% agreement. Giving each evening equal weight after averaging events yields **47.3%**.

| Receiver comparison | Eligible / possible | Events | Same train | Evening mean | Omit one evening |
|---|---:|---:|---:|---:|---:|
| Close and wide, all | 95/344 | 77 | 63 | 47.3% | 40.8–63.0% |
| Same predicted order | 57/219 | 46 | 39 | 58.9% | 45.2–78.5% |
| Reversed order | 38/125 | 33 | 24 | 55.9% | 43.2–65.6% |
| Two close | 34/43 | 32 | 27 | 76.0% | 73.3–80.6% |
| Two wide | 10/77 | 8 | 10 | 100% | 100% |

Both close versus wide order strata cleared the [planned](wide-plan.md) half-agreement threshold on four and three evenings respectively. Neither stayed above half under all omissions. The combined evening mean can fall below both because strata weight events and evenings differently. The four evenings had 23, 44, 9 and 1 eligible events with agreement of 56.5%, 65.9%, 66.7% and 0%. The last had no reversal. An event can contribute to both strata.

When projected order reversed, retaining the same train required one receiver to retain the earlier train and one the later. The other 14 comparisons retained the earlier train twice in ten cases and the later twice in four. Visibility, shared marks and projection quality can drive these patterns. Half is a descriptive benchmark. The exported lists do not establish which train was really present or a caller identity.

[Counts](wide.csv) · [Code](wide.py) · [WhaleSonic inputs and credits](../peak-restarts/plan.md). Run `python3 -IB experiments/peak-survivor/wide.py`. The replay checks the 230 events, 270 close and 301 wide windows and verifies agreement against relative order choices.
