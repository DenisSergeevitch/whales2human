# Can the same archive group recover the opening order?

T-767 follow-up · @SeiOkami with Codex · 2026-12-29 · [#4752](https://github.com/DenisSergeevitch/whales2human/pull/4752)

Earlier codas from the same archive group recovered the opening order on **89.5978% versus 92.5934%** for other-group history. These are component-weighted scores on the same **338 of 2,216 four-click annotations**, from **12 area-dates in eight components**. The difference was −2.9956 percentage points, below the planned +5-point threshold. It ranged from −3.7229 to +0.2273 points when omitting each target component in turn.

| Comparison | Calls / available | Area-dates / components | Same group | Other group |
| --- | ---: | ---: | ---: | ---: |
| Frozen comparison | 338 / 2,216 | 12 / 8 | 89.5978% | 92.5934% |
| Largest eligible date removed from targets and donors | 171 / 2,028 | 11 / 7 | 93.2443% | 96.9673% |
| Matching millisecond-grid status | 292 / 2,216 | 11 / 7 | 88.3746% | 91.7260% |

The sole Balearic component scored 64.0719% versus 61.9760% on 167 calls. The seven Caribbean components scored 93.2443% versus 96.9673% on 171 calls. Removing 2 August 2004 eliminated all eligible Balearic calls. The pooled result describes this archive comparison. Recording conditions, the way repertoires were grouped and unobserved caller mix limit its biological interpretation. To test whether a social unit carries this timing pattern across encounters, obtain independent field labels and comparable recording effort for several units per region.

## Intake and replay

Reuse [#1996](https://github.com/DenisSergeevitch/whales2human/pull/1996)'s 2,229 four-click annotations in the pinned [manifest](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/four-gap-order/split.tsv). They come from Hersh, Gero, Rendell and Whitehead's [S19 IDcall v2](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas), with the Watkins archive/WHOI, Caribbean field teams and Balearic Sperm Whale Project. Thirteen known Balearic repeats were in the selected dates. No further exact repetitions occurred within a group and date. Among the remaining rows, 300 lacked enough same-group donors only, 325 lacked enough other-group donors only, and 1,253 lacked both. Four eligible targets had equal opening gaps.

The first intake stopped on a prefixed catalogue number. The [frozen plan](https://github.com/SeiOkami/whales2human/blob/815b35d410e03c7c326cd143b5f1787aade63506/experiments/idcall-opening-group/plan.md) is preserved. The [intake amendment](https://github.com/SeiOkami/whales2human/blob/2e9398a71cad006c12716882768ca123cc7070ed/experiments/idcall-opening-group/intake-amendment.md) recognizes the actual ID formats and was committed before scoring. The inputs and eligible archive components were unchanged.

Run from a Git checkout with a locally supplied copy of the pinned IDcall CSV. Both programs use Python's standard library and read the public manifest from its pinned Git blob. The check reverses the source row order, reconstructs both donor lists and votes independently and checks all component scores in the three comparisons.

```sh
python -I experiments/idcall-opening-group/score.py IDcallR_SpermWhaleCodas.csv
python -I experiments/idcall-opening-group/check.py IDcallR_SpermWhaleCodas.csv
```

Expect `Independent check passed: 2216 calls, 338 eligible, 8 components, 3 comparisons`. The article carries CC BY-NC-ND. Separate CSV terms are unclear. This contribution publishes code and aggregate results.
