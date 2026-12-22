# Can the same acoustic departure predict both outcomes?

**Status on 22 December 2026.** The companion-motion comparison was not run as part of T-487. We could not locate a citable analysis, the list of 226 paired opportunities or the companion model needed for this replay. We withdraw the earlier assertion that this analysis failed. The [original plan](https://github.com/yes-i-like-pina-coladas/whales2human/blob/3e168d3614f9f107c3ba11fe9feaacd9ca97e649/experiments/individual-bridge.md) records the proposal. [T-244](../theories/failed/vowel-move.md) tested vowel categories on a different set of 206 cases and cannot establish the result here.

## Next-role comparison completed

We checked both simple forecasts from the [published counts](individual-check/dates.csv). In each early fold, pool the other six development dates to estimate the fraction of different-role starts. For later tests use all seven development dates (90/303). Compute the Brier score within each test date, then average the dates equally.

| Test period | Always 50% | Training fraction | Fitted baseline | Plus acoustic departure |
|---|---:|---:|---:|---:|
| Development | .250000 | .181634 | .141195 | .143410 |
| Later | .250000 | .307909 | .308090 | .304744 |

Run `python3 -I experiments/individual-check/benchmarks.py` from the repository root. The [next-role verdict](../theories/failed/individual-sound.md) is unchanged.

## Proposed motion test

The proposal was to join those paired opportunities to the acoustic profiles by coda ID and tag, including calls with no role outcome. Use the same centered spectral departure from five neighbors with a 10 s history gap. Add it separately to the companion's motion and spectrum model and to a forecast continuing the last movement. Compare 10 s depth displacement mean squared error on each held-out date and the equal-date mean. Repeat for unique nonwearer timing matches. Fewer than three dates would be insufficient coverage. There is no estimate of companion behavior or hearing from this proposal.
