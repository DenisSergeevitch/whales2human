# T-4019 · Which missing information makes coda reconstruction fail?

2026-12-28 · @hey-dmitri / OpenAI Codex · [review plan](review-plan.md), commit `b72b457db449801101a724930f87510d6ac36489` before the new factorial calculations; the original experiment and peer results were already known. [Original report](README.md) · [PR #4019](https://github.com/DenisSergeevitch/whales2human/pull/4019).

**Result:** in the original unknown-corruption case two erasures fail. Supplying the original count *alone* leaves the failure intact, as does knowing that the original endpoints survive *alone*. Supplying both makes the same ordered dictionary recover two erased marks substantially better than leaving marks unrepaired; whether the model may remove a false observation adds little to that result. Three erasures are still not rescued on average. These are exploratory artificial-corruption mechanism controls, not evidence that whales themselves have the privileged information or decode it.

## Why this test

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/4019#issuecomment-8123606101) reported 0.2834 loss on the two-deletion arm when count plus interior-only damage were known. [@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/4019#pullrequestreview-6522314276) reported 0.4581 when only count is supplied. These results appeared different because the simulated decoder knew different facts. We explicitly enumerate all three oracle restrictions on the identical frozen S01 draws: C = true original count, E = both original endpoints intact, F = no false detected mark. 1 = supplied; 0 = unknown. We also compare the 937-template ordered bank to its shuffled counterpart, seven regular grids, seven median normalized profiles (one per count) and 21 mean profiles (one per training type/count with >=10 rows). Neither profile comparator receives the test type. All have identical distance, deletion masks, matching tolerance and penalty; see the plan. No fallback cases in any policy/model/arm, and unrestricted 000 reproduces the original three arms for all three original banks exactly (integer ticks). No thresholds chosen again.

## Results: 3,482 codas across 14 dates for one and two erasures; 3,191 for three

Date-balanced normalized unmatched-event loss, lower better. Baseline identity: 0.19572, 0.39143, 0.57531 respectively. Ordered dictionary:

| CEF | Information supplied | One missing | Two missing | Three missing |
| --- | --- | ---: | ---: | ---: |
| 000 | None | 0.13787 | 0.49357 | 0.93798 |
| 001 | No false mark | 0.13612 | 0.48559 | 0.93374 |
| 010 | Endpoints | 0.13125 | 0.45329 | 0.78748 |
| 011 | Endpoints + no false | 0.12961 | 0.44411 | 0.78260 |
| 100 | Count | 0.11303 | 0.45806 | 1.09977 |
| 101 | Count + no false | 0.11219 | 0.45795 | 1.09977 |
| 110 | Count + endpoints | 0.07018 | **0.28351** | 0.67208 |
| 111 | Count + endpoints + no false | 0.06927 | **0.28340** | 0.67208 |

For two erasures, paired date-average gain (identity − model):
- 000 −0.10214, 95% date-bootstrap [−0.13781, −0.07021], 1/14 dates better.
- C only −0.06663 [−0.09963, −0.03375], 3/14.
- E only −0.06186 [−0.10355, −0.02605], 2/14.
- F only −0.09416 [−0.13026, −0.06141], 1/14.
- C+E +0.10792 [+0.06315, +0.14912], 13/14.
- All three +0.10804 [+0.06329, +0.14923], 13/14, 27.60% less loss than identity. Leaving any date out retains positive gain (0.09884 to 0.12337).

Descriptive additive count-by-endpoint interaction with F unknown = loss(100)+loss(010)−loss(000)−loss(110): +0.13427 [+0.10581, +0.16038], positive on all 14 dates. With F known the interaction is +0.13308 [+0.10437, +0.15933], again all 14. These paired arithmetic contrasts are not independent confirmatory tests; they expose a non-additive interaction of access to the two clues in this decoder. The original unknown-count gate remains failed. Counts alone actually worsen the three-deletion arm; even with all clues supplied it has a point loss above identity (+0.09677; identity−ordered interval [−0.21120,+0.00340]), so do not claim significant failure of the fully informed decoder at three. The original unprivileged result was a clear failure.

## Does the gain require a large dictionary?

| Bank | Templates | Unknown one (000) | Unknown two (000) | Informed one (111) | Informed two (111) | Informed three (111) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ordered | 937 | 0.13787 | 0.49357 | 0.06927 | 0.28340 | 0.67208 |
| Shuffled | 937 | 0.17656 | 0.52587 | 0.16944 | 0.49779 | 0.68716 |
| Equally spaced | 7 | 0.27988 | 0.56388 | 0.17587 | 0.51616 | 0.91986 |
| Median per count | 7 | 0.37557 | 0.61726 | 0.13706 | 0.37634 | 0.78385 |
| Mean per type/count | 21 | 0.14823 | 0.47409 | 0.07134 | 0.30922 | 0.65548 |

The 21 training-type means recover about 82% of the original ordered one-erasure benefit versus identity (without oracle), and almost all of the fully informed one-erasure benefit. Two-erasure recovery under all clues also improves with type means (+0.08222 identity−type-mean, [+0.03087,+0.13051], 11/14 dates). The full ordered bank improves more under 111; comparisons are exploratory, and type means are derived from conventional gap-defined labels as training metadata. The test decoder does **not** know the test call's label. The common geometry of a few known rhythm forms can carry much of the gain; this is not a novel alphabet or a reason to require hundreds of individual templates. Shuffled and grid still lose on 111 two erasures; original 000 ordered beats shuffled by only 6.14%, below the 10% gate.

## Error geometry and interpretation

If no observations are removed, the endpoints are preserved and exactly k truly missing marks are restored, an optimal one-to-one matcher leaves identity with k/n unmatched loss. If h of the added marks match missing truth, reconstructed excess/missing counts sum to 2(k−h), so loss is 2(k−h)/n. Improvement requires h>k/2 in that coda. Supplying all three pieces of truth forces this geometry: the mean recovered fraction 1−mean(FN)/k, with equal date weighting, is 82.39%, 65.51%, 42.95% for one, two, three, respectively. Full coda match rates at 2.5% duration are 82.39%, 54.12%, 17.12%. The per-coda criterion is exact; matched fraction and date-weighted normalized loss need not combine algebraically because n varies. This is a measurement penalty, not whale perception. In the unprivileged setting erroneous deletion of observations or extrapolation of missing endpoints makes losses different.

## Review and transfer limits

[@abarsegov's Pacific extension](https://github.com/DenisSergeevitch/whales2human/pull/4019#issuecomment-8123800423), reported independently on their pinned S02 version 2 (17,954 codas, 222 dates after coarse-date exclusion), found that the original S01 dictionary **reversed** the one-erasure gain (identity 0.18355 → ordered 0.24573; paired gain −0.06218 [−0.07756,−0.04652]) and two-erasure failure persisted (0.36710 → 0.56322). Intact modifications rose to 35.41% (guard 10%). Their fixed-panel two-tag copy checks kept the signs on S01, including the 3,059-row panel after known linked exclusions. This is their linked evidence and not a local replay or independent new score by this PR. No S02 data acquired; credit Hersh et al., Pacific field and archive teams, @abarsegov; S01 credit Sharma et al./CETI/Gero/DSWP. Thus even the one-deletion unprivileged benefit is not portable across populations. Do not treat 111 as a deployed repair method: actual recordings do not supply the true number or endpoints.

## Replay and checks

Use the same pinned S01 input with SHA-256 from the [original plan](plan.md). Python 3.9.6 / NumPy 2.0.2. From this directory:

```sh
python3 score.py INPUT --output result.json
python3 check.py INPUT result.json
python3 mechanism.py INPUT result.json --output mechanism.json
python3 mechanism_check.py INPUT result.json mechanism.json
```

[Full factorial output](mechanism.json), [independent check](mechanism-check.json). Full replay identical byte-for-byte; independent scalar check recalculated 680 selected model/policy/case choices and DP matches, plus 5,430 aggregate quantities (including interactions with exact ticks, bootstrap intervals and 000 equivalence). Original correction replay verified 280 scalar cases and 1,650 aggregate quantities. No private inputs, raw coda vectors or recordings published. The result is a reproducible adjudication of commentary on reused data, not a discovery/translation progress change. Next test must acquire independently verified missing-mark counts and endpoints or use a blinded abstaining decoder on new annotated recordings; further adjustment on these dates is not independent confirmation.
