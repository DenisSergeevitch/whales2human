# Recorded outputs

Copied verbatim from the terminal, 25 December 2026, on the commit that adds `score.py` and `check.py` (scored once).

**26 December 2026.** The same outputs are now saved unedited: [score.txt](score.txt), [check.txt](check.txt), [diag.txt](diag.txt) and [check_posthoc.txt](check_posthoc.txt), each made with `python3 -I experiments/slowdown-heldout/NAME.py "$D" > NAME.txt`. The four blocks below equal those files byte for byte. A fifth, [posthoc_split.txt](posthoc_split.txt), was added after an independent review, and a sixth, [posthoc_regions.txt](posthoc_regions.txt), after a second check (last two sections).

## `python3 -I experiments/slowdown-heldout/score.py <data-dir>`

```text
checksums verified
S02 dev: rows 24237, kept 23429, excluded {'clicks outside 3-10': 808, 'missing or non-positive gap': 0}
S28V 2019-20: rows 6181, kept 6086, excluded {'clicks outside 3-10': 92, 'missing or non-positive gap': 3}
S782M: 412 contaminated rows dropped
S782M clean: rows 4879, kept 4878, excluded {'clicks outside 3-10': 0, 'missing or non-positive gap': 1}
  dev S02: opportunities 78530, codas 23429, ends 22965, S=1 7993; in-sample bits/coda R2 2.52664, W 2.49002, C 2.52554

== PRIMARY (ratio 2, ridge 1, outcome: ends at this click, k=3..9)
S28V 2019-20: codas 6086, opps 21347, ends 5931, S=1 236 (ending 82), clusters 55 | R2 2.47332 W 2.43459 C 2.48153 | gain +0.03873 (+1.57%) CI +0.01700 to +0.06191 | coda-weighted +0.02024 | omit-one +0.03426 to +0.04130 | won/lost 31/24
   alt clusters (35): gain +0.03365 CI +0.00924 to +0.05721
   S=1 clicks: observed end 0.347, R2 mean p 0.326, W mean p 0.412; S=0: observed 0.277, R2 0.301, W 0.306
   coda-weighted gain by place: ANT n=192 -0.0924, CAR n=2 +0.1671, DOM n=1537 +0.0801, GRN n=369 +0.0482, GUA n=198 +0.0190, MAR n=1522 -0.0218, MNT n=217 +0.0946, SLU n=1380 -0.0402, STK n=125 +0.1085, STV n=544 +0.0929
S782M: codas 4878, opps 11713, ends 4857, S=1 3341 (ending 2343), clusters 114 | R2 2.34206 W 2.46594 C 2.34858 | gain -0.12389 (-5.29%) CI -0.17745 to -0.06867 | coda-weighted -0.17873 | omit-one -0.13108 to -0.11802 | won/lost 32/82
   alt clusters (87): gain -0.08262 CI -0.14711 to -0.01751
   S=1 clicks: observed end 0.701, R2 mean p 0.248, W mean p 0.323; S=0: observed 0.300, R2 0.197, W 0.173
   coda-weighted gain by place: BAL n=2579 -0.0395, HEL n=2299 -0.3349

VERDICT (frozen rule): INCONCLUSIVE

-- sensitivities (do not decide the verdict)
ridge 0.1: S28V 2019-20 gain +0.03820; S782M gain -0.12922
ridge 10.0: S28V 2019-20 gain +0.04083; S782M gain -0.09174
ratio 1.5: S28V 2019-20 gain +0.05668; S782M gain +0.02941
ratio 3.0: S28V 2019-20 gain +0.02396; S782M gain -0.13126
  dev S02: opportunities 73675, codas 23429, ends 53541, S=1 7173; in-sample bits/coda R2 2.39037, W 2.38090

== SECONDARY outcome: at most two more clicks, k=3..7
S28V 2019-20: codas 6086, opps 20107, ends 16146, S=1 232 (ending 227), clusters 55 | R2 2.46384 W 2.44086 | gain +0.02298 (+0.93%) CI +0.00798 to +0.03794 | coda-weighted +0.01005 | omit-one +0.02030 to +0.02584 | won/lost 31/24
   alt clusters (35): gain +0.02134 CI +0.00546 to +0.03631
   S=1 clicks: observed end 0.978, R2 mean p 0.806, W mean p 0.861; S=0: observed 0.801, R2 0.740, W 0.741
   coda-weighted gain by place: ANT n=192 -0.0548, CAR n=2 +0.1084, DOM n=1537 +0.0596, GRN n=369 -0.0184, GUA n=198 -0.0012, MAR n=1522 -0.0064, MNT n=217 +0.0541, SLU n=1380 -0.0297, STK n=125 +0.0446, STV n=544 +0.0375
S782M: codas 4878, opps 11477, ends 10251, S=1 3283 (ending 2949), clusters 114 | R2 1.49617 W 1.51107 | gain -0.01491 (-1.00%) CI -0.02685 to -0.00328 | coda-weighted -0.02301 | omit-one -0.01725 to -0.01330 | won/lost 40/74
   alt clusters (87): gain -0.00676 CI -0.02000 to +0.00644
   S=1 clicks: observed end 0.898, R2 mean p 0.777, W mean p 0.831; S=0: observed 0.891, R2 0.620, W 0.605
   coda-weighted gain by place: BAL n=2579 +0.0055, HEL n=2299 -0.0550
```

In the secondary block the label `ends` counts opportunities with at most two more clicks, not coda ends.

## `python3 -I experiments/slowdown-heldout/check.py <data-dir>`

```text
codas: S02 23429, S28V 2019-20 6086, S782M 4878
S28V 2019-20: codas 6086, opportunities 21347, groups 55, R2 2.47332, W 2.43459, gain +0.03873 (+1.57%), 95% CI +0.01700 to +0.06191
S782M: codas 4878, opportunities 11713, groups 114, R2 2.34206, W 2.46594, gain -0.12389 (-5.29%), 95% CI -0.17745 to -0.06867
recount verdict: INCONCLUSIVE
```

## Post hoc: `python3 -I experiments/slowdown-heldout/diag.py <data-dir>`

Written and run after the frozen score above. It does not change the verdict.

**Correction, 26 December 2026.** The value printed as "S alone" breaks ties by click number, the rival's own feature. With ties averaged S alone gives 0.502 (S28V) and 0.668 (S782M), see [posthoc_split.txt](posthoc_split.txt). The block shows what the program printed.

```text
checksums verified
S02 dev: rows 24237, kept 23429, excluded {'clicks outside 3-10': 808, 'missing or non-positive gap': 0}
S28V 2019-20: rows 6181, kept 6086, excluded {'clicks outside 3-10': 92, 'missing or non-positive gap': 3}
S782M: 412 contaminated rows dropped
S782M clean: rows 4879, kept 4878, excluded {'clicks outside 3-10': 0, 'missing or non-positive gap': 1}

== S28V 2019-20
AUC frozen: R2 0.8122, W 0.8155; S alone 0.7900
local 5-fold fit: R2 1.85053, gain -0.00482 (-0.26%), CI -0.01119 to +0.00050
frozen slopes, intercept refitted on other folds: R2 2.47828, gain +0.04627 (+1.87%), CI +0.02281 to +0.07019
frozen W coefficient on S (standardised): +0.4255

== S782M
AUC frozen: R2 0.7466, W 0.6883; S alone 0.7902
local 5-fold fit: R2 0.92685, gain +0.00279 (+0.30%), CI +0.00011 to +0.00602
frozen slopes, intercept refitted on other folds: R2 1.92555, gain -0.12956 (-6.73%), CI -0.16949 to -0.08973
frozen W coefficient on S (standardised): +0.4255
  BAL S=0: opportunities 4156, end rate 0.392
  BAL S=1: opportunities 962, end rate 0.984
  HEL S=0: opportunities 4216, end rate 0.210
  HEL S=1: opportunities 2379, end rate 0.587

S02 dev: end rate S=1 0.516 (n 7993), S=0 0.267
```

## Post hoc after review: `python3 -I experiments/slowdown-heldout/check_posthoc.py <data-dir>`

A blind review noted that nothing separately written checked `diag.py`, and that its folds by group let one social unit sit in both training and test folds. `check_posthoc.py` builds on `check.py`'s loader, features and L-BFGS fit, not on `score.py`. It repeats the within-ocean fits with folds by group and adds folds by social unit. The block above is unchanged.

```text
S28V 2019-20 rows 6181: 1-2 clicks 0, 11-12 clicks 92, 10 clicks (ending never scored) 156
S782M clean rows 4879: 10 clicks (ending never scored) 21

== S28V 2019-20: codas 6086, groups 55, units 35
  local fit, folds by group: R2 1.88441, gain -0.01014 (-0.54%), CI -0.02212 to -0.00141 [-1.17% to -0.07%] -> plan rule: RIVAL EXPLAINS
  frozen slopes + local intercept, folds by group: R2 2.47828, gain +0.04627 (+1.87%), CI +0.02281 to +0.07019 [+0.92% to +2.83%] -> plan rule: PASS
  local fit, folds by social unit: R2 1.98036, gain -0.01419 (-0.72%), CI -0.03059 to -0.00321 [-1.54% to -0.16%] -> plan rule: RIVAL EXPLAINS
  frozen slopes + local intercept, folds by social unit: R2 2.53200, gain +0.05821 (+2.30%), CI +0.03340 to +0.08332 [+1.32% to +3.29%] -> plan rule: PASS

== S782M: codas 4878, groups 114, units 87
  local fit, folds by group: R2 0.92685, gain +0.00279 (+0.30%), CI +0.00011 to +0.00602 [+0.01% to +0.65%] -> plan rule: RIVAL EXPLAINS
  frozen slopes + local intercept, folds by group: R2 1.92555, gain -0.12956 (-6.73%), CI -0.16949 to -0.08973 [-8.80% to -4.66%] -> plan rule: RIVAL EXPLAINS
  local fit, folds by social unit: R2 0.92989, gain +0.00186 (+0.20%), CI -0.00096 to +0.00488 [-0.10% to +0.52%] -> plan rule: RIVAL EXPLAINS
  frozen slopes + local intercept, folds by social unit: R2 1.92780, gain -0.12854 (-6.67%), CI -0.16864 to -0.08863 [-8.75% to -4.60%] -> plan rule: RIVAL EXPLAINS
```

**One mismatch with `diag.py`, explained.** The S28V local fit by group gives R2 1.88441 and gain −0.01014 here, against 1.85053 and −0.00482 in `diag.py`. The folds, features and fitted coefficients are identical; we checked each with scratch scripts kept outside the repository. The difference: `score.py` and `diag.py` clip probabilities to [10⁻¹², 1 − 10⁻¹²], so no single forecast can cost more than 39.9 bits. `check.py` does not clip. In fold 4 of the S28V local fit, five held-out opportunities got near-certain wrong forecasts (up to 112.7 bits under R2 and 115.9 under W\*). The clip caps them. (26 December: all five sit in three codas with an impossible gap of 0.2 to 2.4 microseconds, see [posthoc_split.txt](posthoc_split.txt).) On the frozen primary numbers both programs agree to five decimals, so there the clip makes no visible difference. Both versions of the local fit give "rival explains" by the plan's rule.

## Post hoc after an independent review: `python3 -I experiments/slowdown-heldout/posthoc_split.py <data-dir>`

Added 26 December 2026. Output: [posthoc_split.txt](posthoc_split.txt). It is built on `check.py` and does not change the frozen verdict. It splits the frozen gain into clicks with and without a slowdown, scores the same W\* with the flag switched off, averages ties in the area under the curve, and repeats the main numbers without three corrupt codas, with the penalty read literally, without repeated S02 rows and over 30 other fold draws.

## Post hoc, by region: `python3 -I experiments/slowdown-heldout/posthoc_regions.py <data-dir>`

Added 26 December 2026 after a second check. Output: [posthoc_regions.txt](posthoc_regions.txt). The same split of the frozen gain for each region, the main clicks of the two Mediterranean regions, and fits inside each of those two.
