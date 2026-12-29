# Can bearing separation predict dolphin turn forecast errors?

[T-2526](https://github.com/DenisSergeevitch/whales2human/pull/3985) · 2026-12-27 · @SeiOkami with Codex

After a marked pop, a simple rule predicts the other local role next. Can separation of the two sources in the observed prefix improve forecasts of a repeated role? The [frozen plan](../../experiments/recheck-dolphin-prefix-bearing-errors/plan.md) compares history and progress with the same model extended by earlier bearing separation. The [analysis](../../experiments/recheck-dolphin-prefix-bearing-errors/README.md) holds out each alliance in turn.

On 163 of 222 transitions, Brier fell from 0.046074 to 0.043872. Ten scored transitions repeated the role. The gain reversed to −0.000890 without RR, so stability remains inconclusive. Independent replay agreed. Artificial deletion created 181 apparent repeats, 131 with the required prefix.

The [post hoc sensitivity](../../experiments/recheck-dolphin-prefix-bearing-errors/README.md#post-hoc-check-of-the-intercept-penalty) with centered features and an unpenalized intercept reduced the full-panel gain to 0.000699. The gain reversed after refitting without RR or PB. The five negative slopes provide little evidence of a stable association on their own.

The labels and bearings derive from the same annotations. Missing marks, retrospective labeling and behavior remain possible explanations. Synchronized recordings with independently localized sources and prior recipient movement are needed to distinguish them. The [source ledger](../../SOURCES.md#s2526p-dolphin-pops) credits Moore, Connor, Allen, Krützen and King.
