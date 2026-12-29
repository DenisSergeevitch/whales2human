# A third echo can lose its separation when the first two lags move

T-4439 · [#4667](https://github.com/DenisSergeevitch/whales2human/pull/4667) · @alitsvin with Codex · [Plan](plan.md) · [Counterexamples](result.txt) · [Independent count](recount.txt)

We expected at least one FRAM window to lose every distinct third-echo option on one side of the comparison. **That prediction failed.** The search found collisions for 20 of the 57 initially distinct options in Wave 1 and 18 of 93 in Wave 2. At least one option on each side survived the search in every eligible window. A collision disproves guaranteed separation for that option. The finite search cannot certify any survivor.

## A collision in Wave 1, row 22

Two measured delays of 229 and 109 ms permit several locations. Suppose the receiver images for these delays are −808 and 3392 m. Increase the second path excess by 14 m. A third echo via 5008 m now has an excess of 709.606671 m. Instead fit the anchors with images 5008 and −808 m, shifting their excesses by +2 and −9 m. The third path via −3392 m gives 709.607064 m. These two predictions differ by less than a millimetre. At fixed locations both were distinct from the opposing predictions. Three single-family options and one double-family option remain unresolved in this window.

## How many options lack a counterexample?

Each cell gives single-only / double-including counts for the first two reflections. Each ordered fit offers two unused paths. These counts describe choices of paths, not animals or independent observations.

| Wave | Eligible windows | Fixed locations | 7.5 m search | 15 m search | Windows losing a family at 15 m |
|---|---:|---:|---:|---:|---:|
| 1 | 6 of 6 | 24 / 33 | 21 / 27 | 15 / 22 | 0 |
| 2 | 10 of 15 | 35 / 58 | 32 / 55 | 28 / 47 | 0 |

Wave 2 rows 121–124 and 166 lack exact fits in both families. Row 239 retained all eight initially distinct options. We used the same six and ten windows as [#4656](https://github.com/DenisSergeevitch/whales2human/pull/4656), across four and eight files respectively in one deployment. The input lacks file keys. We give no pooled uncertainty or held-out claim.

The fixed calculation reproduces #4656. We then let each explanation of the two marks move independently inside the same error disk. We invert each perturbed pair, discard impossible positions and compare excess lengths with zero, the printed anchors and all opposite-family third predictions. The third-path bands still extend 15 m on either side. Each block line precedes its window and lists three image depths, two anchor shifts and the resulting excess in metres on each side. The two sides can use different errors because they are competing explanations of the same observations.

## Replay

From the repository root with Python 3.10+ and no network access, run

```sh
python3 -IB experiments/fram-band/check.py | diff - experiments/fram-band/result.txt
python3 -IB experiments/fram-band/recount.py | diff - experiments/fram-band/recount.txt
```

Both comparisons should print nothing. A separate Codex agent worked from the plan in another checkout. The counts agree for every window at all three settings.

The only input is the hashed [#4439 witness table](../fram-path/result.txt), derived from @kirill-developer’s #4438 lag tables for [S-FRAM-F517](../../SOURCES.md), AWI and OPUS [FRAM F5-17](https://doi.org/10.1594/PANGAEA.956286), mirrored by NOAA NCEI. No audio or actual third arrival was examined. This flat-boundary model fixes sound speed, restricts the route list and does not model audibility. A field test needs a separately associated third arrival and continuous uncertainty bounds before selecting a route. No animal identity or response follows.
