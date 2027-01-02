# T-5012 · Which ascents could a gap in the click list have warned of?

[Article](../../theories/failed/quiet-before-ascent.md) · [Public plan](plan.md) · [Earlier decisions](protocol.md) · [Mathematics](method.md) · [Proposed review](review.md)

**The shortest check needs no field files.** A 30 s gap fits 17/55 eligible final climbs. Two of those 17 overlap dives missing from the 119b list. The [return check](#missing-dives-and-returns) leaves 15/53 after excluding those windows. In the full panel, 0/55 show a 30 s gap with both marks in one continuous deep spell. Reaching 28/55 takes at least 296 removals. To keep 28 out of reach despite all other marks being wrong, one can instead verify 203 out of 210 specific clicks. This last check is a proposal, conditional on source and timing. No clips or judgements are provided.

## From counts

Run from the repository root with Python 3.11 or newer.

```sh
python3 -ISB experiments/quiet-before-ascent/verify.py
```

This rebuilds the costs from [block prices](evidence/intervals.jsonl) and checks the [cost curves](evidence/budgets.csv), [12 bands](evidence/bands.csv), [attaining assignment](evidence/attained.csv) and [counts](evidence/counts.json). Expect 17/55, 296, 210 and 27 after seven failures. For local starts expect 61/229, 1,204, 742 and 113. The common-wait precision ceiling is 5/11. This calculation trusts the supplied measurements.

Each JSON line covers one A stream and one panel. In each triangle row j, column i is the cost for the consecutive targets i through j. `erase` buys a single connected span of exclusions. `trust` buys a connected cover at exact times. `margin` does so allowing one second of timing error. `challenge` prices removals from the proposed verified subset with that margin. Null means infeasible. In the CSV k is the number to make possible for removal costs or to rule out for verification costs. Blank cells are infeasible. Row zero represents zero demand.

## Missing dives and returns

The [post-review check](method.md#missing-dives-and-returns-at-depth) follows [@YevgeniyMovsesov’s recount](https://github.com/DenisSergeevitch/whales2human/pull/5012#pullrequestreview-6549949304). It uses the [fault list](../../tools/known-faults.csv) entry `clicks-missing-dives` from @gulldan (#1326), @yesetsissenov (#1632) and @Danikanik (#2438). [The reported intervals](../click-gaps/README.md#what-the-missing-dives-do-to-merged-results) are transcribed in [interruptions.py](interruptions.py). No filled list is used.

In [interruptions.json](evidence/interruptions.json), `streams` gives the target counts, 30 s opportunities and exclusions by A recorder. On sw14_119b, `by_dive` follows the two intervals in chronological order. The `seconds` fields give eligible and qualifying deep seconds before and after the same exclusions. Weight the fraction in each direction by its terminal target count, using retained counts for the second comparison. Expect 15.37 per 55 and 13.50 per 53.

`gaps` counts terminal starts once per condition on the original 55. `witnesses` counts all qualifying intervals, including alternatives for one start. `bracketed` requires two observed marks. `next_deep` checks only the later mark. `same_spell` checks the full sequence at 100 m. Expect 0/55 at 30 s and 17/55 at 10 s. A missing pressure bin precludes confirmed continuity. A measured bin shallower than 100 m establishes a break even if another bin is missing. The two right-censored intervals are separate. Durations ending in `_us` use microseconds.

`retained` lists the joint minimum removals at each demand starting at zero. For final climbs expect 15/53 at no cost, 329 removals for 27 and 362 for 28. For local rises expect 51/219 at no cost and 1,344 removals for 110. The [shift check](method.md#checking-the-reduced-lists) verifies the curves from the original table once the status of the dropped windows is known.

## Audit by date

[The seven rows](evidence/date-loss.csv) show the change suggested by [@vivogf](https://github.com/DenisSergeevitch/whales2human/pull/5012#issuecomment-8190840710). Each date combines both tag directions. With all 55 targets retained, the worst loss of a date leaves 28 protected, up from 26. [The derivation](method.md#one-missing-date) shows why 210 selected marks suffice and are minimal for this fixed-list guarantee. The separate bound after any seven rejected marks still holds. The list for 229 local starts is unchanged.

`targets` counts eligible terminal starts. `available` includes all protectable starts at ±1 s and `six_marks` includes only those needing exactly six checks. `original` and `balanced` count the allocated groups. `remaining` and `possible` are the new totals after losing all confirmations on that row's date. The `challenge` entries in the interval table now refer to the balanced selection. The original table is [preserved at d600ffe4](https://github.com/astandrik/whales2human/blob/d600ffe4e09d75c068170ad20604d845a826498a/experiments/quiet-before-ascent/evidence/intervals.jsonl).

An [optional allocation](method.md#one-date-and-one-more-rejection) costs 223 marks for 37 single covers if a date **and** one more group can fail. The count verifier checks this budget separately. Both listening lists remain as before.

## Inputs

We checked the same three repository tables at [the original local baseline](https://github.com/DenisSergeevitch/whales2human/tree/f5fe308f875b8d762185b6b80a42a785431ef1a3) and [this plan's parent](https://github.com/DenisSergeevitch/whales2human/tree/efc1afd3cc82abc693bccf573b363886f70b6d42). They were byte-identical. [tags.py](tags.py) pins their LF-normalized hashes. The project [recording guidance](../README.md#which-recordings-count) applies. Other labels, hydrophones and re-annotations of these dates do not create new encounters.

1. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Tiago A. Marques, [cue-rate analysis supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd), f35af43, 2024. Credit the field and annotation teams, including the Dominica Sperm Whale Project. Save the original Related Files `clall.txt` in an external data directory. 417,146,705 bytes, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. Use fields 2 and 3. Separate redistribution terms unclear. Local analysis only.
2. [S06 v2](../../SOURCES.md#s06-depth-and-posture). Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [Mendeley Data v2](https://data.mendeley.com/datasets/msvscjgtfp/2), 2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use the 17 `S06/<tag>prh10.mat` files listed in [the clock table](method.md#pressure-starts-and-clocks), 784,982,272 bytes in total. The [file pins](../behaviour-labels/inputs.sha256) check the exact bytes. Use `p` at 10 Hz for pressure medians, motion histories and onset labels.
3. [S1821W](../../SOURCES.md#s1821w-wear-estimates), @yesetsissenov, [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632), 2026. Use [estimated on-animal intervals](../behaviour-labels/deployments.csv), linked only, with a 30 s inward margin. Apply the [pressure fault list](../pressure-faults/faults.csv) from [#1927](../pressure-faults/README.md) by @sergey-nechaev with extra padding. Exclude unreliable sensor intervals as specified in the [method](method.md). Physical attachment and drift remain uncertain.

## Replay from source

Use a local Python environment with NumPy and SciPy. The [existing S06 helper](../gaps-before-climb/fetch_pressure.py) can fetch the 17 pressure files separately. The replay is offline. Set `DATA` to the external directory above, and `D` to a **new** private path outside the repository and the data folder.

```sh
python -IB -Werror -m unittest discover -s experiments/quiet-before-ascent -p 'test_*.py' -v
python -IB -Werror experiments/quiet-before-ascent/replay.py "$DATA" "$D"
```

Expect 41 tests. The full replay verifies 17 files, 430,644 listed marks before the wear cut, 411,212 retained and 462,279 valid pressure seconds. It rebuilds the grid, events and clocks, finds the least correction prices and generates two temporary audits with simulated answers. It checks the results with a second parser and algorithms before comparing all seven aggregate files byte for byte. Costs count distinct marks.

Keep `D` private. It holds exact detection times, keys for the reviewer design, temporary data products and candidate corrections. No real waveform review runs automatically. The only manual steps are obtaining inputs and, separately, the proposed [blinded validation](review.md).

## Numerical check before clipping

On macOS arm64 with Accelerate, [the original fit](https://github.com/astandrik/whales2human/blob/36381c28306a5e7bade3305751f4325529e73f63/experiments/quiet-before-ascent/grid.py#L100) emitted `RuntimeWarning` in `matmul` with NumPy 2.2.6. The ordinary replay had matched all five tables. The strict replay stopped at the weighted feature mean. We also reproduced the warnings on small, exactly representable products with exact answers. This is consistent with [NumPy’s account of Arm floating-point status flags (S5012N)](../../SOURCES.md#s5012n-accelerate-warning). We found no warning in the same control with NumPy 2.3.5. Both checks used CPython 3.12.14 and SciPy 1.16.3.

The fit now uses explicit weighted sums and a direct contraction for the small ridge matrix. No warnings are suppressed. The [second implementation](audit_raw.py) fits augmented least squares. It compares finite linear scores **before** clipping with an absolute tolerance of 1e-10 and zero relative tolerance. It then requires exact agreement at millionth precision. [Regression tests](test_numerics.py) exercise a known ridge solution, out-of-range scores, unequal weights and invalid inputs. The two new linear-score arrays stay in the private output directory.

## Verification scope

* [Second source pass](audit_raw.py) parses rational seconds and recomputes pressure medians by order statistics. It checks every primary prediction using augmented least squares, all forecast keys, all 14 lists of possible anchors and pressure starts. [Alternate event labels](audit_departure.py) count successive gains. [Interval checks](audit_ends.py) re-evaluate the censoring and timing stresses.
* [A separate dynamic program](audit_windows.py) checks the cost of removal. [Reverse coverage](audit_protect.py) checks the trust prices, the constructed subsets and all failure budgets. [bands.py](bands.py) gives an upper certificate without needing an optimizer over every warning policy.
* [Tests](test_decisions.py) include exact cutoffs, shared hits, mask failures and noninterference with the checkout. Two sets of 1,000 tiny random cases verify prices against enumeration of all subsets, with additional boundary cases. The first local count of zero-price targets included the zero-demand entry. A consistency check stopped that run. [The regression test](test_windows.py) excludes that state.
* [Return tests](test_interruptions.py) exercise left-open windows, a mark landing exactly at the cutoff, subsecond offsets, missing pressure, censoring, multiple possible gaps, shared deletion costs and the limit of the shift argument. [The independent scan](audit_departure.py) checks counts by testing candidate cutoffs directly.
* [Date allocation tests](test_allocation.py) compare 120 small problems with exhaustive search, check that both directions share a cap, and reproduce the original list’s vulnerability. A separate test shows where the two guarantees cannot be combined.
* Integer counts and tick values stay exact. Floating summaries are compared at eleven decimal places. [upper.py](upper.py) uses integer gains and rational weights. It reports a rigorous upper relaxation for growing increments, not a fitted model's score.
* Optional Lean 4.33.1, commit `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`. Set `LEAN_BIN` to the real SDK bin directory, with `lean` and `leanchecker`. Run `python3 -ISB experiments/quiet-before-ascent/check_lean.py "$LEAN_BIN"`. The script checks the three file hashes, declarations and 18 axiom reports, replays all three modules and requires type errors for the stronger 5/12, the incorrect price 295 and the overstated lower bound 211. It uses only Std. [Proof scope](method.md#limits-of-the-proofs).
