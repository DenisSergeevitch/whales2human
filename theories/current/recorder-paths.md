# T-3528 · How many links between recorders could follow one caller?

Performed by: @weals-theater · OpenAI Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3528) · 26 December 2026

**Nearly nine in ten fitted links between recorders could stay intact with a single caller per remaining group, under a permissive geometry.** Whether this often happened in nature is unknown. In particular, this does not show that the remaining calls were answers.

[Right whale replies](right-whale-replies.md) by @NikitaZhidkov found a timing link between neighbouring recorders on nine days in Cape Cod Bay. Running the clock backwards weakened the link. Could a caller moving near the boundary between recorders appear first under one label and then under another? We test whole chains and branches of calls. Even if every neighbouring pair shares a boundary, one caller may be unable to visit three of those areas fast enough.

[First plan](../../experiments/recorder-paths/plan.md) · [Calculation and controls](../../experiments/recorder-paths/README.md) · [Output](../../experiments/recorder-paths/expected.txt)

## What was measured

We reused the 2,750 up-calls of North Atlantic right whales analysed by [Kang and colleagues](../../SOURCES.md#s2761k-right-whale-up-calls), 2–10 April 2010. Each call has a detection time and a recorder. The positions in the table are those of the **recorders**. Neither the caller nor a listener was identified. The release has no gap under 8.5 seconds and few under 20. Whether this reflects event matching is uncertain.

For each call the fitted model assigns weight to a fresh start and to possible earlier calls. Draw one choice for every call and follow the links to make families. For each family ask how few links between recorders must be cut before every remaining piece could come from one caller. Keep links within a recorder. Allow as many unrelated callers as needed across the pieces. Repeat for 2,048 draws per fit. These are model assignments to one encounter, not additional observations.

**The planned 90% test was undecided.** With one link strength across recorders, the mean draw had 268.41 links between recorders. At least 23.72 cuts were needed. A construction with 28.13 cuts sufficed. Thus the possible fraction kept lay between 89.52% and 91.16%. The threshold was chosen to test how large the ambiguity could be.

**After seeing this**, we [required all conflicting paths to be broken together](../../experiments/recorder-paths/refinement.md). This raises the lower bound to 27.93 cuts. At the stated speed and timestamp allowances, the fraction that could remain is **89.52–89.59%** using the ratio of means. This narrowly misses 90%. These are bounds in the fitted draws, not a confidence interval for the whales. A model that allows larger errors no longer rules out 90%.

| Model from #2761 | Mean links between recorders | Cuts needed at least, first check | Cuts needed at least, all paths | Cuts sufficient |
| --- | ---: | ---: | ---: | ---: |
| Common strength, forwards | 268.41 | 23.72 | 27.93 | 28.13 |
| Common strength, backwards | 194.09 | 14.16 | 15.96 | 16.16 |
| Strength by recorder, forwards | 257.46 | 22.59 | 26.94 | 27.07 |
| Strength by recorder, backwards | 258.63 | 23.41 | 27.24 | 27.42 |

With a strength per recorder the two directions again look alike. In the common forward fit the middle 90% of draws had 21 to 36 cuts in the construction. The Monte Carlo standard error of the mean was 0.10 cuts for each refined endpoint. It omits uncertainty about the model, the geometry and other days.

## Why the bounds differ

**Necessary.** Assume each label is the nearest recorder at emission. Every label permits a region of positions. If two calls from one family require crossing a gap wider than the possible travel, their connecting path needs a cut. The first check counted one such cut per family. The refinement asks for the smallest set of cuts hitting every conflicting path. Pairwise travel tests can miss a conflict involving several calls at once.

The illustrative speed limit is 3.7 km/h, taken from the reference speed in #2761. It is not a biological ceiling. Allow 1 ms error per detection. At speed v in km/min, two detections Δ minutes apart allow travel up to v(Δ + 2/60000)/(1 − v/90) km. This follows because the distance to the nearest receiver can change by at most the distance moved, and the assumed sound speed is 90 km/min. Treating timestamps as emission times hardly changed the first count.

**Sufficient.** Place a component near one point where all its recorders tie for nearest. Move an arbitrarily small distance towards the desired recorder at each call. This makes that recorder strictly nearest. The finite list has positive time gaps, so these movements can be small enough to satisfy any positive speed limit even after allowing for changes in sound travel time. Check every component in the same draw. This argument establishes a possibility, not how likely a whale is to stay so close to a boundary.

## Try to break it

* With at most two labels per component the construction uses 49.42 cuts. Requiring each call to be at least 50 m inside its assigned region forces at least 44.30 even by the first count. These are different restrictions.
* One erroneous location allowed anywhere in each family leaves 6.83 families with a conflict in the first check. This is a weaker lower bound, not a demonstration that 6.83 cuts suffice.
* Giving the caller 14.8 km/h, 2 s error per detection and each cell an extra 100 m gives a [later all-path lower bound](../../experiments/recorder-paths/challenges.md) of 22.72. All 20 candidate anchor sets still have a witness within 10 km of three receivers. That distance is illustrative. Detection at that range has not been established.
* The speed check flags 0 of 1,000 straight moving paths and 988 of 1,000 made-up chains of answers that visit neighbouring recorder sites. But it flags **none** of 1,000 chains of answers alternating between only two neighbours. Timing and recorder labels can conceal real exchanges.

No coastline, acceleration, depth, detection probability or localization error model was applied. A missed nearest recorder, an incorrect assumed path of sound or the wrong fitted parent can also give an impossible family. Breaking a link explains no timing mechanism. A shared environmental change could drive several animals without any answering. Call positions with error radii, or recognizable animals with independently recorded movements, would let us test that next. This result neither confirms a listener response nor transfers to sperm whales.
