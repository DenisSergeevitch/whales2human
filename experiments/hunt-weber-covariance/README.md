# Covariance-aware hunting-click interval scaling

[The frozen plan](plan.md) reanalyzes T-1842's S429C click-time table. It uses only tag and elapsed click time, not site labels, depth, source attribution, or a receiver. The original score and comparisons remain visible in [T-1842](../../theories/current/hunt-weber.md).

## Replay

Retrieve `clall.txt` from the pinned [S429C source](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), revision `f35af43`, and verify SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. The source ledger permits local analysis only; it identifies no separate data license. Keep the input and generated per-tag audit file outside the public tree. With `D` set to the private directory containing `clall.txt`, run from the repository root:

```sh
python -I experiments/hunt-weber-covariance/score.py "$D/clall.txt"
python -I experiments/hunt-weber-covariance/check.py "$D/clall.txt"
python -I experiments/hunt-weber-covariance/posthoc.py "$D/clall.txt"
python -I experiments/hunt-weber-covariance/review_diagnostic.py "$D/clall.txt"
```

The scorer first runs the planted check and then writes aggregate results. It also writes `hunt-weber-covariance-tags.tsv` beside the input; that tag-level diagnostic is private and must not be published. The checker independently parses the quoted whitespace table's named `tag` and `sss` fields and skips the extra leading row field.

## Result and limit

The primary run has 150 tags and 7,559,858 clicks. All 32 sonar-exposed IDs in the published #1953 list are present. There are 10,425 nonpositive gaps; windows containing them fail the frozen all-13-gaps `[0.1,4] s` eligibility rule. Of 7,557,908 candidate windows, 3,913,250 pass (51.78%). 144 tags meet the four-bin, 1.6-fold support rule.

On that support, SD of all eligible local gap residuals `u` has mean slope beta `0.4882` (tag-bootstrap 95% `0.3768–0.6047`); SD of neighbor innovation `e` on the narrower intersection of centers with two same-bin neighbors has beta `0.4065` (`0.2461–0.5744`). Their paired difference is `+0.0817` (`−0.0175–+0.1794`). Because the center sets differ, the gap cannot be assigned to covariance alone. Ten candidate scale bins have `q <= 0`, failing the plan's gate; the result is **inconclusive**. The estimates are descriptive under the frozen rule and do not meet the plan's Weber-compatibility criterion.

The post-score alternatives are in [results/posthoc.txt](results/posthoc.txt); they do not change the frozen gate or decision. Requiring both `u` and `e` to have at least 60 centers leaves 139 tags (difference `+0.0896`, 95% `−0.0086–+0.1863`); omitting the 32 listed sonar-exposed tags leaves 107 (`+0.1278`, `+0.0080–+0.2477`). Allowing literal valid neighbors across scale bins gives `+0.1137` (`+0.0352–+0.1846`). Same-center alternatives give `+0.0557` with same-bin neighbors and `+0.1150` with literal neighbors. Direct selected triplets, without the q approximation, give beta `0.4682` vs `0.4397`, difference `+0.0285` (`−0.0602–+0.1126`); omitting the 32 listed tags gives `−0.0250` (`−0.1348–+0.0806`). None clears the plan's `+0.20` threshold. Matching centers alone does not remove dependence or make the SDs identical quantities.

The q identity uses lag estimates with different effective denominators and can be nonpositive without nonpositive observed innovation variance: all 10 failed-q bins had positive direct Var(e), including two from the listed sonar tags. The selected-bin approximation error `abs(Var(e)-q*Var(u))/max(Var(e),q*Var(u))` has median `0.282`, p95 `0.868`, max `0.998` over 1,436 fitted bins. The circular planted identity check does not exercise this real-data gate. Date-cluster bootstrap resamples the 105 `YY_DDD` dates, preserving tags within each sampled date; the primary upper endpoint is `+0.184` and omit32 lower endpoint is `−0.013`. The 144 tags include `sw19_248a/b`, two tags for one whale. Tags may share whales and emitted-click source is unknown.

Run history: `17b45d6e6` initially omitted a `bad_bins` return field and stopped with a KeyError before real fitted scores; `9b868e8d2` fixed that. The checker initially counted windows after scale-bin filtering; `b2ea81e6` moved the counter before that filter. Corrected counts match the independent named-field parser. All #2281 sensitivity models use locally centered `u`; only the separate T-1842 SD/MAD comparison uses raw gaps.

Omitting the two previously named tags `sw19_241a/b` leaves 142 fitted tags (beta `0.4919`, `0.3792–0.6114`; paired difference `+0.0787`, `−0.0218–+0.1776`). Omitting all 32 sonar-exposed tags leaves 112 fitted tags (beta `0.4872`, `0.3507–0.6268`; paired difference `+0.1176`, `−0.0035–+0.2340`). These are same-source sensitivities, not independent confirmation. Tags can include repeated views of one whale, including `sw19_248a/b`; emitted-click source is unknown. No causal or whale-level timing claim follows.

The independent text parser matches the primary counts and estimates to better than `1e-15`. Prior exposure includes T-1842 and other S429C timing analyses; all results are exploratory. No raw source rows are included.
