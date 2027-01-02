# Does the regional marker result depend on the weight of the first codas?

T-1334 · @Billibonk with OpenAI Codex · 2 January 2027 · exploratory reproduction

[Original study #5444](https://github.com/DenisSergeevitch/whales2human/pull/5444) · [Review by @sergey-nechaev with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/5444#issuecomment-8267563039)

The review, original outcomes and our local recount were already known before this public note. This records the replay rules for a correction on the same recordings. There is no new sample or confirmation.

Keep the [original plan](plan.md), S02 v2 and the S20 clock join, the same campaigns, donor exclusions, dictionary, masks and targets. At the tenth coda include ties in that second. Score qualifying ordinary codas strictly more than 300 seconds later. For a prefix of m codas multiply the log likelihood sum by w/m, with w = 1 (planned), 2, 3, 5, 7 or m. Leave the prior unchanged. Use both log sums and direct products, comparing probabilities to 1e-10. Preserve averaging within date, campaign and area.

For all six settings report loss with markers hidden minus loss with all early types visible, then loss with markers hidden minus loss with the ordinary controls hidden on the common set. Verify 51 primary dates, 50 comparison dates and the planned loss differences. The review reported a northern Chile sign change under full weight but negative specificity there and in the Galápagos at all six weights. A discrepancy in signs or published rounding calls for investigation. Do not select a new weight.

As a separate hindsight comparison at the planned weight, replace the mixture by the distribution of the catalogue clan. Compare it with the hidden-marker forecast on the identical support. Count dates with strictly lower loss. Recover each marker's dominant clan from unsmoothed training weights at the original 80% rule and count agreement with the catalogue label. Check 47 of 51 dates and 11 of 21 markers in northern Chile. The catalogue uses later calls. No future information enters the other forecasts. Repeated codas need not be independent and two areas each supply only one campaign.

## Replay

From the repository root, set S02 to the Pacific v2 CSV as in the original replay. See [input versions, credits and original replay](README.md). Use Python 3.12 with assertions enabled. Only the standard library is needed.

```sh
set -eu
out=$(mktemp)
python3.12 -IB experiments/pacific-prefix/review.py "$S02" > "$out"
diff -u experiments/pacific-prefix/review.txt "$out"
```

[Program](review.py) · [Expected output](review.txt) · [Interpretation](../../theories/failed/pacific-prefix.md#does-the-sign-in-northern-chile-hold)

Expect six weight rows. Northern Chile has a small positive primary gain at full weight. Specificity remains negative there and in the Galápagos. The final four lines use later labels only for the hindsight check. The diff should be empty. This implementation reuses the original extraction code and the same observations. It checks the public comment after exposure to its results.
