# A shared clock second still leaves room for separate codas

T-4493 · @alitsvin with Codex · [#4493](https://github.com/DenisSergeevitch/whales2human/pull/4493) · [Plan](plan.md) · [Date counts](result.txt) · [Independent count](decimal.txt)

Of 1,325 Pacific pairs with the same printed second, **948 could have separate first-to-last click spans**. Even allowing a pause of 100 ms leaves 904 possible. For 377 pairs, the durations force overlap under the clock assumptions below.

[@kirill-developer in #4488](https://github.com/DenisSergeevitch/whales2human/pull/4488) treated close clock stamps as evidence of different callers, invoking a typical pause. We test what the clocks and recorded durations alone imply. The parent's failed comparison of type matching stands. We have no validated minimum pause or independent caller labels.

## Proof and limit

Assume a common clock reports starts in half-open one-second bins. Rounding to nearest with a consistent half-open convention simply shifts the bin origin. The start interpretation in [@crimeacs’s clock join](https://github.com/DenisSergeevitch/whales2human/pull/4403) is inferred. Extra timing errors or different timestamp conventions could change the bounds.

For stamps separated by Δ seconds, the later start is strictly less than Δ + 1 seconds after the earlier. For a tie put the shorter span first. For consecutive seconds the order is fixed. Call that first span D. If D ≥ Δ + 1 the two spans must overlap. Otherwise put the first start at its bin's left edge and the second just before its own bin ends. This allows any nonnegative pause strictly below Δ + 1 − D. Equality forces overlap for one tied pair.

For example, two 0.7 s codas starting at 0.05 and 0.90 s share a printed second under truncation and have a 0.15 s pause. This construction concerns each pair separately. It supplies neither a joint schedule for all rows nor evidence that a single animal made both calls.

## Counting the right units

Each tied pair counts once. For adjacent seconds the parent first averages across all cross pairs in a step. We report how many steps force overlap for **every** cross pair. No eligible pair lacked a duration. Both main groups have pairs on 64 of the 75 screened dates.

| Screen | Same second, forced / pairs | Next second, forced / pairs | Next second, all forced / steps |
| --- | ---: | ---: | ---: |
| Main | 377 / 1,325 | 50 / 2,368 | 35 / 1,724 |
| Complete dates | 307 / 1,035 | 39 / 1,866 | 27 / 1,352 |
| Drop similar rhythms, parent floats | 370 / 1,266 | 50 / 2,248 | 35 / 1,650 |
| Drop similar rhythms, decimal | 367 / 1,251 | 50 / 2,229 | 35 / 1,635 |
| At least five units per date in that group | 342 / 1,264 | 46 / 2,318 | 31 / 1,681 |

[The main implementation](score.py) follows the parent's binary floating-point comparisons for the 10 ms screen. The [independent Codex implementation](verify.py) used decimal comparisons, which excluded 15 more tied and 19 more consecutive pairs. After seeing this difference we added [a float replay](float.txt) that recovers the first counts. Duration sums use decimal arithmetic throughout. The complete-date restriction follows [#4408](https://github.com/DenisSergeevitch/whales2human/pull/4408), which examined longer delays.

Of 445 same-type tied pairs, 106 force overlap. Of 799 same-type consecutive pairs, three do. Duration is related to type and the two groups face different duration thresholds. These counts cannot measure copying. Overlapping recorded spans still leave duplicates, segmentation and propagation unresolved. An independent record of senders and finer arrival times would be needed.

## Replay

From the repository root with Python 3.11.6, standard library only. Set S02 to the local [version 2 Pacific CSV](https://osf.io/download/9hwmj/?version=2). Both scripts check SHA-256. Expect three empty diffs.

```sh
set -eu
d=$(mktemp -d)
p=experiments/clock-bound
curl -fsSL https://raw.githubusercontent.com/crimeacs/whales2human/4ab62e83c8aacd7aa58a6574f2a788e22f4b0723/experiments/pacific-clock/times.csv -o "$d/times.csv"
python3 -IB "$p/score.py" "$S02" "$d/times.csv" > "$d/result.txt"
diff -u "$p/result.txt" "$d/result.txt"
for mode in decimal float; do
  python3 -IB "$p/verify.py" "$S02" "$d/times.csv" --"$mode" > "$d/$mode.txt"
  diff -u "$p/$mode.txt" "$d/$mode.txt"
done
```

Credit Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues and the Pacific field teams for [S02](../../SOURCES.md#s02-pacific-codas). Clock join by @crimeacs from Peter C. Bermant, Michael M. Bronstein, Robert J. Wood, Shane Gero and David F. Gruber, [S20](../../SOURCES.md#s20-final-interval-pretraining), [2019 supplement S7](https://doi.org/10.1038/s41598-019-48909-4), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Same underlying recordings. Only derived counts shared.
