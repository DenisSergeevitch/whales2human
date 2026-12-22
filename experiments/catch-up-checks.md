# Catch-up: counts before scoring

Printed by `catch_up.py --gate` at the commit that adds this file, before any model was fitted on real data. Inputs as in [the plan](catch-up-plan.md). Self-tests (`--test`) at the same commit:

```text
synthetic null world: 1600 intervals, beta_b1 0.032, beta_b2 0.035, C undefined (O_b1 458, E*_b1 451.3, O_b2 241, E*_b2 236.8)
synthetic postpone world: 1600 intervals, beta_b1 -4.949, beta_b2 0.463, C 0.628 (O_b1 0, E*_b1 541.0, O_b2 712, E*_b2 372.5)
synthetic caller world: 1596 intervals, beta_b1 -3.714, beta_b2 -4.051, C -1.163 (O_b1 0, E*_b1 118.2, O_b2 0, E*_b2 137.4)
self-tests passed
```

Gate:

```text
S19A: rows 3933, duplicate-flagged 457; candidate wearer rows: focal unknown 157, unknown end 2, duplicate flag 363, own overlap 0, origin blocked 6, no follow-up 50, retained 1002; intervals 1002, events 959, dates 14, tags with cases 20
S04: rows 847, duplicate-flagged 41; candidate wearer rows: focal unknown 0, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 12, retained 244; intervals 244, events 234, dates 2, tags with cases 3
S19A risk-set rows by band: b0 2375, b1 16384, b2 21223, b3 1039, none 59544
S04 risk-set rows by band: b0 249, b1 1865, b2 1241, b3 92, none 8959
risk-set rows with tau exactly on a band edge: 0
S19A: events 959; rotations 499: E_rot_b0 39.034068, E_rot_b1 252.330661, E_rot_b2 166.150301, E_rot_b3 34.737475
S04: events 234; rotations 499: E_rot_b0 7.753507, E_rot_b1 48.326653, E_rot_b2 32.150301, E_rot_b3 7.226453
pooled: events 1193; rotations 499: E_rot_b0 46.787575, E_rot_b1 300.657315, E_rot_b2 198.300601, E_rot_b3 41.963928
evidence floor (pooled events >= 100, E_rot_b1 >= 40, E_rot_b2 >= 40): met
```

No risk row has τ exactly on a band edge, so the plan's identity z = max(b0, b1, zb) with T-465's cue holds on these data.

## Added after scoring, following review (21 December 2026)

Nothing above this heading has changed. The outputs below are copied verbatim from the run logs; only the absolute path in the first run's traceback is shortened to `…/experiments/catch_up.py`. The `real/user/sys` lines are the shell's `time`.

**Timeline (UTC, 21 December 2026).** File creation times of our local run logs, beside GitHub push times. The push times can be checked in the fork's activity log; the local file times cannot be checked from this repository:

- 15:39:16 · scorer, self-tests and gate ([c262958](https://github.com/lemonleks/whales2human/commit/c2629588)) pushed.
- 15:39:25 · output of the first scored run created, 9 s after that push. It crashed in the profile at 15:53:01.
- 15:40:20 · output of the independent recount created (finished 15:43:37).
- 15:53:48 · fix ([51da8d2](https://github.com/lemonleks/whales2human/commit/51da8d28)) pushed, and output of the rerun created (finished 16:08:35).

**First scored run, at c262958 (crashed in the profile).** The profile lines it printed come from a fit on 9 of the profile's 21 columns and are superseded by the rerun.

```text
S19A: rows 3933, duplicate-flagged 457; candidate wearer rows: focal unknown 157, unknown end 2, duplicate flag 363, own overlap 0, origin blocked 6, no follow-up 50, retained 1002; intervals 1002, events 959, dates 14, tags with cases 20
S04: rows 847, duplicate-flagged 41; candidate wearer rows: focal unknown 0, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 12, retained 244; intervals 244, events 234, dates 2, tags with cases 3
S19A risk-set rows by band: b0 2375, b1 16384, b2 21223, b3 1039, none 59544
S04 risk-set rows by band: b0 249, b1 1865, b2 1241, b3 92, none 8959
risk-set rows with tau exactly on a band edge: 0
S19A: events 959; rotations 499: E_rot_b0 39.034068, E_rot_b1 252.330661, E_rot_b2 166.150301, E_rot_b3 34.737475
S04: events 234; rotations 499: E_rot_b0 7.753507, E_rot_b1 48.326653, E_rot_b2 32.150301, E_rot_b3 7.226453
pooled: events 1193; rotations 499: E_rot_b0 46.787575, E_rot_b1 300.657315, E_rot_b2 198.300601, E_rot_b3 41.963928
evidence floor (pooled events >= 100, E_rot_b1 >= 40, E_rot_b2 >= 40): met
== Reproduction: T-465's model (z, a, w) on each cohort
   S19A: O 135, E_own 158.397566, HR 0.775679
   S04: O 31, E_own 39.769790, HR 0.676369
intervals 1246, events 1193
== Primary (pooled): x = (b0, b1, b2, b3, zb, a, w, run, on), strata = tag
   b0: O 38, E* 33.830942, HR 1.166558 (date jackknife 0.749530 to 1.815615)
   b1: O 121, E* 156.461499, HR 0.791865 (date jackknife 0.635704 to 0.986386)
   b2: O 287, E* 242.760184, HR 1.259970 (date jackknife 0.967516 to 1.640825)
   b3: O 64, E* 52.835600, HR 1.360090 (date jackknife 0.970305 to 1.906458)
   C 1.247545 (date jackknife -0.225936 to 2.721026); C_8 1.562377
   all coefficients: b0 0.154058, b1 -0.233365, b2 0.231088, b3 0.307551, zb -0.087145, a 0.088211, w -0.245180, run 0.184047, on 0.716893
   b0: E_rot 46.787575
   b1: E_rot 300.657315
   b2: E_rot 198.300601
   b3: E_rot 41.963928
   rotation p_lower(b1) 0.0020; p_upper(b2) 0.0220
   without the dominant date 2015-03-02: beta_b2 0.339933; S04 alone: beta_b2 0.213597 (S04 E_rot_b2 32.150301)
VERDICT: withheld starts return
-- reported, not decisive
== S19A alone (date jackknife)
   b0: O 33, E* 27.691287, HR 1.245208 (date jackknife 0.938176 to 1.652722)
   b1: O 97, E* 123.964060, HR 0.805400 (date jackknife 0.604097 to 1.073783)
   b2: O 247, E* 208.789326, HR 1.263196 (date jackknife 0.903661 to 1.765779)
   b3: O 51, E* 45.012340, HR 1.238428 (date jackknife 0.932488 to 1.644744)
   C 1.417096 (date jackknife -0.813787 to 3.647980); C_8 1.639157
   all coefficients: b0 0.219303, b1 -0.216416, b2 0.233645, b3 0.213843, zb 0.032330, a 0.064605, w -0.228176, run 0.170294, on 0.759835
== S04 alone (clip jackknife)
   b0: O 5, E* 6.054946, HR 0.853550 (date jackknife 0.266293 to 2.735886)
   b1: O 24, E* 32.710642, HR 0.740853 (date jackknife 0.426118 to 1.288055)
   b2: O 40, E* 33.909809, HR 1.238123 (date jackknife 0.787021 to 1.947786)
   b3: O 13, E* 7.850662, HR 1.997383 (date jackknife 0.738330 to 5.403458)
   C 0.699167 (date jackknife -0.942474 to 2.340808); C_8 1.290321
   all coefficients: b0 -0.158352, b1 -0.299953, b2 0.213597, b3 0.691838, zb -0.265628, a 0.208646, w -0.364956, run 0.201947, on 0.544177
== Without run and on
   b0: O 38, E* 28.475714, HR 1.366682
   b1: O 121, E* 168.605868, HR 0.718276
   b2: O 287, E* 247.763759, HR 1.208911
   b3: O 64, E* 51.326040, HR 1.378386
   C 0.824189; C_8 1.090416
   all coefficients: b0 0.312386, b1 -0.330902, b2 0.189720, b3 0.320913, zb -0.184531, a 0.179655, w -0.242136, run 0.000000, on 0.000000
== Quiet-since bands
   b0: O 38, E* 32.590620, HR 1.225972
   b1: O 110, E* 136.169211, HR 0.837723
   b2: O 218, E* 171.942982, HR 1.365918
   b3: O 45, E* 32.615839, HR 1.567963
   C 1.759970; C_8 2.233204
   all coefficients: b0 0.203734, b1 -0.177068, b2 0.311827, b3 0.449777, zb -0.065848, a 0.077330, w -0.242153, run 0.292379, on 0.707445
== Previous-gap strata (tag x tercile, cuts 3.078 and 4.346 s; level 3 = no previous gap)
   b0: O 38, E* 33.234606, HR 1.184155
   b1: O 121, E* 149.364032, HR 0.808018
   b2: O 287, E* 260.985916, HR 1.151736
   b3: O 64, E* 53.647643, HR 1.392748
   C 0.917150; C_8 1.282132
   all coefficients: b0 0.169029, b1 -0.213171, b2 0.141270, b3 0.331279, zb -0.029818, a 0.084534, w -0.329552, run 0.204265, on 0.615730
== Caller check (IPI-near codas ignored for x* and zb)
   b0: O 26, E* 22.809966, HR 1.169470
   b1: O 98, E* 113.761112, HR 0.875429
   b2: O 177, E* 149.574611, HR 1.238375
   b3: O 40, E* 37.096799, HR 1.132875
   C 1.740067; C_8 1.924267
   all coefficients: b0 0.156551, b1 -0.133041, b2 0.213800, b3 0.124759, zb 0.371129, a 0.090268, w -0.241676, run 0.221194, on 0.689179
== Profile: 16 bins of tau (0.5 s; first closed at 0), same other covariates
   (0.0, 0.5] s: O 57, HR 1.149669 (date jackknife 0.973466 to 1.357766)
   (0.5, 1.0] s: O 34, HR 0.755891 (date jackknife 0.555458 to 1.028650)
   (1.0, 1.5] s: O 30, HR 0.778488 (date jackknife 0.578713 to 1.047224)
   (1.5, 2.0] s: O 38, HR 0.698856 (date jackknife 0.418054 to 1.168270)
   (2.0, 2.5] s: O 68, HR 0.895002 (date jackknife 0.637612 to 1.256295)
   (2.5, 3.0] s: O 72, HR 1.056902 (date jackknife 0.667825 to 1.672654)
   (3.0, 3.5] s: O 88, HR 1.656632 (date jackknife 1.289609 to 2.128110)
   (3.5, 4.0] s: O 59, HR 1.948049 (date jackknife 1.492005 to 2.543486)
   (4.0, 4.5] s: O 26, HR 1.478788 (date jackknife 0.901446 to 2.425896)
Traceback (most recent call last):
  File "…/experiments/catch_up.py", line 529, in <module>
    main()
    ~~~~^^
  File "…/experiments/catch_up.py", line 525, in main
    run(m, oc, args.data_dir, args.gate)
    ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "…/experiments/catch_up.py", line 416, in run
    lo, hi = jack([b[k] for b in bsp], bp[k])
                   ~^^^
IndexError: list index out of range

real	13m35.584s
user	16m51.532s
sys	0m9.632s
```

**Scored run after the fix, at 51da8d2** (`catch_up.py DATA_DIR`). Against the first run, only two things differ: the S04 block's interval label (`date jackknife` became `clip jackknife`; the numbers are identical) and the profile.

```text
S19A: rows 3933, duplicate-flagged 457; candidate wearer rows: focal unknown 157, unknown end 2, duplicate flag 363, own overlap 0, origin blocked 6, no follow-up 50, retained 1002; intervals 1002, events 959, dates 14, tags with cases 20
S04: rows 847, duplicate-flagged 41; candidate wearer rows: focal unknown 0, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 12, retained 244; intervals 244, events 234, dates 2, tags with cases 3
S19A risk-set rows by band: b0 2375, b1 16384, b2 21223, b3 1039, none 59544
S04 risk-set rows by band: b0 249, b1 1865, b2 1241, b3 92, none 8959
risk-set rows with tau exactly on a band edge: 0
S19A: events 959; rotations 499: E_rot_b0 39.034068, E_rot_b1 252.330661, E_rot_b2 166.150301, E_rot_b3 34.737475
S04: events 234; rotations 499: E_rot_b0 7.753507, E_rot_b1 48.326653, E_rot_b2 32.150301, E_rot_b3 7.226453
pooled: events 1193; rotations 499: E_rot_b0 46.787575, E_rot_b1 300.657315, E_rot_b2 198.300601, E_rot_b3 41.963928
evidence floor (pooled events >= 100, E_rot_b1 >= 40, E_rot_b2 >= 40): met
== Reproduction: T-465's model (z, a, w) on each cohort
   S19A: O 135, E_own 158.397566, HR 0.775679
   S04: O 31, E_own 39.769790, HR 0.676369
intervals 1246, events 1193
== Primary (pooled): x = (b0, b1, b2, b3, zb, a, w, run, on), strata = tag
   b0: O 38, E* 33.830942, HR 1.166558 (date jackknife 0.749530 to 1.815615)
   b1: O 121, E* 156.461499, HR 0.791865 (date jackknife 0.635704 to 0.986386)
   b2: O 287, E* 242.760184, HR 1.259970 (date jackknife 0.967516 to 1.640825)
   b3: O 64, E* 52.835600, HR 1.360090 (date jackknife 0.970305 to 1.906458)
   C 1.247545 (date jackknife -0.225936 to 2.721026); C_8 1.562377
   all coefficients: b0 0.154058, b1 -0.233365, b2 0.231088, b3 0.307551, zb -0.087145, a 0.088211, w -0.245180, run 0.184047, on 0.716893
   b0: E_rot 46.787575
   b1: E_rot 300.657315
   b2: E_rot 198.300601
   b3: E_rot 41.963928
   rotation p_lower(b1) 0.0020; p_upper(b2) 0.0220
   without the dominant date 2015-03-02: beta_b2 0.339933; S04 alone: beta_b2 0.213597 (S04 E_rot_b2 32.150301)
VERDICT: withheld starts return
-- reported, not decisive
== S19A alone (date jackknife)
   b0: O 33, E* 27.691287, HR 1.245208 (date jackknife 0.938176 to 1.652722)
   b1: O 97, E* 123.964060, HR 0.805400 (date jackknife 0.604097 to 1.073783)
   b2: O 247, E* 208.789326, HR 1.263196 (date jackknife 0.903661 to 1.765779)
   b3: O 51, E* 45.012340, HR 1.238428 (date jackknife 0.932488 to 1.644744)
   C 1.417096 (date jackknife -0.813787 to 3.647980); C_8 1.639157
   all coefficients: b0 0.219303, b1 -0.216416, b2 0.233645, b3 0.213843, zb 0.032330, a 0.064605, w -0.228176, run 0.170294, on 0.759835
== S04 alone (clip jackknife)
   b0: O 5, E* 6.054946, HR 0.853550 (clip jackknife 0.266293 to 2.735886)
   b1: O 24, E* 32.710642, HR 0.740853 (clip jackknife 0.426118 to 1.288055)
   b2: O 40, E* 33.909809, HR 1.238123 (clip jackknife 0.787021 to 1.947786)
   b3: O 13, E* 7.850662, HR 1.997383 (clip jackknife 0.738330 to 5.403458)
   C 0.699167 (clip jackknife -0.942474 to 2.340808); C_8 1.290321
   all coefficients: b0 -0.158352, b1 -0.299953, b2 0.213597, b3 0.691838, zb -0.265628, a 0.208646, w -0.364956, run 0.201947, on 0.544177
== Without run and on
   b0: O 38, E* 28.475714, HR 1.366682
   b1: O 121, E* 168.605868, HR 0.718276
   b2: O 287, E* 247.763759, HR 1.208911
   b3: O 64, E* 51.326040, HR 1.378386
   C 0.824189; C_8 1.090416
   all coefficients: b0 0.312386, b1 -0.330902, b2 0.189720, b3 0.320913, zb -0.184531, a 0.179655, w -0.242136, run 0.000000, on 0.000000
== Quiet-since bands
   b0: O 38, E* 32.590620, HR 1.225972
   b1: O 110, E* 136.169211, HR 0.837723
   b2: O 218, E* 171.942982, HR 1.365918
   b3: O 45, E* 32.615839, HR 1.567963
   C 1.759970; C_8 2.233204
   all coefficients: b0 0.203734, b1 -0.177068, b2 0.311827, b3 0.449777, zb -0.065848, a 0.077330, w -0.242153, run 0.292379, on 0.707445
== Previous-gap strata (tag x tercile, cuts 3.078 and 4.346 s; level 3 = no previous gap)
   b0: O 38, E* 33.234606, HR 1.184155
   b1: O 121, E* 149.364032, HR 0.808018
   b2: O 287, E* 260.985916, HR 1.151736
   b3: O 64, E* 53.647643, HR 1.392748
   C 0.917150; C_8 1.282132
   all coefficients: b0 0.169029, b1 -0.213171, b2 0.141270, b3 0.331279, zb -0.029818, a 0.084534, w -0.329552, run 0.204265, on 0.615730
== Caller check (IPI-near codas ignored for x* and zb)
   b0: O 26, E* 22.809966, HR 1.169470
   b1: O 98, E* 113.761112, HR 0.875429
   b2: O 177, E* 149.574611, HR 1.238375
   b3: O 40, E* 37.096799, HR 1.132875
   C 1.740067; C_8 1.924267
   all coefficients: b0 0.156551, b1 -0.133041, b2 0.213800, b3 0.124759, zb 0.371129, a 0.090268, w -0.241676, run 0.221194, on 0.689179
== Profile: 16 bins of tau (0.5 s; first closed at 0), same other covariates
   (0.0, 0.5] s: O 57, HR 0.956963 (date jackknife 0.731323 to 1.252221)
   (0.5, 1.0] s: O 34, HR 0.771335 (date jackknife 0.588238 to 1.011422)
   (1.0, 1.5] s: O 30, HR 0.857619 (date jackknife 0.620966 to 1.184462)
   (1.5, 2.0] s: O 38, HR 0.785178 (date jackknife 0.477084 to 1.292234)
   (2.0, 2.5] s: O 68, HR 0.991965 (date jackknife 0.700530 to 1.404643)
   (2.5, 3.0] s: O 72, HR 1.083315 (date jackknife 0.592669 to 1.980148)
   (3.0, 3.5] s: O 88, HR 1.545984 (date jackknife 1.137361 to 2.101414)
   (3.5, 4.0] s: O 59, HR 1.736509 (date jackknife 1.322979 to 2.279296)
   (4.0, 4.5] s: O 26, HR 1.360469 (date jackknife 0.825499 to 2.242129)
   (4.5, 5.0] s: O 19, HR 2.288284 (date jackknife 0.772387 to 6.779301)
   (5.0, 5.5] s: O 5, HR 1.002545 (date jackknife 0.241663 to 4.159079)
   (5.5, 6.0] s: O 1, HR 0.509707 (date jackknife 0.271990 to 0.955187)
   (6.0, 6.5] s: O 2, HR 0.691742 (date jackknife 0.279796 to 1.710204)
   (6.5, 7.0] s: O 2, HR 0.710155 (date jackknife 0.422709 to 1.193069)
   (7.0, 7.5] s: O 5, HR 1.743672 (date jackknife 0.789422 to 3.851416)
   (7.5, 8.0] s: O 4, HR 2.107552 (date jackknife 0.685202 to 6.482433)

real	14m46.647s
user	15m55.525s
sys	0m8.013s
```

**Independent recount** (`catch_up_check.py DATA_DIR`; the script was committed with the scored outputs at d1959e3a). It recounts the frozen analysis only: no same-cluster risk sets, rival worlds or per-tag split.

```text
S19A primary
  b0: beta=0.219303; HR=1.245208; HR jackknife 95% CI=[0.938176, 1.652722]
  b1: beta=-0.216416; HR=0.805400; HR jackknife 95% CI=[0.604097, 1.073783]
  b2: beta=0.233645; HR=1.263196; HR jackknife 95% CI=[0.903661, 1.765779]
  b3: beta=0.213843; HR=1.238428; HR jackknife 95% CI=[0.932488, 1.644744]
  zb: beta=0.032330; HR=1.032858; HR jackknife 95% CI=[0.418099, 2.551541]
  a: beta=0.064605; HR=1.066738; HR jackknife 95% CI=[0.911580, 1.248304]
  w: beta=-0.228176; HR=0.795984; HR jackknife 95% CI=[0.675238, 0.938322]
  run: beta=0.170294; HR=1.185653; HR jackknife 95% CI=[0.577588, 2.433871]
  on: beta=0.759835; HR=2.137923; HR jackknife 95% CI=[1.082069, 4.224052]
  b0: O=33; E*=27.691287; E_rot=39.034068
  b1: O=97; E*=123.964060; E_rot=252.330661
  b2: O=247; E*=208.789326; E_rot=166.150301
  b3: O=51; E*=45.012340; E_rot=34.737475
  C=1.417096; C jackknife 95% CI=[-0.813787, 3.647980]; C_8=1.639157
S19A T-465 reproduction
  z: beta=-0.254016; HR=0.775679
  a: beta=0.181055; HR=1.198482
  w: beta=-0.213348; HR=0.807875
S04 primary
  b0: beta=-0.158352; HR=0.853550; HR jackknife 95% CI=[0.266293, 2.735886]
  b1: beta=-0.299953; HR=0.740853; HR jackknife 95% CI=[0.426118, 1.288055]
  b2: beta=0.213597; HR=1.238123; HR jackknife 95% CI=[0.787021, 1.947786]
  b3: beta=0.691838; HR=1.997383; HR jackknife 95% CI=[0.738330, 5.403458]
  zb: beta=-0.265628; HR=0.766724; HR jackknife 95% CI=[0.302136, 1.945700]
  a: beta=0.208646; HR=1.232009; HR jackknife 95% CI=[0.876212, 1.732280]
  w: beta=-0.364956; HR=0.694227; HR jackknife 95% CI=[0.443472, 1.086770]
  run: beta=0.201947; HR=1.223784; HR jackknife 95% CI=[0.463750, 3.229426]
  on: beta=0.544177; HR=1.723189; HR jackknife 95% CI=[0.600477, 4.945033]
  b0: O=5; E*=6.054946; E_rot=7.753507
  b1: O=24; E*=32.710642; E_rot=48.326653
  b2: O=40; E*=33.909809; E_rot=32.150301
  b3: O=13; E*=7.850662; E_rot=7.226453
  C=0.699167; C jackknife 95% CI=[-0.942474, 2.340808]; C_8=1.290321
S04 T-465 reproduction
  z: beta=-0.391017; HR=0.676369
  a: beta=0.361052; HR=1.434838
  w: beta=-0.466384; HR=0.627266
pooled primary
  b0: beta=0.154058; HR=1.166558; HR jackknife 95% CI=[0.749530, 1.815615]
  b1: beta=-0.233365; HR=0.791865; HR jackknife 95% CI=[0.635704, 0.986386]
  b2: beta=0.231088; HR=1.259970; HR jackknife 95% CI=[0.967516, 1.640825]
  b3: beta=0.307551; HR=1.360090; HR jackknife 95% CI=[0.970305, 1.906458]
  zb: beta=-0.087145; HR=0.916544; HR jackknife 95% CI=[0.441093, 1.904478]
  a: beta=0.088211; HR=1.092218; HR jackknife 95% CI=[0.990387, 1.204520]
  w: beta=-0.245180; HR=0.782564; HR jackknife 95% CI=[0.689427, 0.888283]
  run: beta=0.184047; HR=1.202072; HR jackknife 95% CI=[0.692558, 2.086437]
  on: beta=0.716893; HR=2.048061; HR jackknife 95% CI=[1.217656, 3.444778]
  b0: O=38; E*=33.830942; E_rot=46.787575
  b1: O=121; E*=156.461499; E_rot=300.657315
  b2: O=287; E*=242.760184; E_rot=198.300601
  b3: O=64; E*=52.835600; E_rot=41.963928
  C=1.247545; C jackknife 95% CI=[-0.225936, 2.721026]; C_8=1.562377
pooled without 2015-03-02
  b0: beta=-0.010990; HR=0.989070
  b1: beta=-0.285243; HR=0.751831
  b2: beta=0.339933; HR=1.404854
  b3: beta=0.395485; HR=1.485104
  zb: beta=-0.379879; HR=0.683944
  a: beta=0.048044; HR=1.049216
  w: beta=-0.218964; HR=0.803351
  run: beta=-0.045493; HR=0.955527
  on: beta=0.920936; HR=2.511641
p_lower(b1)=0.002000; p_upper(b2)=0.022000
Verdict: Withheld starts return
Previous-gap cuts: 3.077683, 4.346258 s
without run and on
  b0: beta=0.312386; HR=1.366682
  b1: beta=-0.330902; HR=0.718276
  b2: beta=0.189720; HR=1.208911
  b3: beta=0.320913; HR=1.378386
  zb: beta=-0.184531; HR=0.831494
  a: beta=0.179655; HR=1.196804
  w: beta=-0.242136; HR=0.784950
  C=0.824189; C_8=1.090416
quiet-since
  b1: beta=-0.177068; HR=0.837723
  b2: beta=0.311827; HR=1.365918
  C=1.759970; C_8=2.233204
previous-gap strata
  b1: beta=-0.213171; HR=0.808018
  b2: beta=0.141270; HR=1.151736
  C=0.917150; C_8=1.282132
caller check
  b1: beta=-0.133041; HR=0.875429
  b2: beta=0.213800; HR=1.238375
  C=1.740067; C_8=1.924267
16-bin profile
  [0.0, 0.5]: beta=-0.043990; HR=0.956963; HR jackknife 95% CI=[0.731323, 1.252221]
  (0.5, 1.0]: beta=-0.259633; HR=0.771335; HR jackknife 95% CI=[0.588238, 1.011422]
  (1.0, 1.5]: beta=-0.153595; HR=0.857619; HR jackknife 95% CI=[0.620966, 1.184462]
  (1.5, 2.0]: beta=-0.241845; HR=0.785178; HR jackknife 95% CI=[0.477084, 1.292234]
  (2.0, 2.5]: beta=-0.008067; HR=0.991965; HR jackknife 95% CI=[0.700530, 1.404643]
  (2.5, 3.0]: beta=0.080026; HR=1.083315; HR jackknife 95% CI=[0.592669, 1.980148]
  (3.0, 3.5]: beta=0.435661; HR=1.545984; HR jackknife 95% CI=[1.137361, 2.101414]
  (3.5, 4.0]: beta=0.551877; HR=1.736509; HR jackknife 95% CI=[1.322979, 2.279296]
  (4.0, 4.5]: beta=0.307829; HR=1.360469; HR jackknife 95% CI=[0.825499, 2.242129]
  (4.5, 5.0]: beta=0.827802; HR=2.288284; HR jackknife 95% CI=[0.772387, 6.779301]
  (5.0, 5.5]: beta=0.002542; HR=1.002545; HR jackknife 95% CI=[0.241663, 4.159079]
  (5.5, 6.0]: beta=-0.673919; HR=0.509707; HR jackknife 95% CI=[0.271990, 0.955187]
  (6.0, 6.5]: beta=-0.368542; HR=0.691742; HR jackknife 95% CI=[0.279796, 1.710204]
  (6.5, 7.0]: beta=-0.342271; HR=0.710155; HR jackknife 95% CI=[0.422709, 1.193069]
  (7.0, 7.5]: beta=0.555993; HR=1.743672; HR jackknife 95% CI=[0.789422, 3.851416]
  (7.5, 8.0]: beta=0.745527; HR=2.107552; HR jackknife 95% CI=[0.685202, 6.482433]

real	3m17.138s
user	3m16.864s
sys	0m1.776s
```

**Recount self-test** (`catch_up_check.py DATA_DIR --test`, run after review). The recount's own pure-postponement world gives C 0.575, the scorer's 0.628 (above).

```text
Edge tests passed (bands, zb, latest end, quiet-since, block rotation).
null: beta_b1=0.028992; beta_b2=-0.023994; C=undefined
postponement: beta_b1=-5.075805; beta_b2=0.536571; C=0.575094
caller-timing: beta_b1=-4.041908; beta_b2=-4.369670; C=-1.170635
```

**Rival worlds, post hoc** (`catch_up_rivals.py DATA_DIR`, at d1959e3a).

```text
tempo world, seed 1: 1687 intervals; HR b0 1.532, b1 1.621, b2 1.307, b3 1.510; C undefined
tempo world, seed 2: 1693 intervals; HR b0 1.683, b1 1.643, b2 1.562, b3 1.510; C undefined
tempo world, seed 3: 1693 intervals; HR b0 1.409, b1 1.421, b2 1.295, b3 1.663; C undefined
foresight world, seed 1: 1680 intervals; HR b0 0.337, b1 0.017, b2 4.208, b3 1.000; C 1.234
foresight world, seed 2: 1680 intervals; HR b0 0.328, b1 0.017, b2 4.183, b3 1.000; C 1.243
foresight world, seed 3: 1680 intervals; HR b0 0.335, b1 0.014, b2 4.604, b3 1.000; C 1.260
unmarked world, seed 1: 1425 intervals; HR b0 1.024, b1 0.108, b2 0.790, b3 0.910; C 0.232
unmarked world, seed 2: 1438 intervals; HR b0 0.633, b1 0.082, b2 0.646, b3 0.686; C 0.221
unmarked world, seed 3: 1420 intervals; HR b0 1.089, b1 0.118, b2 0.657, b3 0.729; C 0.177
mislabelled world, seed 1: 1425 intervals; HR b0 1.173, b1 0.219, b2 0.851, b3 0.795; C 0.316
mislabelled world, seed 2: 1438 intervals; HR b0 0.852, b1 0.183, b2 0.679, b3 0.647; C 0.255
mislabelled world, seed 3: 1420 intervals; HR b0 1.077, b1 0.209, b2 0.703, b3 0.646; C 0.277
```

**Same-cluster risk sets, post hoc** (`catch_up_posthoc.py DATA_DIR`, at 46375e73).

```text
== tag risk sets (frozen)
   b0: O 38, E* 33.830942, HR 1.166558 (date jackknife 0.749530 to 1.815615)
   b1: O 121, E* 156.461499, HR 0.791865 (date jackknife 0.635704 to 0.986386)
   b2: O 287, E* 242.760184, HR 1.259970 (date jackknife 0.967516 to 1.640825)
   b3: O 64, E* 52.835600, HR 1.360090 (date jackknife 0.970305 to 1.906458)
   C 1.247545 (date jackknife -0.225936 to 2.721026); C_8 1.562377
== same-cluster risk sets (post hoc)
   b0: O 38, E* 35.450115, HR 1.076572 (date jackknife 0.628259 to 1.844791)
   b1: O 121, E* 156.553986, HR 0.725278 (date jackknife 0.496161 to 1.060197)
   b2: O 287, E* 255.856906, HR 1.176933 (date jackknife 0.924002 to 1.499099)
   b3: O 64, E* 57.854421, HR 1.234000 (date jackknife 0.782773 to 1.945337)
   C 0.875938 (date jackknife 0.099758 to 1.652118); C_8 1.048790
```

**Per tag, post hoc, added after review** (`catch_up_posthoc.py DATA_DIR --per-tag`). For each tag: its date, its starts, its part of the pooled 0.25–2 s and 2–4 s O − E* under the frozen pooled fit (the parts sum to the pooled −35.46 and +44.24), and the frozen model fitted on that tag alone. T-465's fit has a ridge penalty (λ = 1), which pulls the coefficients of a tag with few starts towards 0; on such tags the hazard ratios and C say little.

```text
== per tag (post hoc): O - E* under the pooled frozen fit; HR and C from the frozen model on the tag alone
   sw061b (2015-03-02): starts 378; pooled O-E* b1 -13.73 (O 59), b2 +4.68 (O 89); alone HR b1 0.798, b2 1.018, C 0.22
   sw085a (2015-03-26): starts 184; pooled O-E* b1 -7.77 (O 8), b2 +18.10 (O 64); alone HR b1 0.570, b2 1.601, C 2.31
   sw140b (2018-05-20): starts 110; pooled O-E* b1 -2.97 (O 17), b2 +9.40 (O 23); alone HR b1 0.824, b2 1.775, C 2.30
   sw143a (2018-05-23): starts 105; pooled O-E* b1 -2.22 (O 7), b2 -1.82 (O 10); alone HR b1 0.803, b2 0.866, C -0.97
   sw090a (2015-03-31): starts 47; pooled O-E* b1 -4.86 (O 0), b2 +2.62 (O 12); alone HR b1 0.244, b2 1.441, C 0.66
   sw100b (2015-04-10): starts 47; pooled O-E* b1 -1.43 (O 4), b2 +5.36 (O 17); alone HR b1 0.911, b2 1.885, C 5.97
   sw106a (2014-04-16): starts 44; pooled O-E* b1 -2.86 (O 0), b2 +0.15 (O 9); alone HR b1 0.272, b2 0.776, C -0.37
   sw078a (2015-03-19): starts 41; pooled O-E* b1 -0.25 (O 6), b2 +2.05 (O 10); alone HR b1 0.942, b2 1.195, C 1.92
   sw103a (2016-04-12): starts 40; pooled O-E* b1 -1.25 (O 1), b2 +0.87 (O 8); alone HR b1 0.632, b2 1.174, C 0.93
   sw106b (2014-04-16): starts 29; pooled O-E* b1 -0.81 (O 1), b2 -0.64 (O 7); alone HR b1 0.720, b2 0.835, C -1.16
   sw114b (2014-04-24): starts 23; pooled O-E* b1 +3.59 (O 7), b2 -0.23 (O 5); alone HR b1 2.344, b2 1.397, C undefined (no deficit in b1)
   sw100a (2015-04-10): starts 20; pooled O-E* b1 +3.39 (O 5), b2 +2.49 (O 3); alone HR b1 4.490, b2 4.871, C undefined (no deficit in b1)
   sw140a (2018-05-20): starts 19; pooled O-E* b1 -2.51 (O 0), b2 -0.63 (O 7); alone HR b1 0.319, b2 0.688, C -0.29
   sw133a (2016-05-12): starts 18; pooled O-E* b1 +0.00 (O 0), b2 +1.54 (O 10); alone HR b1 1.000, b2 1.888, C undefined (no deficit in b1)
   sw091a (2015-04-01): starts 17; pooled O-E* b1 -0.25 (O 1), b2 -1.60 (O 0); alone HR b1 0.929, b2 0.428, C -77.87
   sw134a (2016-05-13): starts 15; pooled O-E* b1 +0.61 (O 1), b2 +0.60 (O 1); alone HR b1 1.446, b2 1.698, C undefined (no deficit in b1)
   sw097a (2015-04-07): starts 13; pooled O-E* b1 -1.33 (O 2), b2 +2.10 (O 5); alone HR b1 0.658, b2 1.636, C 1.33
   sw078c (2015-03-19): starts 12; pooled O-E* b1 -0.07 (O 0), b2 -0.48 (O 0); alone HR b1 0.957, b2 0.814, C -5.47
   sw090b (2015-03-31): starts 12; pooled O-E* b1 -1.56 (O 0), b2 -1.21 (O 3); alone HR b1 0.422, b2 0.452, C -1.60
   sw078b (2015-03-19): starts 7; pooled O-E* b1 +0.00 (O 0), b2 +0.00 (O 0); alone HR b1 1.000, b2 1.000, C undefined (no deficit in b1)
   sw115b (2016-04-24): starts 6; pooled O-E* b1 +0.31 (O 1), b2 +1.46 (O 3); alone HR b1 1.136, b2 1.845, C undefined (no deficit in b1)
   sw091b (2015-04-01): starts 4; pooled O-E* b1 +0.51 (O 1), b2 -0.56 (O 1); alone HR b1 1.571, b2 0.737, C undefined (no deficit in b1)
   sw119a (2014-04-29): starts 2; pooled O-E* b1 +0.00 (O 0), b2 +0.00 (O 0); alone HR b1 1.000, b2 1.000, C undefined (no deficit in b1)
   sum over tags: O-E* b1 -35.46, b2 +44.24
```
