# Checks and verbatim outputs: opening-matched wearer joining

Track / PR: [T-1297](../theories/failed/join-opening-match.md) · [#1297](https://github.com/DenisSergeevitch/whales2human/pull/1297) · Owner: @Against61.
Parent plan: [join-opening-match-plan.md](join-opening-match-plan.md) (frozen before downloading inputs, commit `b8bef347e`).
Primary scorer: [join_opening_match.py](join_opening_match.py) (committed with passing synthetic self-tests before scoring real data, commit `167f0adab`; S04 clip-jackknife risk-set fix disclosed below).
Independent blind verifier: [join_opening_match_check.py](join_opening_match_check.py) (written from the frozen plan alone by a separate agent that never read `join_opening_match.py` or its output).

## 1. Order of work and synthetic self-tests

1. Plan and SHA-256 manifest committed (`b8bef347e`) before downloading external files.
2. All 32 pinned inputs verified against `experiments/join-opening-match.sha256` (`32/32`).
3. Synthetic self-tests (`python3 -I experiments/join_opening_match.py --test`) caught one pre-scoring bug in an earlier draft (column `c2_log_g1_A` populated `log(g1_A)` when `has_c2 == 0` and `pre_c2 == 1`). Fixed before any real data was read, and strengthened Test 1 to verify byte-identical equality across all 12 `M_full` features.
4. Passing self-test output (commit `167f0adab`, before any real data was scored):

```text
Running synthetic self-tests...
  [PASS] Test 1 & 2: strict 12-feature M_full causality and exact boundary checks
  [PASS] Test 6: Newton-Raphson matches brute-force optimizer (< 1e-8)
  [World A (H_gate)] events=604, beta_post=+1.481, beta_pre=+0.369, Delta=+1.115, W_old=+0.303 vs real=+1.373 -> Supported (H_gate)
  [World B (H_shared)] events=1012, beta_post=+0.510, beta_pre=+0.235, Delta=+0.279, W_old=-0.095 vs real=+0.460 -> Supported shared-bout pattern (H_shared, fails causal gate)
  [World C (H_blind)] events=661, beta_post=+0.177, beta_pre=-0.194, Delta=+0.369, W_old=-0.083 vs real=+0.183 -> Inconclusive
  [PASS] Tests 3, 4, 5: Synthetic Worlds A, B, C behaved as specified
All self-tests passed.
```

## 2. Disclosed bug caught by independent blind verification (S04 clip jackknife)

In the first scored run (`167f0adab`), `cv_and_jackknife` left out each group by filtering pre-built risk sets (`[d for d in design if d[group_key] != g]`). On S19A (`group_key = "date"` and `"idn"`), every tag belongs to a single date and wearer group, so filtering risk sets was exact. On S04 (`group_key = "stem"`), multiple clips share a tag stratum (`sw140b` spans 6 clips, `sw143a` spans 9 clips), so filtering `design` dropped the withheld clip's events while leaving its silences inside the other clips' risk sets.

- **First S04 scored run (`167f0adab`, flawed clip jackknife):** `SE = 0.349601`, HR 95% CI `0.3650–1.4371` (`< 1.50`), clip-CV gain `-0.000906 nats/event`, `Delta_causal SE = 0.343950`, S04 transfer verdict printed as `Fails transfer`.
- **Blind verifier & corrected S04 run (rebuilding risk sets without the withheld clip's silences):** `SE = 0.711455`, HR 95% CI `0.1796–2.9209` (`>= 1.50`), clip-CV gain `-0.007496 nats/event`, `Delta_causal SE = 0.551573`, S04 transfer verdict corrected to **`Inconclusive`**.

Every point estimate, count, zero-shot gain, placebo, cluster fit, permutation p-value, and Schulz audit figure was unaffected, and S19A was bit-for-bit identical before and after the fix.

## 3. Side-by-side comparison: primary scorer vs blind independent verifier

| Quantity | Primary scorer (`join_opening_match.py`, after S04 JK fix) | Blind verifier (`join_opening_match_check.py`) | Difference |
| --- | ---: | ---: | ---: |
| **S19A** retained / events / O_any | 1002 / 959 / 262 | 1002 / 959 / 262 | exact |
| **S19A** O_post (match / mis) | 96 / 60 | 96 / 60 | exact |
| **S19A** E_own_post (match / mis) | 45.235 / 35.328 | 45.235481 / 35.327735 | 0 |
| **S19A** O_pre (match / mis) | 73 / 33 | 73 / 33 | exact |
| **S19A** E_own_pre (match / mis) | 39.622 / 15.718 | 39.621622 / 15.718244 | 0 |
| **S19A** `M_full` `beta_match_post` | +0.332511 | +0.33251143 | `< 1e-6` |
| **S19A** Date jackknife SE / LODO gain | 0.190841 / +0.000018 | 0.19084086 / +0.00001753 | `< 1e-6` |
| **S19A** IDN jackknife SE / gain | 0.2233 / -0.00042 | 0.22331073 / -0.00041734 | `< 1e-5` |
| **S19A** `M_oracle` post / pre / Delta | +0.334253 / +0.337164 / -0.002910 | +0.33425339 / +0.33716387 / -0.00291048 | `< 1e-6` |
| **S19A** Without 2015-03-02 `beta_post` | +0.446482 | +0.44648241 | `< 1e-6` |
| **S19A** `tag × cluster` `beta_post` / `Delta` | +0.142818 / -0.107421 | +0.14281810 / -0.10742133 | `< 1e-6` |
| **S19A** `W_old` subset real / placebo (810 ev) | +0.234435 / +0.071316 | +0.23443450 / +0.07131606 | `< 1e-6` |
| **S19A** 499 perms `p_upper` (post / Delta) | 0.0440 / 0.4560 | 0.044000 / 0.456000 | exact |
| **S19A** Frozen verdict | `Supported shared-bout pattern (H_shared, fails causal gate)` | `Supported shared-bout pattern (H_shared, fails causal gate)` | exact |
| **S19A** Schulz open disagree copy (pre / post) | 11/33 / 11/60 (p 0.1286) | 11/33 / 11/60 (p 0.128594) | exact |
| **S19A** Schulz T-131 disagree copy (pre / post) | 7/46 / 8/67 (p 0.7787) | 7/46 / 8/67 (p 0.778722) | exact |
| **S04** retained / events / O_any | 244 / 234 / 51 | 244 / 234 / 51 | exact |
| **S04** O_post (match / mis) | 19 / 11 | 19 / 11 | exact |
| **S04** O_pre (match / mis) | 20 / 1 | 20 / 1 | exact |
| **S04** Zero-shot S19A→S04 gain (total / 20 May / 23 May) | -0.002743 / +0.001245 / -0.007644 | -0.00274342 / +0.00124532 / -0.00764388 | `< 1e-6` |
| **S04** `M_full` `beta_match_post` | -0.322571 | -0.32257106 | `< 1e-6` |
| **S04** Clip jackknife SE / HR 95% CI | 0.711455 / 0.1796–2.9209 | 0.71145454 / 0.179600–2.920865 | `< 1e-6` |
| **S04** `M_oracle` post / pre / Delta | -0.245958 / +0.720858 / -0.966816 | -0.24595775 / +0.72085800 / -0.96681575 | `< 1e-6` |
| **S04** `tag × cluster` `beta_post` / `Delta` | -0.485748 / -1.244224 | -0.48574834 / -1.24422361 | `< 1e-6` |
| **S04** 499 perms `p_upper` (post / Delta) | 0.6420 / 0.9000 | 0.642000 / 0.900000 | exact |
| **S04** Frozen transfer verdict | `Inconclusive` | `inconclusive / underpowered` | exact |
| **S04** Schulz T-131 disagree copy (pre / post) | 0/17 / 1/22 (p 1.0000) | 0/17 / 1/22 (p 1.000000) | exact |

Minor documented sensitivity nuance (never entering the verdict):
- On S19A Sensitivity 2 (`IPI-far > 0.10 ms`), the primary scorer required $\ge 10$ complete unflagged wearer codas per tag for a tag IPI signature (`+0.4623`, `O_post = 60/97`), while the blind verifier computed a tag median whenever $\ge 1$ wearer IPI existed (`+0.4631`, same `O_post = 60/97`). Difference `0.0007`.
- On Sensitivity 5 (`Latest click-2-arrived cue`), the primary scorer kept `on_0/on_1/on_2` from the latest onset (`+0.3447` on S19A, `-0.3222` on S04); the blind verifier tested both that exact rule (`+0.344702`, `-0.322190`) and setting `on_0/1/2` from the chosen click-2-arrived row (`+0.339042`, `-0.320753`). Both agree on sign and interpretation.

## 4. Key verbatim outputs

### S19A primary (from `join_opening_match.py --all --perms 499 --procs 6`)
```text
================ S19A (2014–2016 Dominica tags, primary) ================
Candidate reconciliation:
  focal unknown     : 157
  unknown end       : 2
  no opening gap    : 0
  duplicate flag    : 363
  own overlap       : 0
  origin blocked    : 6
  no follow-up      : 50
  retained          : 1002
  Total retained    : 1002 intervals, 959 events, 43 censored
  Duplicate flagged : 457 rows total; 5 retained intervals censored by flag

Descriptive counts at equal own elapsed time (primary tag strata):
  Any onset in (t-1, t]  : O = 262
  Post-click-2 MATCH     : O =  96, E_own =  45.235, O/E = 2.122
  Post-click-2 MISMATCH  : O =  60, E_own =  35.328, O/E = 1.698
  Pre-click-2  MATCH     : O =  73, E_own =  39.622, O/E = 1.842
  Pre-click-2  MISMATCH  : O =  33, E_own =  15.718, O/E = 2.099

Primary model M_full (959 events, jackknife by date):
  beta_match_post        : +0.332511  (HR 1.3945, 95% CI 0.9593–2.0270, SE 0.190841)
  Held-out gain (LODO)   : +0.000018 nats/event
  Without dom (2015-03-02, n=378): beta_match_post = +0.446482 (HR 1.5628)

Pre-click-2 Oracle model M_oracle (causal timing asymmetry check):
  beta_match_post (orac) : +0.334253  (HR 1.3969)
  beta_match_pre  (orac) : +0.337164  (HR 1.4010, 95% CI 0.8205–2.3922)
  Delta_causal (post-pre): -0.002910  (SE 0.375176, 95% CI -0.7383 to +0.7324)

Older-wearer-coda placebo W_old (shared subset: 847 intervals, 810 events):
  Real W on subset       : beta_post = +0.234435 (HR 1.2642), beta_pre = +0.497081, O_pm=82/133
  Placebo W_old (>=60s)  : beta_post = +0.071316 (HR 1.0739), beta_pre = -0.032137, O_pm=56/133

Bout-level rival (tag x cluster strata, 959 events):
  beta_match_post        : +0.142818 (HR 1.1535)
  M_oracle post / pre    : +0.142559 / +0.249980 (Delta -0.107421)

Within-tag permutation null (499 draws, seed 20261222):
  beta_match_post        : median null = +0.052970, p_upper = 0.0440, p_lower = 0.9580
  beta_match_pre         : median null = +0.102214, p_upper = 0.1500
  Delta_causal (post-pre): median null = -0.045283, p_upper = 0.4560

>>> FROZEN VERDICT (S19A (2014–2016 Dominica tags, primary)): Supported shared-bout pattern (H_shared, fails causal gate)
```

### S04 frozen transfer (after clip-jackknife risk-set fix)
```text
================ S04 (May 2018 Dominica tags, frozen transfer) ================
Candidate reconciliation:
  focal unknown     : 243
  unknown end       : 0
  no opening gap    : 0
  duplicate flag    : 17
  own overlap       : 1
  origin blocked    : 0
  no follow-up      : 12
  retained          : 244
  Total retained    : 244 intervals, 234 events, 10 censored
  Duplicate flagged : 41 rows total; 1 retained intervals censored by flag

Descriptive counts at equal own elapsed time (primary tag strata):
  Any onset in (t-1, t]  : O = 51
  Post-click-2 MATCH     : O =  19, E_own =   9.728, O/E = 1.953
  Post-click-2 MISMATCH  : O =  11, E_own =   7.128, O/E = 1.543
  Pre-click-2  MATCH     : O =  20, E_own =   8.573, O/E = 2.333
  Pre-click-2  MISMATCH  : O =   1, E_own =   2.109, O/E = 0.474

Primary model M_full (234 events, jackknife by stem):
  beta_match_post        : -0.322571  (HR 0.7243, 95% CI 0.1796–2.9209, SE 0.711455)
  Held-out gain (LODO)   : -0.007496 nats/event
  Without dom (sw140b_Coda_25, n=33): beta_match_post = -0.983124 (HR 0.3741)

Pre-click-2 Oracle model M_oracle (causal timing asymmetry check):
  beta_match_post (orac) : -0.245958  (HR 0.7820)
  beta_match_pre  (orac) : +0.720858  (HR 2.0562, 95% CI 1.1827–3.5749)
  Delta_causal (post-pre): -0.966816  (SE 0.551573, 95% CI -2.0479 to +0.1143)

Bout-level rival (tag x cluster strata, 234 events):
  beta_match_post        : -0.485748 (HR 0.6152)
  M_oracle post / pre    : -0.390000 / +0.854224 (Delta -1.244224)

Within-tag permutation null (499 draws, seed 20261222):
  beta_match_post        : median null = -0.204650, p_upper = 0.6420, p_lower = 0.3600
  beta_match_pre         : median null = +0.118795, p_upper = 0.0640
  Delta_causal (post-pre): median null = -0.311490, p_upper = 0.9000

Frozen zero-shot S19A -> S04 transfer:
  Zero-shot gain         : -0.002743 nats/event (234 events)
    2018-05-20 (n=129)   : +0.001245 nats/event
    2018-05-23 (n=105)   : -0.007644 nats/event

>>> FROZEN TRANSFER VERDICT (S04 (May 2018 Dominica tags, frozen transfer)): Inconclusive
```
