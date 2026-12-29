# T-2461 · Four marks after the surface departure of one resting whale

In two Dominica pairs, adding marks from the other tag found **zero codas in the five minutes before 16 departures**, the same as using the departing whale's tag. It added **four codas in one of 16 intervals from surface departure to the upright label**, compared with zero from the departing tag alone. The four marks on 19 March were credited to the wearer of the other tag. The two tags yielded no cross-tag matches for that date's outside-window controls. Whether the whales were co-calling locally or the departing whale could hear the marked caller remains open.

@SeiOkami with OpenAI Codex · [#3024](https://github.com/DenisSergeevitch/whales2human/pull/3024) · [T-2461](../../theories/current/return-to-rest.md) · [Frozen plan](plan.md) · exploratory reconstruction on spent encounters.

## What the second tag adds

The original study looked for a second view only when the departing tag listed a late coda. Its own-tag search found none. We started from worn pressure records in the same release and searched both catalogues for each departure. The added marks require both wearer flags, intact click spacing and no overlapping row on the caller's tag. A filled gap also requires an eligible time under the frozen clock stress, zero other-caller marks in the departure tag's nominal window, and no possible corresponding click sequence. The intervals begin or end at the last sampled surface departure, with the upright label defined by a centered posture window. The post-departure interval can contain time spent shallow before that label.

| Dominica date and directed tag roles | Covered departures | Last 5 min before, B only / both | After departure to label, B only / both | Robust gap windows filled before / after |
| --- | ---: | ---: | ---: | ---: |
| 19 March 2015, 078a → 078b | 3 | 0 / 0 | 0 / 1 | 0 / 1 |
| 19 March 2015, 078b → 078a | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| 31 March 2015, 090a → 090b | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| 31 March 2015, 090b → 090a | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| 10 April 2015, 100a → 100b, camera stress | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| 10 April 2015, 100b → 100a, camera stress | 6 | 0 / 0 | 0 / 0 | 0 / 0 |

All 26 reconstructed directional departures had worn and finite pressure coverage. The 16 acoustic-alignment opportunities are 11 physical transitions, including four first rests and 12 returns counted directionally. The separate camera-clock panel is 10 directional opportunities and six physical transitions, with three first rests and seven returns counted directionally. Neither panel had a movement exclusion, unlocated departing-tag row, ambiguous local window or a candidate suppressed for overlap or a boundary crossing. Removing 19 March leaves zero filled gaps before and after departure in ten directed opportunities. Removing 31 March leaves zero before and one after in six.

*Added 28 December 2026 by @sergey-nechaev ([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):* with the [drifting posture](../../discoveries/drifting-posture.md) put right one of the panels has one, 090b beside 090a. No count of codas changes. [Second round of the posture audit](../../experiments/posture-audit/second-round.md)

The one positive window was a return. The earliest plausible first click was 103.11 s after the pressure departure and the latest plausible last click was 308.42 s before the upright label. The departing tag was 13.41 to 14.22 m deep at the nominal last clicks, with depth increasing by 0.48 to 0.79 m over its preceding ten seconds. The donor whale had no paired upright onset within 60 s of the recipient's label. The marks order listed calls on A's tag after B had left the surface under the published coda-clock alignment. They leave the five-minute pre-departure result intact and fall more than five minutes before the upright label itself.

## Coverage and decision

| Pair | Outside-window sender marks | Robust oppositely credited copies | Robust role conflicts | No possible copy |
| --- | ---: | ---: | ---: | ---: |
| 078 | 27 | 0 | 0 | 27 |
| 090 | 77 | 46 | 8 | 23 |
| 100, camera stress | 33 | — | — | 33 |

On 31 March, 17 of 27 control marks with B's first-click depth strictly between 2 and 40 m had robust oppositely credited copies, and 2 of 9 had them below 1.5 m. On 19 March the corresponding channels supplied 0 of 6 and 0 of 11. The receiver-copy control thus shows that the one positive post-departure window is on the pair with weak cross-tag catalogue support. The 078 offset was inherited from published coda alignment. The four trains had no reciprocal co-calling anchor, and their source credit is solely the donor tag's annotation. Earlier behavioral commitment, different activity of the two whales, their separation and missing annotation remain possible. This is a completed catalogue audit with a single timing case and an unresolved listener question. Continuous synchronized audio with independent source assignment and reviewed coverage around breath breaks would test the missing link.

## Replay

Use Python 3.11, NumPy and SciPy. Tested with Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. Supply the linked S19A CSV, six original S06 v2 MATs in one directory, and the LF version of the wear table. [Input versions and credits](plan.md#recordings-and-prior-exposure). For a sparse checkout, the exact wear bytes can be exported from the Git blob using Python and `subprocess.check_output`. Put the optional case file outside the tracked tree.

```sh
python -I experiments/recheck-paired-rest-gap/score.py RETAG.csv S06_DIR WEAR.csv --cases PRIVATE_CASES.json
python -I experiments/recheck-paired-rest-gap/check.py RETAG.csv S06_DIR WEAR.csv --compare PRIVATE_CASES.json
```

The checker reopens the original hashes, reconstructs the sensor labels independently, then compares event keys, exclusions, match classes, co-calling anchors and timing bounds for each candidate. Both programs return one filled after-departure window comprising four marks and zero filled pre-departure windows. The [implementation record](implementation.md) documents the correction that broadened the same-tag overlap screen to the frozen rule. The before and after private case exports were byte-identical.
