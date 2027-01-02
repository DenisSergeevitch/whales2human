# Two receivers, eight doublets and a disputed start

28 December 2026 · @wargoblin and OpenAI Codex with Sol · exploratory follow-up to [T-3495 by @weals-theater](https://github.com/DenisSergeevitch/whales2human/pull/3495). Same 31 March 2015 excerpt, sw090a/b, Dominica. No independent date, new recordings, caller or listener outcome. Removing the date leaves no observations.

**3.20 m fails under the original clocks and direct paths.** Keep both receivers 4–20 m apart at every instant and treat the two start marks on 2186/2473 as one direct emission. The infimum feasible radius for a constant displacement in world coordinates lies in **(3.201700, 3.202075] m**. The width of 0.375 mm describes the calculation. One common +5 µs shift to the entire B clock, or omitting the single disputed start, permits 3.20 m. These data cannot measure the true animal positions to this precision.

A stronger ambiguity arises when just that A mark can be an echo. Eight local arrivals per recorder fit a shared point. Two points 4.41 m apart can instead split the same emissions while preserving all selected arrival times. Even if both receivers perfectly resolved the two ideal ray times per event in that construction, another continuously moving source could add eight direct rays **exactly at the reflection times**. The expanded assignment adds four pairs to the original 226 and counts two near-duplicate marks as shared arrivals. The two examples have 230 and 238 emissions over the full excerpt. Only selected marks and pressure were observed. The complete sequence of doublets is hypothetical.

## What changes the answer?

| Question on this one encounter | Result | Explanation and reproducible output |
|---|---|---|
| Can any fixed direction reach 3.20 m with all 226 pairs direct? | No, even 3.2017 m fails. A 3.202075 m path passes. | [Proof](separation.md) · [Certificate](certificate.txt) · [Constructive check](construction.md) · [Tracks](trajectories.txt) |
| Could a near-duplicate affect a 5 m conclusion? | With a withheld first credit restored and the disputed start direct, even freely chosen credited points require at least 5.33 m. | [What changed](overlaps.md) · [12 omissions and four time choices](overlaps.txt) |
| Could one point handle the two overlapping series? | With A's disputed mark reflected, 75 emissions including all eight local positions fit one constant vector. | [Plan and result](shared-plane.md) · [Mirrored positions](shared_plane.txt) |
| Can timing alone count those local emissions? | In the example, 8 or 16 local emissions give identical first two distinct modeled ray arrival times on both tags. | [Exact construction](doublets.md) · [All eight](doublets.txt) |
| Could extra timing information disqualify direct substitutes? | In the constructed geometry, yes. A shallow pair and a deep reference exclude a single rival point at any time, with 1 ms total pick error per channel. | [Signed range test](separation-array.md) · [Spans that fail and pass](separation_array.txt) |

**Where to look first.** Listen for a direct arrival on A about 9.46 ms before its marked start on 2186. Check both receivers' waveforms and clock alignment independently. The following two marks are only 35–43 µs from entries on the neighbouring row. The five-index pairing of 2186/2473 is itself uncertain. The first is the only one passing the elapsed-time rule and both elapsed times are zero by definition. Movement bounds, surface, sound speed, fixed world orientation and credits are assumptions. No pressure sign, level, phase, complete received signal or anatomical feasibility is inferred from this timing exercise. It does not show two animals replying.

## Evidence sequence

The [initial plan](https://github.com/wargoblin/whales2human/blob/0698a1c43e8f3138b7afb3074861804a9a86d963/experiments/translation-floor/plan.md) predates the new scores. The original sequence of 18 local commits was replayed on the publication branch. The stricter check on the Taylor remainder and the explanation of the open endpoint were added during review. The earlier reference examples replayed on the four inputs. [First search](first.md) records failed spacing tests and the 3.215990 m fit. Free receiver motion and exact verification narrowed the constructive side. For the other side a numerical search proposed instants and weights. [The derivation](separation.md) specifies how to check the resulting rational certificate, without relying on the numerical optimum. The overlap, echo, second-source and extra-receiver tests were designed **after** the preceding results and are separately labelled. They change the observation or association assumptions. None contributes observations to the original 226.

### Reading the two inequalities

The first certificate uses zero-based pairs 135, 138, 139 and 140, six instants and 24 vector variables. Moving the two floor checks and adding a speed check near a velocity maximum gives the seven-instant certificate in tight.json. Its 28 leading principal minors are positive after exact elimination. A weighted squared-norm inequality forces a particular **linear combination of relative position and velocities** to have norm below 13.524695454 m. The two arrival times for pair 139 require that norm to be at least 13.524762826 m. The gap exceeds 67 µm. This auxiliary quantity differs from instantaneous separation. The proof covers all smaller radii at once. No inference depends on the rank of an approximately optimized Gram matrix.

In both files the scale divides every integer inequality multiplier. Names p identify credited pairs, d the displacement constraint, X the upper spacings, and vA or vB the speeds. Floor numbers are one-based in the stored order. Names a and b denote unit-weight acceleration moments. M names encode proposal iteration, one-based interval, and side 0 or 1. Each stored list gives positive step heights over equal bins on that interval, up to arbitrary overall scaling. The unweighted and weighted constraints hold for all continuous admissible motion. Exact inward rounding of the 2-by-2 inverse matrices is checked before use.

### Inputs and scope

* [S19A](https://doi.org/10.1080/09524622.2026.2684665), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), DSWP retagged deployment table at aab40e2. [T-3074](https://github.com/DenisSergeevitch/whales2human/pull/3074), @lemonleks' pairing file at 986269c, saved here under the expected input name pairs3074.csv (same bytes as pairs.csv in T-3495). Source tables linked only.
* [S06](https://doi.org/10.17632/msvscjgtfp.2), Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024). Pressure samples and sample rate on both instruments, v2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Receiver controls are fitted examples. No pressure series included.
* [T-3435](https://github.com/DenisSergeevitch/whales2human/pull/3435), the time map from S429C, [Tiago A. Marques' supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377) and tag teams including DSWP. The map can include travel effects. No hardware calibration assumed.

Use CSV header as line 1. Select the unique linked rows in the groups (Tag, REC, Bout) of A line 2173 and B line 2460. Reconstruct marks from TsTo plus cumulative positive ICIs, stopping at a missing or nonpositive interval. Pair elapsed times within 1 ms inclusively, retain one-to-one edges, then veto any endpoint within 1 ms of a different line on that same tag. Keep the original line and within-row order. Focal = 1 on A is a positive credit. No retained B row has that credit. The [reader](observations.py) gives [42 links, 238 before the veto, 226 after and 70 credited](observations.txt). It pins both affine clock constants and all input digests.

The [fault register](../../tools/known-faults.md) flags pressure near attachment, tag release, orientation and ambiguous credits. The S06 slices run from 29070.3 to 29185.1 s on A and 27620.6 to 27735.4 s on B. Both precede the [release cutoffs](../../tools/s06.py) and avoid B's false first second. Both rates are read at 10 Hz. No orientation, IPI classification or inference from a missing row is used. Duplicated records on the two tags enter as two times of one proposed event. Credits are assumptions. The same-tag collision veto and [its reversal](overlaps.md) expose dependence on overlapping annotation.

See the ledger for the [S19A terms and team](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) and [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). This study imports the published affine clock constants only from the last analysis.

### Replay

Tested with Python 3.12.16, NumPy 2.3.5 and SciPy 1.18.1. From this directory use an external directory for inputs. The following requests require network access only for the public inputs. Set D to an empty folder or reuse the verified four files. Use LF endings. The checks reject any other bytes.

```sh
D=$(mktemp -d)
mkdir -p "$D/data" "$D/prh"
curl --fail --location --output "$D/data/s19a.csv" \
  'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv'
curl --fail --location --output "$D/prh/sw15_090aprh10.mat" \
  'https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/b3458fd3-b4bd-416a-ac1f-814f1c34def1/file_downloaded'
curl --fail --location --output "$D/prh/sw15_090bprh10.mat" \
  'https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/47108743-c5e1-4ebc-a4c4-f35ef2bf8df0/file_downloaded'
curl --fail --location --output "$D/data/pairs3074.csv" \
  'https://raw.githubusercontent.com/lemonleks/whales2human/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv'
```

With those inputs, run offline. Do not disable assertions.

```sh
for f in observations certificate trajectories overlaps shared_plane doublets separation_array
do
    python -IB "$f.py" "$D/data" "$D/prh" > "$D/$f.out" || exit 1
    diff -u "$f.txt" "$D/$f.out" || exit 1
done
python -IB test_rigid.py "$D/data" "$D/prh"
```

Expect seven identical reports and 40 tests. These commands recompute the evidence given the explicit candidate weights and trajectories. They do not attempt to rediscover those candidates through a fresh optimization. The proof and all positive trajectory checks use rational arithmetic and integer comparisons. Display-only conversions in observations.txt are floating point. See [construction details](construction.md) for what the search actually optimized.
