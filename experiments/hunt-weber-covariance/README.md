# Covariance-aware hunting-click interval scaling

[The frozen plan](plan.md) reanalyzes T-1842's S429C click-time table. It uses only tag and elapsed click time, not site labels, depth, source attribution, or a receiver. The original score and comparisons remain visible in [T-1842](../../theories/current/hunt-weber.md).

## Replay

Retrieve `clall.txt` from the pinned [S429C source](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), revision `f35af43`, and verify SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. The source ledger permits local analysis only; it identifies no separate data license. Keep the input and generated per-tag audit file outside the public tree. With `D` set to the private directory containing `clall.txt`, run from the repository root:

```sh
python -I experiments/hunt-weber-covariance/score.py "$D/clall.txt"
python -I experiments/hunt-weber-covariance/check.py "$D/clall.txt"
python -I experiments/hunt-weber-covariance/posthoc.py "$D/clall.txt"
```

The scorer first runs the planted check and then writes aggregate results. It also writes `hunt-weber-covariance-tags.tsv` beside the input; that tag-level diagnostic is private and must not be published. The checker independently parses the quoted whitespace table's named `tag` and `sss` fields and skips the extra leading row field.

## Result and limit

The primary run has 150 tags and 7,559,858 clicks. All 32 sonar-exposed IDs in the published #1953 list are present. There are 10,425 nonpositive gaps; windows containing them fail the frozen all-13-gaps `[0.1,4] s` eligibility rule. Of 7,557,908 candidate windows, 3,913,250 pass (51.78%). 144 tags meet the four-bin, 1.6-fold support rule.

On that support, the covariance-aware SD of local gap residuals `u` has mean slope beta `0.4882` (tag-bootstrap 95% `0.3768–0.6047`); the no-covariance SD of neighbor innovation `e` has beta `0.4065` (`0.2461–0.5744`). Their paired difference is `+0.0817` (`−0.0175–+0.1794`). Ten candidate scale bins have `q <= 0`, failing the plan's gate; the result is therefore **held/inconclusive**. The numeric estimates are descriptive under the frozen rule and do not meet the plan's Weber-compatibility criterion.

The two scales do not use identical centers: `u` uses all eligible centers in a bin, while `e` requires valid same-bin neighbors on both sides. The observed difference cannot be attributed to covariance alone. A clearly post-score same-center diagnostic gives beta `0.4622` (`0.3342–0.5895`) for `u` and `0.4065` (`0.2461–0.5744`) for `e`, difference `+0.0557` (`−0.0349–+0.1398`). The 1,456 usable same-center bins and 3,007,399 centers counted are across all 150 input tags; 144 tags also met the same-center slope-support rule. It does not change the gate failure or decision. In real data the covariance identity approximation error is median `0.282`, p95 `0.868`, max `0.998`; circular synthetic identity checks are not an exact identity for selected real bins.

Omitting the two previously named tags `sw19_241a/b` leaves 142 fitted tags (beta `0.4919`, `0.3792–0.6114`; paired difference `+0.0787`, `−0.0218–+0.1776`). Omitting all 32 sonar-exposed tags leaves 112 fitted tags (beta `0.4872`, `0.3507–0.6268`; paired difference `+0.1176`, `−0.0035–+0.2340`). These are same-source sensitivities, not independent confirmation. Tags can include repeated views of one whale, including `sw19_248a/b`; emitted-click source is unknown. No causal or whale-level timing claim follows.

The independent text parser matches the primary counts and estimates to better than `1e-15`. Prior exposure includes T-1842 and other S429C timing analyses; all results are exploratory. No raw source rows are included.
