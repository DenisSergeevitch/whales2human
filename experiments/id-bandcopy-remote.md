# The other array cannot check false assignments on the fixed galleries

The opposite three receivers yielded **zero complete clear triples for 116 outside queries**. The deep receiver C yielded nine over two evenings. Neither reached the [planned](id-bandcopy-remote-plan.md) support requirement of 50 present and 50 outside queries across at least three evenings each. We stopped before computing any new assignments.

[Rule 15](who-clicks/plan.md) and [#2933](https://github.com/DenisSergeevitch/whales2human/pull/2933) use a distant reading of the same train against local references. The later panel in [#3123](https://github.com/DenisSergeevitch/whales2human/pull/3123) uses pooled features. Here the [294 later queries](id-bandcopy-next.md) retain their original reference rows and labels. For bearings from triangle A read only voiceB, and conversely. Check voiceC separately. No switching, substitution or relaxation.

| Remote view | Label | Queries | All three finite | Both references clear | All three clear | Supported |
|---|---|---:|---:|---:|---:|---:|
| Opposite | Present | 114 | 20 | 10 | 8 | 8 |
| Opposite | Outside | 116 | 15 | 3 | 0 | 0 |
| Opposite | Unresolved | 64 | 9 | 6 | 2 | 2 |
| C | Present | 114 | 24 | 8 | 5 | 5 |
| C | Outside | 116 | 16 | 14 | 9 | 9 |
| C | Unresolved | 64 | 9 | 6 | 3 | 3 |

Counts are query opportunities. The finite-triple and clear-reference columns are separate diagnostics. Clear requires spacing above 5.750 ms and quality at least 2. Every clear triple also met the 0.100 ms reference separation. The opposite view supported ten queries in nine galleries with no gallery containing both labels. C supported 17 queries in twelve galleries, two containing both labels.

[WhaleSonic S09 v1.0](../SOURCES.md#s09-whalesonic), Rychen et al., ETH Zurich, CC BY 4.0, via [T-2686](who-clicks/README.md). [Train extraction](who-clicks/voices.py) uses the local anchor to find remote matches. Pooled readability already influenced selection. Even the separate-channel estimates cannot establish independently detected sources.

[Coverage by evening](id-bandcopy-remote-coverage.csv) · [Per-query support](id-bandcopy-remote-queries.csv) · [Code](id_bandcopy_remote.py). Run `python3 -IB experiments/id_bandcopy_remote.py`. A separate floating-point check reproduced all 588 support flags.
