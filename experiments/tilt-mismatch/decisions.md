# T-1329 · Decisions in order

1. [Plan at 8864d3d](https://github.com/SeiOkami/whales2human/blob/8864d3d847e1adfc806a87d22db69e158be75332/experiments/tilt-mismatch/plan.md).
   No reserved encounters. I inspected the previously reported outcomes,
   reader and source metadata and counted possible references before the plan.
   [Draft #1329](https://github.com/DenisSergeevitch/whales2human/pull/1329)
   opened with that commit only.
2. [Code at 6a1e0594a](https://github.com/SeiOkami/whales2human/commit/6a1e0594a).
   Development gave 75 scores on six dates. All four dates with ≥5 cases
   got worse. C → C+M squared error .150897 → .159625, saving −.008728
   (delete-date SE .009066), versus 903/999 rotations at least as good.
   The coefficient was positive but the forecast failed. Of 1,575 incoming
   labels, 955 lacked the required reference, 6 failed prefix rules,
   467 failed overlap checks, 7 lacked history and 65 lost to spacing or
   reference reuse. Three unique alternate-tag links on two dates favored
   M in the aggregate on each. These links reuse the test timings and
   fall on dates with disputed roles. They cannot rescue the prediction.
3. Freeze unchanged for the five later dates. The development failure
   stands regardless of later performance. Check the support threshold
   even if the later scores look favorable. Verify every pair and forecast
   against an independent reading of the source. Inspect the mismatch
   between declared and reconstructible click counts without changing
   selections.
4. Later gave 16 scores, C .419278 → C+M .423700. Only 100b supplied
   five or more (one qualifying date against three required). Inconclusive.
   Independent reconstruction agreed on all 91 line pairs and forecasts.
5. Post hoc source check, after seeing that all three linked cases
   individually favored M. Can we also find B's earlier reference as a
   nonwearer call on A's tag? For each linked A use the same T-244 offset,
   ±100 ms and equal count with every gap within 2 ms. Require complete,
   positive gaps and only one candidate. Inspect both label directions,
   competing marks within 2 ms and the difference in the two onset
   residuals. Compare ±1…10 s displaced clocks. This is a consistency
   check on three cases with favorable errors, never another test set.
   Also count rows with inconsistent click counts, whether any scored
   opening uses them and how much movement preceded the three cues.
   No refitting or change to the forecast.
6. Only 2518/2519 on 090b matched in both directions with complete
   gap slots, on 090a lines 2231/2232. The two residuals differ by 0.5 ms.
   Line 3608 has a stray ICI40 (see [#446](../../theories/current/audience-identity.md)),
   and 2364 lacked a matching view. Line 396, a 54-click series, was B
   for 397. Now check the one strict pair with a marker separate from
   the gaps. Before inspecting its IPIs, use the [#747](../../theories/current/pair-voice.md)
   rule on the four views. Take the mean of the two view medians for
   each call and check which published signature is closer (090a 3.458,
   090b 3.342 ms). This is post hoc and reuses the same encounter.
   Also report the error contrast excluding any pair with inconsistent
   gap slots, holding all predictions fixed.
7. Both view averages were closer to 090b. The pulse difference points
   in the direction of the credits but assignment remains unresolved.
   The earlier forecast still lost .008159 after omitting the two pairs
   with inconsistent slots. Using just the declared gaps also supports
   a reciprocal timing match for 3607/3608. The strict check flags a
   data inconsistency, not a refutation of that link. Stop here. These
   labels cannot provide independent confirmation. See the
   [report](../../theories/failed/tilt-mismatch.md) for all comparisons.
