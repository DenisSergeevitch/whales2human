# Does adding depth help distinguish calls on the same day?

**Mixed evidence.** Matching forecast spread recovers .002106 of the .005345 centered manual gain. Ranking improved on four of five mixed-label dates. The two accounting terms change together under scaling. Their separate signs cannot establish why the score changed.

This is an exploratory diagnostic of [#1065](README.md) on recordings
shared with [#345](../../theories/current/ship-noise-vowel-audit.md).
The [local question](residual-plan.md) preceded the residual calculation
but was committed after scoring. The covariance split followed inspection
of that calculation. No new forecast, independent encounter or causal test.

## Calculation

Use the six held-out dates of the history panels in the context audit.
The simple model includes rhythm, duration, count and previous label
information. The full model also uses local activity, movement and
orientation. The earlier centered diagnostic subtracted means per block.
Here each date contributes one mean, with one scored tag per date.
For each day and model, Brier loss equals squared mean residual plus
population variance of residuals. Subtract the loss with depth from
that without depth. Positive values favor depth.

For predictions p before and q after adding depth, and binary label y,
the centered gain equals Var(p) − Var(q) plus 2 Cov(q − p, y).
The first term measures reduced spread. The second measures whether
the update co-varies with actual labels. It is scale dependent and
does not measure ranking accuracy. A constant-label day such as 114b
necessarily gives zero covariance. Test labels enter scoring only.

| Panel and baseline | Total gain | Squared mean term | Centered gain | Spread term | Covariance term |
|---|---:|---:|---:|---:|---:|
| Manual 800 simple | .007410 | .002066 | .005345 | .006491 | −.001147 |
| Manual 800 full | −.004489 | −.001063 | −.003426 | −.000195 | −.003231 |
| Automated 693 simple | .006061 | −.000419 | .006481 | .003904 | .002577 |
| Automated 693 full | −.002178 | −.001426 | −.000752 | −.000061 | −.000690 |

Equal weights across dates. Centered gains were positive on 4/6 and
5/6 simple dates, versus 2/6 for both full comparisons. All four
centered means retained their signs on deleting any date score without
refitting. Both simple covariance terms were positive on just two dates.
Their omission ranges were −.007817 to .004093 and −.001031 to .004796.
Only the manual full covariance term stayed negative throughout.
The panels overlap. Do not treat calls or label sets as independent.

## Post hoc review check

For each date rescale the simple depth-free predictions about their mean
by SD(q)/SD(p) to match the depth model. This expands 061b by 1.065.
No clipping. This uses held-out forecast distributions and is a diagnostic
of centered error only. AUC counts ties as half a win for i versus a.
Both checks were suggested in review after the first decomposition.

| Tag | Calls | i | Total | Offset | Centered | Spread | 2 Cov | Matched gain | AUC before → after |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 061b | 358 | 151 | 0.015557 | -0.001192 | 0.016749 | -0.015455 | 0.032204 | 0.003599 | 0.955 → 0.985 |
| 078a | 69 | 37 | 0.006177 | 0.003007 | 0.003170 | 0.014829 | -0.011660 | -0.000659 | 0.886 → 0.903 |
| 085a | 191 | 64 | -0.009297 | -0.008310 | -0.000987 | 0.011630 | -0.012617 | -0.000327 | 0.850 → 0.931 |
| 090a | 132 | 62 | 0.013961 | 0.001221 | 0.012740 | 0.000205 | 0.012535 | 0.000031 | 0.812 → 0.900 |
| 106a | 22 | 2 | -0.011790 | -0.001913 | -0.009876 | 0.017466 | -0.027342 | -0.000281 | 0.850 → 0.575 |
| 114b | 28 | 0 | 0.029853 | 0.019580 | 0.010273 | 0.010273 | 0.000000 | 0.010273 | undefined |

Manual simple comparison above. Without the single-label 114b, the
matched gain is .000473 versus .004359 with depth. On 061b spread
increased and the covariance contribution was +.032204. Excluding
106a, which has only two i labels, changes mean 2 Cov to +.004093.
On 085a ranking improved while centered loss worsened. More variable
probabilities can give better ranking without lower squared error.
The script also prints diagnostics for the other three panels.

## Replay

Run the [context replay](README.md#replay) first, keeping the same shell
and output directory. Then run from the checkout root

```sh
python3 -IB experiments/depth-context/residuals.py "$out"
```

The [script](residuals.py) checks both identities on each date and prints
components, averages and deletion ranges. @alitsvin with Codex regenerated
the predictions. A separate agent recomputed the components from the
archived predictions. Next compare against a depth-free shrinkage rule
estimated entirely on training dates and test on new deployments.
