# Matched replies and the tag wearer: counts before scoring

Printed by `matched_wearer.py` at the commit that adds this file, before any model was fitted on real data. Inputs as in [the plan](matched-wearer-plan.md).

Self-tests (`--test`):

```text
synthetic null world: 1600 intervals, matched cue codas 609, Delta -0.041 (HR m 1.022, u 1.065)
synthetic match world: 1600 intervals, matched cue codas 576, Delta 0.393 (HR m 1.371, u 0.925)
self-tests passed
```

Gate (`--gate`):

```text
S19A: intervals 1002, starts 959, dates 14
S04: intervals 244, starts 234, dates 2
other codas sharing an end time with the previous one: 0
Primary rule: cue codas ending inside retained silences: S04: matched 37, unmatched 97, unknown 0; S19A: matched 455, unmatched 381, unknown 0; W clicks 3-4: matched 8, unmatched 61, unknown 0; W clicks 5: matched 478, unmatched 260, unknown 0; W clicks 6-40: matched 6, unmatched 157, unknown 0
Secondary rule (click count): cue codas ending inside retained silences: S04: matched 40, unmatched 94, unknown 0; S19A: matched 491, unmatched 345, unknown 0; W clicks 3-4: matched 8, unmatched 61, unknown 0; W clicks 5: matched 515, unmatched 223, unknown 0; W clicks 6-40: matched 8, unmatched 155, unknown 0
permutation units (tag x cluster with a known-status cue coda): 75
evidence floor (>= 50 matched and >= 50 unmatched cue codas): met
```

Matched cue codas follow 5-click wearer codas in 478 of 492 cases, so matching here is mostly a 5-click coda answered by a 5-click coda of the same rhythm. The pre-registered strata by the wearer coda's click count compare matched and unmatched cues after wearer codas of the same length.

## Added after scoring, following review (21 December 2026)

Everything below was added after the scored run. The plan and the counts above are unchanged.

**Coverage.** The plan's "Why this test" overstates what is known. The wearer's codas on the S19A tags come from an annotation whose coverage is undocumented. Open PR [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) audited the S04 audio only for wearer quick replies 0–4 s after another coda, and that check was post hoc. This test therefore does not supply the documented coverage T-131 lacked.

**Previously seen, not listed in the plan.** T-131's placebo (A matching an older B coda) did about as well as the real cue, which T-131 read as shared repertoire and bout state ([T-131, Placebo](../theories/failed/matched-reply.md)).

### Scored run (verbatim)

`matched_wearer.py "$D"` at the scoring commit, as printed, with the shell's `time` lines:

```text
S19A: intervals 1002, starts 959, dates 14
S04: intervals 244, starts 234, dates 2
other codas sharing an end time with the previous one: 0
Primary rule: cue codas ending inside retained silences: S04: matched 37, unmatched 97, unknown 0; S19A: matched 455, unmatched 381, unknown 0; W clicks 3-4: matched 8, unmatched 61, unknown 0; W clicks 5: matched 478, unmatched 260, unknown 0; W clicks 6-40: matched 6, unmatched 157, unknown 0
Secondary rule (click count): cue codas ending inside retained silences: S04: matched 40, unmatched 94, unknown 0; S19A: matched 491, unmatched 345, unknown 0; W clicks 3-4: matched 8, unmatched 61, unknown 0; W clicks 5: matched 515, unmatched 223, unknown 0; W clicks 6-40: matched 8, unmatched 155, unknown 0
permutation units (tag x cluster with a known-status cue coda): 75
evidence floor (>= 50 matched and >= 50 unmatched cue codas): met
== Primary (pooled): x = (m, u, x, b0, zb, a, w, run, on), strata = tag
   m: O 234, E_own 236.872050, HR 1.022655
   u: O 238, E_own 219.008880, HR 1.183413
   x: O 0, E_own 0.000000, HR 1.000000
   all coefficients: m 0.022402, u 0.168403, x 0.000000, b0 0.211794, zb -0.035378, a 0.087370, w -0.252957, run 0.300032, on 0.629128
   Delta -0.146001 (ratio 0.864157; date jackknife -0.292676 to 0.000674); permutation p_lower 0.2920, p_upper 0.7100, p_two 0.5840
   without the dominant date 2015-03-02: Delta -0.147656; S04 alone: Delta -0.525887 (S04 matched cue codas 37)
VERDICT: no difference detected
-- reported, not decisive
   secondary rule (click count): Delta -0.183411 (jackknife -0.328073 to -0.038750); permutation p_two 0.3360
   band split HR (matched | unmatched): 0.25-2 s 0.695303 | 0.890181; 2-4 s 1.223039 | 1.288288; 4-8 s 1.051265 | 1.690793
   strata tag x W click class (3-4, 5, 6-40): Delta -0.090198
   S19A alone: Delta -0.084752 (HR m 1.068000, u 1.162462)
   S04 alone: Delta -0.525887 (HR m 0.703797, u 1.190795)
   placebo (wearer coda ending >= 60 s before the cue): Delta -0.207759 (jackknife -0.363248 to -0.052270)
   caller check (IPI-near cue codas unknown): Delta -0.074433 (jackknife -0.264022 to 0.115156); HR m 1.070283, u 1.152987
   caller check: cue codas ending inside retained silences: S04: matched 11, unmatched 68, unknown 55; S19A: matched 318, unmatched 244, unknown 274; W clicks 3-4: matched 0, unmatched 44, unknown 25; W clicks 5: matched 327, unmatched 159, unknown 252; W clicks 6-40: matched 2, unmatched 109, unknown 52

real	23m16.396s
user	27m14.257s
sys	0m20.449s
```

### Recount (verbatim)

`matched_wearer_check.py "$D"` (scored recount), as printed, with the shell's `time` lines:

```text
Primary: Delta=-0.146001; p_upper=0.710000; p_lower=0.292000; p_two=0.584000
Date jackknife: SE=0.074834; 95% CI=[-0.292676, 0.000674]
Without 2015-03-02 (378 starts): Delta=-0.147656
S19A alone: Delta=-0.084752
S04 alone: Delta=-0.525887
Decision: No difference detected
Click count only: Delta=-0.183411; p_upper=0.834000; p_lower=0.168000; p_two=0.336000
Band (0.25, 2]: beta_m=-0.363407; beta_u=-0.116330; Delta=-0.247077
Band (2, 4]: beta_m=0.201339; beta_u=0.253314; Delta=-0.051975
Band (4, 8]: beta_m=0.049994; beta_u=0.525198; Delta=-0.475203
Tag × W click count strata: Delta=-0.090198
Placebo: Delta=-0.207759
Caller check: Delta=-0.074433

real	4m10.387s
user	4m10.078s
sys	0m2.471s
```

`matched_wearer_check.py "$D" --gate`, run after review:

```text
S19A: 1002 intervals; 959 starts; 20 tags; 14 dates
  all W: matched=455; unmatched=381; unknown=0
  W 3–4: matched=7; unmatched=52; unknown=0
  W 5: matched=445; unmatched=232; unknown=0
  W 6–40: matched=3; unmatched=97; unknown=0
  W 1–2: matched=0; unmatched=0; unknown=0
S04: 244 intervals; 234 starts; 3 tags; 2 dates; 19 sampled clips (18 with cases)
  all W: matched=37; unmatched=97; unknown=0
  W 3–4: matched=1; unmatched=9; unknown=0
  W 5: matched=33; unmatched=28; unknown=0
  W 6–40: matched=3; unmatched=60; unknown=0
  W 1–2: matched=0; unmatched=0; unknown=0
pooled: 1246 intervals; 1193 starts; 23 tags; 16 dates; 19 sampled clips (18 with cases)
  all W: matched=492; unmatched=478; unknown=0
  W 3–4: matched=8; unmatched=61; unknown=0
  W 5: matched=478; unmatched=260; unknown=0
  W 6–40: matched=6; unmatched=157; unknown=0
  W 1–2: matched=0; unmatched=0; unknown=0
Evidence floor (matched >= 50; unmatched >= 50): passes
Permutation groups: 75; known cue codas: 970
Complete other codas sharing the previous end in tag order: 0
```

### Placebo check (post hoc)

A reviewer asked whether the placebo can pick the silence's opening coda W_j. Follow-up is capped at T-465's `HORIZON` (60 s; stop = min(E_j + 60 s, cluster end)), so a cue coda ends at most 60 s after E_j, and only W_j could end exactly 60 s before it. The one-off mode `matched_wearer.py "$D" --placebo-wj` prints the longest follow-up, the latest cue end after E_j, the number of cue codas whose placebo coda is W_j, and the placebo statuses. It fits no model and changes nothing in the scored run. Output:

```text
longest retained follow-up 60.00 s (HORIZON 60 s); latest cue coda end 59.72 s after E_j
placebo coda is the silence's opening coda W_j: 0 of 970 cue codas
Placebo: cue codas ending inside retained silences: S04: matched 28, unmatched 97, unknown 9; S19A: matched 363, unmatched 370, unknown 103; W clicks 3-4: matched 15, unmatched 40, unknown 14; W clicks 5: matched 332, unmatched 323, unknown 83; W clicks 6-40: matched 44, unmatched 104, unknown 15
```

### Where the shuffled labels lie (post hoc)

Added on 22 December 2026 after the maintainer's review. The modes `matched_wearer.py "$D" --null copied` and `--null placebo` repeat the scored run's permutation procedure and print where the permuted Δ lie. The scored run printed only p-values, and none for the placebo. Output:

```text
copied labels: Delta -0.146001; 499 permutations: mean -0.102933, central 95% -0.240496 to 0.048667, range -0.332583 to 0.117809; permutation p_lower 0.2920, p_upper 0.7100, p_two 0.5840
placebo labels: Delta -0.207759; 499 permutations: mean -0.178109, central 95% -0.315661 to -0.042156, range -0.375133 to 0.077801; permutation p_lower 0.3580, p_upper 0.6440, p_two 0.7160
```
