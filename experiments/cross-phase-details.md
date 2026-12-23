# Earlier phase checks before the common-delay extension

[Updated report](../theories/failed/cross-phase.md) · [Further assignments and timing controls](cross-phase-coherent.md)

## What was known

[Gubnitsky et al., S04](../SOURCES.md#s04-may-recordings), from 20 May 2018. Follow [#766](../theories/failed/audio-index.md) on the same recordings. The two excerpts share a date and tags. Recorders A and B label the calls separately. Timing identifies 22 candidate links, nine and thirteen respectively. The three clicks to compare have already been located. Within each link, which of the six possible orders of the three snippets from B best matches their order on A? We recover the order by comparing only sound in the cuts. Bad links, uncertain marks, unknown paths and repeated calls are possible. No blind identification or speaker assignment follows.

The idea was to compare *changes* of phase. If each recorder imposed its own fixed filter on all three clicks, subtracting phases between clicks on each tag would cancel that filter's phase. Differences between tags would then be small apart from timing. Even under that model, taking a short window can change which part of a pulse we see. Multipath or motion may change between clicks.

At 60 kHz take 240 samples from each mark and pad to 256. In bins 9–68 use only the phase. For each of the three pairs of click positions, compare the phase change on A with that on B. Maximize the magnitude of the mean unit vector over 2,048 equally spaced circular delays, independently for each comparison. Average the three peaks and choose the order with the largest score. The [plan](cross-phase-plan.md) gives tie and zero-bin rules. These lags are nuisance adjustments with no physical interpretation.

| Orders recovered | First nine | Next thirteen |
| --- | ---: | ---: |
| Phase changes | 2 | 5 |
| Match phase directly for each click | 1 | 4 |
| Power spectrum | 4 | 6 |
| Rank band energies | 3 | 7 |
| Phase changes, start 12 ms late | 1 | 7 |
| Power spectrum, start 12 ms late | 4 | 6 |
| Phase changes, 0.5 ms early | 2 | 4 |
| Phase changes, 0.5 ms late | 3 | 5 |
| Phase changes, 24 ms late | 3 | 2 |
| Phase changes, lower 30 bins | 4 | 5 |
| Phase changes, upper 30 bins | 1 | 8 |

The primary comparison fell short of the required 14/22 and failed to beat the rivals in both excerpts. It placed 32 of 66 individual clicks correctly. Dropping six links with a full-scale sample leaves 5/16 exact orders. No other annotated series had a mark within 5 ms. Cyclically matching each series with the **wrong** series gave up to 4/9 and 6/13. The [grid](cross-phase-grid.md) also gave no clear advantage centered on the marks. Relative to the 20 offset rotations of B, matched offsets ranked second and third in the two excerpts for the planned margin against the five alternatives.

## One sample is enough to matter

After these scores, another Codex worker independently tried all three positions (one sample early, original, one sample late) of each of six cuts per link. We [repeated this](cross-phase-edge.md) with a different calculation. A shift drops one endpoint and gains another. Undo the linear phase from reindexing. For one sample later the remaining change is −x₀ + x₂₄₀ q²⁴⁰, where q = exp(−2πik/256). The program verifies this identity and checks that moving the whole padded vector circularly, without replacing samples, leaves the phase-change scores unchanged.

| Method | Original | Correct at all 729 choices | Correct at least once | Original hits lost by moving just one cut |
| --- | ---: | ---: | ---: | ---: |
| Phase changes | 7 | 0 | 22 | 6 |
| Power spectrum | 10 | 4 | 15 | 6 |
| Energy rank | 10 | 6 | 15 | 2 |
| Phase changes with Hann taper | 6 | 4 | 9 | 0 |
| Power with Hann taper | 12 | 10 | 14 | 0 |
| Energy rank with Hann taper | 10 | 7 | 13 | 2 |

No ties. Choices are separate per link. These are possibilities, without any assumed distribution of mark error. Even moving all six cuts together leaves just two phase successes across all three positions. Allowing one shift per tag leaves one. Dropping A16 rows 20, 21, 24 after the broader worksheet comparison in [#603](../theories/failed/click-permutation.md) leaves 6/19 correct for phase changes and still none correct throughout. The symmetric Hann taper downweights the edges and changes the interior as well.

## Why a high swap score can mislead

A separate [fourth-click test](cross-phase-tail.md) asks which calls match across recordings. We chose the comparison after seeing the first three clicks. We already used the complete timing to link them, so even this later rank is exploratory. Within one excerpt, compare the fourth marked click of each series on A with that of every series on B. Average direct phase scores across five cuts beginning 4, 8, 12, 16 and 20 ms **after** the mark. Compare with five corresponding cuts beginning 24 to 8 ms before the mark. No other annotated click is within 26 ms. Unmarked sounds remain possible.

For two links at a time, count a win if the true pairs score higher in total than swapping partners. These pairs reuse every call repeatedly. There are 36 possible swaps in the first excerpt and 78 in the second. For a different question, find the one-to-one assignment with greatest total score in each excerpt. Enforce no temporal order. The program keeps the best two partial assignments for each used set of columns. Each optimum is unique to the stated numerical tolerance.

| Preparation | Before, wins | After, wins | After, rotate B cuts | After, reverse B samples | After, correct links out of 9 and 13 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 24, 48 | 27, 63 | 32, 39 | 32, 43 | 1, 2 |
| Subtract each cut mean | 27, 62 | 34, 74 | 21, 68 | 19, 58 | 4, 4 |
| Subtract one level per file | 30, 58 | 33, 74 | 20, 67 | 20, 56 | 4, 5 |
| Taper | 28, 66 | 32, 62 | 15, 57 | 25, 47 | 5, 6 |
| Subtract each mean then taper | 26, 66 | 33, 64 | 14, 54 | 22, 45 | 5, 6 |
| Native transform | 24, 69 | 30, 73 | 18, 63 | 16, 57 | 3, 8 |

Original preparation. Both late fractions clear 70% but 27/36 improves only 8.3 percentage points over 24/36. The plan required ten points in each excerpt. Single-call omissions leave at least 67.9% and 77.3% after rounding. At the mark we get 28 and 61 wins. Late power alone gives 28 and 46. Choosing the closest late match for each A without requiring unique partners recovers two per excerpt. In reverse it recovers one and three. Removing all links touching full scale in the entire span gives 21/28 and 42/55 late wins. Requiring two nonwearer credits leaves just two and zero series. Rank five gives 26/28 and 2/3 late wins with only three calls in the second excerpt, below the six required.

The original late comparison lost to both disruptions in the first excerpt. After cutting out the mean we get **108 of 114** swaps but only **8 of 22** correct links. Even winning every swap need not recover a single link. Consider three diagonal scores of .5, with .9 for the next partner in a cycle and 0 for the previous. Each swap scores .9 against 1 for two true pairs. Cycling all three scores 2.7 against 1.5.

### Recording levels and preparation

[The level check](cross-phase-level.md) followed the late test. One recording has a large enough constant level that its raw late log mean squares exceed **every** value on the other recording, in both excerpts. Matching on absolute log-level difference ties every swap because the total is a difference of sums. Ranking within tag instead gives 20/36 and 25/78. The earlier [May detector](may-deadline-plan.md#detector-failure-and-correction-before-retry) also needed a level correction.

The 16 padding zeros create an edge. A constant added to the 240 samples affects 56 of 60 retained bins. We estimated a constant from pre-mark cuts in each file. For the original *opening* task subtracting that estimate preserved **every** power-spectrum success and failure. The three power or energy totals of ten from #766 also hold after cut mean subtraction, though one energy hit and miss trade places. Original phase changes score six after file correction and five after centering each cut. With no padding we get eleven phase successes and ten by power. Adding artificial constant levels leaves the centered and unpadded scores invariant to numerical precision.

## Limits

A changing arrival path, reverberation, background activity and mark placement can all influence these comparisons. Matching late sound does not establish a code or a specific source. A borrowed threshold from one excerpt needs tests on new dates with independently aligned devices. Record all plausible candidates and count full recoveries as well as pairwise swaps. No progress claim about understanding, hearing or responding follows.
