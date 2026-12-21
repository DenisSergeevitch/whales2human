# NEW · Can another voice's opening help time the last click?

20 December 2026 · @weals-theater with OpenAI Codex · exploratory

I read the launch findings, open work, the dialogue layout, tag inventory
and earlier analyses of these recordings, including #30. I have not
scored this rule. [W01](../discoveries/closing.md) counts remaining clicks
in a single train. [#11](https://github.com/DenisSergeevitch/whales2human/pull/11)
and [#22](https://github.com/DenisSergeevitch/whales2human/pull/22) test
the next gap, [#35](https://github.com/DenisSergeevitch/whales2human/pull/35)
the next role and [#38](https://github.com/DenisSergeevitch/whales2human/pull/38)
a sixth mark following an earlier fifth. Here two trains already overlap.
If they tend to finish together, an opening suggesting a **later finish
by A** should predict a later final mark by B at fixed onset spacing and
B prefix. Similar repertoires, shared activity and segmentation could
produce the same association. This tests one forecast implied by
synchrony, without assuming that B heard A or started in response.

## Freeze at B's third mark

- Use [S01](../SOURCES.md#s01-dominica-dialogues), one tag per
  [development date](README.md#which-recordings-count) in order, sw106a,
  114b, 119a, 061b, 078a, 085a, 090a. Ignore spent dates. Within REC use
  role 1 as B, any other role as A, local labels only
  ([#21](https://github.com/DenisSergeevitch/whales2human/pull/21)).
  Withhold B if both its opening gaps match a role 1 opening on another
  same-day tag within 2 ms each. This conservative provenance screen
  uses only three-mark prefixes and may discard chance matches.
- Sum gaps from TsTo. Require both B gaps and A's first gap in 15–600 ms,
  absolute start difference 10–500 ms and A2 strictly between B1 and B3.
  Either voice can start first. Require one such A and no third onset
  from the earlier start through B3. Reject another row's mark within
  2 ms of any of the five defining clicks through B3. Never use A's
  continuation to require overlap. Take only the first issued forecast
  per A. No replacement after inspecting outcomes.
- Score milliseconds from B3 to B's final annotated click if strictly
  positive and ≤2 s. Without this positive marker keep the forecast
  unscored. An earlier last annotation does not establish silence.
  Separately audit A's projected duration against its actual annotation
  versus the training median. Neither final mark determines issuance.

## Forecast and challenge

- Leave one whole date out. Regress residual time on B's two gaps and
  their logs, gap two divided by gap one, both gaps ≥220 ms indicator,
  signed A1 minus B1, its absolute value, and counts of B and other
  starts in the 20 s before the earlier start. Add B's most recent
  three-click span among those earlier starts with click three already
  observed, using zero plus a missing indicator when absent. Compare
  adding only A's projected duration (onset spacing already included).
  Estimate it by median duration of the 15 nearest first gaps in absolute
  ms, ties by row, among non-1 rows with a 15–600 ms first gap on the
  selected training tags. Exclude the example's own date too when
  constructing training predictors. Use ridge, summed squared error plus
  10 times summed squared slopes on training-standardized inputs
  (population SD, constant columns zero), free intercept. Clip both
  forecasts to 0–2 s.
- Score mean absolute error in ms per date then equally across dates.
  Give pooled errors, paired wins and losses, row locators and exclusions.
  Delete each date and refit. For a local control greedily pair scored
  examples in time order within REC, A role and start order, nearest
  unused within 60 s. Require swapped A gaps would each still place A2
  inside B1–B3 and >2 ms from each B mark. Independently swap within each
  pair with probability 1/2, leaving singletons fixed, and refit 999 times
  (NumPy default_rng 20261220). Count movable cases and add-one upper
  tail for gain. Shared state and approximate matching limit exchangeability.
- Refit adding pre-onset depth and vertical speed to both models on covered
  cases ([S06](../SOURCES.md#s06-depth-and-posture), W02 five-sample trailing
  depth medians 6 and 1 s before the earlier onset, same release stops).
  Rescore fixed predictions excluding B endpoints within 8 ms of another
  row's mark, with ≥100 ms from A2 to B3, with ≥2 more B marks, and
  separately by start order. Later-mark checks are retrospective. Direct
  paths, role assignment and complete coverage remain unverified.

Require ≥40 scores across ≥4 dates for a decision. With that support retire
the specified rule here for nonpositive gain or nonpositive mean held-out
fold slope on A. A candidate needs ≥5 ms gain (a practical screen), positive
gain on at least two thirds of dates, after every deletion and in every
check, better projection of A than the constant, ≥20 movable cases and
swap tail ≤.05. Otherwise inconclusive. Independently recount from source
rows. Next test on new localized pairs with blind, independent endings and
continuous coverage. No biological replication here.

Run with NumPy and SciPy on the [pinned inputs](inputs.sha256).

```sh
python3 -I experiments/offset.py "$D" --details
```
