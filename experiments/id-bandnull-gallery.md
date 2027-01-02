# No matched direction shares an outside query's two references

Of twelve outside cases in [#3094](https://github.com/DenisSergeevitch/whales2human/pull/3094), eleven have all three measurements. **None of their eleven ordered reference pairs occurs among the 101 stay or switch queries**, even before quality screening. Only one matched query shares even one reference. Query 1356 used (1355, 1354), then 1357 used (1356, 1355). These are catalogue row numbers.

This follows partly from the [history rule](https://github.com/DenisSergeevitch/whales2human/pull/3094). Once the outside run ends, it is newer than both its references. Whenever either is still in the 60-second history, this run also qualifies or a still newer run takes first place. The original pair cannot persist. No earlier or concurrent matched query used it either.

| Complete queries in the same four fields | Queries | Reference pairs passing quality | Queries passing quality | All three pass |
|---|---:|---:|---:|---:|
| Outside | 11 | 1 | 6 | 0 |
| Stay or switch | 85 | 37 | 71 | 32 |

Counts weight queries. The 85 matched queries reuse one pair. The sole outside pair above the 1.2 quality floor belongs to query 1356, which fails individually. These unmatched differences cannot separate reference quality from query quality, selective measurement or recording conditions. No comparison of unfamiliar-direction rejection is supported.

[Plan](id-bandnull-gallery-plan.md) · [Pairs](id-bandnull-gallery-pairs.csv) · [Field counts](id-bandnull-gallery-quality.csv) · [Code](id_bandnull_gallery.py). Run `python3 -IB experiments/id_bandnull_gallery.py`. Uses only derived NOAA HICEAS tables from #2686 and #3094.
