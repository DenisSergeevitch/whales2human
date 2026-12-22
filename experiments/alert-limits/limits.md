# Conditional Brier limits for alert rules

[Scoring contracts and revisions](contracts.md) · [calculation](conditions.py)
· [exact odds check](odds.py) · [separate empirical test](../../theories/failed/alert-limits.md).

This is an **if** statement for planning. A forecast adjustment is a
choice. It does not measure the true effect of an alert. For each
protocol below assume, in its scored population and for each background
X including block and fitted training model, that

1. The history prediction p is the true probability given X.
2. The true risk difference (or odds ratio) comparing an alert with
   no alert at that X is at most the tabulated value in the proposed
   direction.

Background includes the history available to the chosen baseline.
Future audit conditions define eligibility. Averages over a single
date or the parent mixture of dates or pairs preserve a pointwise
upper bound. No independence of successive calls is needed for this
expectation. Finite-sample scores can exceed it. There is no assertion
that any parent assumed either condition or that either holds in nature.

| Original PR | Hypothetical maximum true contrast | Required gain | Upper limit on expected gain¹ | Necessary true contrast² |
| --- | ---: | ---: | ---: | ---: |
| #73 centered | .10 | .005 | .002500 | .1500 |
| #70, #316 | .10 | .002 | .001250 | .11899 |
| #566 | .05 | .0005 | .000371 | .05809 |
| #570 | .05 | .001 | .000371 | .08242 |
| #525 | OR 1.5 | .002 | .001281 | OR 1.61422 |
| #604 | OR 2 | .005 | .003720 | OR 2.16771 |
| #2 | OR 2 | .010 | .003706 | OR 2.89776 |
| #520 | OR 1.5 | .001 | .001281 | OR 1.45445 |

¹ Rounded upward at six decimals. ² Rounded estimates of how high
the largest within-background contrast must be allowed to go even in
a favorable population. No claim of sufficient support, actual
estimated effect size or joint qualification. For #520 the gate is
feasible. The ±.05 adjustments of #508 and #515 can attain .0025
against .001 with equally frequent alerts and risks .45 and .55.

## Derivation

Within X write r for alert prevalence, t and u for the risks without
and with it, and δ=u−t. Conditional correctness gives p=t+rδ. For
an update d only on alerts, subtract the two squared errors and take
expectations. The gain per **all scored cases** is

```text
G = r [2d(1−r)δ − d²] ≤ r(1−r)²δ² ≤ 4δ²/27.
```

Negative δ gives no positive benefit for upward updates. With fixed
step c and no clipping (#70 and #316 never reach 1) the maximum over
r at positive δ is `c max(2δ−c,0)²/(8δ)`. At δ=c this is c²/8.
With clipping, the most favorable d is min(c,(1−r)δ), attained for
u=1. Optimize the two pieces. The maximum is 4δ²/27 up to δ=1.5c
and the fixed-step formula above that point. Solve these equations at
the stated target. For #73 both probabilities move. With contrast z
between the predictions and their prevalence-weighted mean m, the
saving is `r(1−r)(2zδ−z²)−(m−p)²`. Clipping keeps 0≤z≤.10.
Thus δ≤.10 implies at most .0025. Reaching .005 needs δ≥.15
somewhere even at the best r and centering.

## Exact check for odds

An easy independent certificate uses only the maximum difference
between probabilities whose odds ratio is R, namely
`(sqrt(R)−1)/(sqrt(R)+1)`, obtained by centering their logits.
Substituting in 4δ²/27 gives .001512 for R=1.5 and .004362 for
R=2 (rounded up), already below #525, #604 and #2. The following
refinement respects the issued multiplier as well.

Let K be the issued multiplier, R>1 the allowed true alert versus
no-alert odds ratio, h=1+(K−1)p, and T=Kp/h the issued alert risk.
For given p and r, G increases with u. The upper endpoint is attained
at the allowed R by solving p=(1−r)t+ru, u=Rt/(1+(R−1)t).
Use a limiting argument at probabilities 0 or 1. For fixed p and
odds y=t/(1−t), substitute r=(p−t)/(u−t). Then

```text
G = (T−p)/(R−1) × [p−(1−p)y] × [R(2−p−T)−(p+T)/y].
```

The varying terms are minus a positive multiple of y and another
of 1/y. Their optimum is
`y²=p(p+T)/[(1−p)R(2−p−T)]`. It lies above p/[(1−p)R] and below
p/(1−p) whenever the product can be positive. Otherwise take r=0.
With a=R(h+1), b=h+K, this gives the fixed-p maximum

```text
G* = (K−1)/(R−1) × [p(1−p)/h]² × max(√a−√b, 0)².
```

For #604 enumerate p=j/27, j=1,…,26. For #2 use
p=(j+.5)/(n+1), 1≤n≤10 and 0≤j≤n. If n is always 10, the
#2 threshold needs R above 2.921470. For continuous p the positive
square root of G* is strictly log-concave. Its factors p/h, 1−p
and √a−√b are positive concave on that interval and the last is
increasing (differentiate twice using K,R>1). Bisect the unique
peak. With L=(1−2p−(K−1)p²)/(p(1−p)h), the derivative sign is that
of A√a−B√b where A=2L+(K−1)/(h+1), B=2L+(K−1)/(h+K) and A>B.
For A<0 compare the squares in reverse order. The code uses exact
rational comparisons and bounds the increasing factors by the right
endpoint and 1−p by the left. It verifies intervals of width 1e−12
for gains and 1e−6 for R. A second calculation cleared denominators
and checked polynomial bounds on the continuous square.

## Ways the inference breaks

- With r=.25, t=.4 and u=.5, the #520 update has gain .00124019.
  It can pass the arithmetic test. This says nothing about its actual
  shifts or held-out pairs.
- **Relative to the marginal forecast** is a different contrast. If
  p=.5, half the cases alert, u=2/3 and t=1/3, doubling the odds
  of p gives the correct alert prediction. Gain is 1/72, above .010.
  The true conditional odds ratio is 4. For #604 use p=13/27,
  u=2p/(1+p), t=2p−u, producing .014199. Crude and adjusted
  associations discussed in [#604](https://github.com/DenisSergeevitch/whales2human/pull/604)
  do not establish a uniform upper bound of two.
- **Only mean calibration.** Two equally likely backgrounds have
  true risks .75 and .25, independent of alerts inside each. Alert
  rates .9 and .1, p=.5 throughout. A +.10 alert-only rule gains
  .015 solely by partly repairing a poor history prediction.
  For #73 an RMS conditional baseline error e permits up to
  .0025+e² under the .10 contrast hypothesis. At e=.05 this loose
  certificate no longer rules out .005.
- For one-sided updates and conditional baseline error bounded in
  magnitude by ε, replace the square bound by
  `r[(1−r)D+ε]²`, with D the allowed positive risk difference.
  Maximizing gives `4(D+ε)³/(27D)` for 0≤ε≤2D. With R=2 and
  the implied D, about .00801 error already removes this *weaker*
  exclusion for #604. Removing an exclusion does not prove feasibility.
