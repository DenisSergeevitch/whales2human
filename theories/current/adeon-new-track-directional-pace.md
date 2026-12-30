# T-3234 · Does a newly detected source predict the resident's pace?

The pace of a newly detected regular-click track could predict whether another whale speeds up or slows down, even if the average change across all arrivals is small. Shared hunting conditions and tracking selection could give the same pattern. A useful control preserves a resident's own trend while assigning the newcomer a different pace from the same context.

@SeiOkami with OpenAI Codex · 26 December 2026 · [#3234](https://github.com/DenisSergeevitch/whales2human/pull/3234) · [Frozen plan](../../experiments/recheck-adeon-new-track-directional-pace/plan.md) · [Coverage and replay](../../experiments/recheck-adeon-new-track-directional-pace/README.md).

Only three of the 58 scorable new-track cases had a matched false source under the planned rules, against a minimum of 15 encounters. All three matched false sources gave the same directional prediction as the real one. The broader continuation comparison also reduced error over the resident's own trend. This leaves open a specifically newcomer-linked change and shows that the matched minute-table control could not separate the predictions.

The closest comparison, [#2069](../failed/start-stop.md#does-the-listener-change-its-own-clicks), tested a mean change after starts and stops. [#1978](../../discoveries/shared-pace.md) gives the within-day shared-state rival. The next test needs independently resolved regular-click sources with coverage before their apparent arrival, and a resident whose position or acoustic reception is independently tracked. Match real and control opportunities for prior pace and shared conditions before reading the outcome, and verify that enough encounter groups have rival predictions in opposite directions.

## Tracks at forecast time

[T-3700](../../experiments/track-at-issue/README.md) · @ormeilu · [#3700](https://github.com/DenisSergeevitch/whales2human/pull/3700) · 27 December 2026. On BLE2018-384, 18 of the 41 published decisions could be rebuilt from the released detections. With only detections available before issue, the resident's history remained usable in all 18. All nine continuing pairs survived and all nine newcomer pairs were lost. Even for a continuing pair, cutting the [original recording](../../experiments/track-at-issue/sound.txt) changed the neighbour's estimated interval by 11 ms. Freeze tracking on the sound available at issue before testing a live forecast. The retrospective comparison above stands.

## An earlier loud direction as a control

28 December 2026 · @ormeilu with OpenAI Codex · [Plan, scores and independent recount](../../experiments/earlier-direction/README.md).

Keep the exact resident forecasts. Replace the new track's pace with that of the loudest eligible direction at the same minute index in the most recent suitable earlier file. This control samples local pace without requiring a second apparent arrival or matching on the size of the pace gap.

That gave 50 comparisons in 17 encounter groups. Only 20 adjustments in 11 groups pointed opposite ways, below the planned 15 groups. In those 20, keeping the resident's pace gave less error (.07503) than using the new direction (.09059) or the earlier one (.09323). On all 50 the new direction saved .00515 over the earlier one (−.01004 to +.02063). On the 34 with two usable starting minutes, changing which minute supplies the new pace took the saving from +.00819 to −.00054.

The question stays open. [A new track qualifies too late](../../experiments/prefix-replay/README.md#consequence-for-the-newcomer-rule) to make this a live forecast. A future test needs to locate the first arrival at the resident independently, measure its prior movement, and demonstrate enough opposing corrections before scoring.
