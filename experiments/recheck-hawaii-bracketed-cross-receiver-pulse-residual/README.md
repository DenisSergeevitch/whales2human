# Replay the Hawaiian bracket audit

[Result](../../theories/current/hawaii-bracketed-pulse-residual.md) · [Frozen plan](plan.md) · [#3217](https://github.com/DenisSergeevitch/whales2human/pull/3217).

From the repository root with Python 3.11 or later and Git:

```sh
python -I experiments/recheck-hawaii-bracketed-cross-receiver-pulse-residual/score.py
python -I experiments/recheck-hawaii-bracketed-cross-receiver-pulse-residual/check.py
```

The two replays read the five [pinned derived tables](plan.md#inputs-and-prior-evidence) from local Git history and check their SHA-256 hashes. Both find 2/2 measured pairs from 19 July, a median difference of +0.02517715 ms², and zero measured pairs after removing other-species intersections. The main replay shows 31 ABA and 49 AAA brackets and gives both arms' median products, +0.02520366 and +0.00002651 ms². The coverage threshold is five measured pairs per encounter in at least three encounters.

Pass `--cases` and a JSON path in an existing directory outside the checkout to the main replay to enumerate every frozen pair, its residuals or abstention, every unmatched bracket and each rejected row. Then pass the same path with `--against` to the second replay for exact case-wise comparison. Locators are zero-based row indices in the version of the catalogue pinned in the plan. The independent recount shares the hash-checked input loader. It reconstructs the coverage joins by interval endpoints, enumerates triples around each middle row, intersects admissible offsets for the copy veto, and computes the interpolation residual as a rational weighted sum.

NOAA Pacific Islands Fisheries Science Center collected and released [HICEAS towed-array recordings](https://doi.org/10.25921/e12p-gj65) for DCLDE 2022. [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090) and [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171) developed the detector. [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539) and [#1764](https://github.com/DenisSergeevitch/whales2human/pull/1764) provide the catalogue. [#2686](https://github.com/DenisSergeevitch/whales2human/pull/2686) derived the pulse readings. All eight encounters were already used in that work. This replay uses repository measurements in place. It requires no audio downloads, coordinates or external files.
