# Who adjusts: recorded output

Verbatim terminal output of the commands in [experiments/README.md](README.md#who-adjusts), run with Python 3.13.3 and xlrd 2.0.2. Recorded on 21 December 2026, after scoring, following review of [#901](https://github.com/DenisSergeevitch/whales2human/pull/901). The scored run and the recount were run once, before review; their output is copied here unchanged. The last block is **post hoc** (`who_adjusts_posthoc.py`, added after scoring) and is not part of the frozen plan.

## `who_adjusts.py "$D" --test`

```text
synthetic listener world: 1600 intervals, beta_pre -3.764, beta_post -5.994
synthetic caller world: 1596 intervals, beta_pre -0.033, beta_post -4.777
self-tests passed
```

## `who_adjusts_check.py "$D" --test`

```text
Self-tests passed (window edges, rotation, listener and caller worlds).
```

## `who_adjusts.py "$D" --gate`

```text
S19A: rows 3933, duplicate-flagged 457; candidate wearer rows: focal unknown 157, unknown end 2, duplicate flag 363, own overlap 0, origin blocked 6, no follow-up 50, retained 1002; intervals 1002, events 959, dates 14, tags with cases 20
S04: rows 847, duplicate-flagged 41; candidate wearer rows: focal unknown 0, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 12, retained 244; intervals 244, events 234, dates 2, tags with cases 3
S19A other codas within 60 s of an origin (pairs): began after 7865, began before, ended after 274, of which end more than 1 s after 9, ended in the 2 s before 357
S04 other codas within 60 s of an origin (pairs): began before, ended after 34, of which end more than 1 s after 2, began after 1426, ended in the 2 s before 75
S19A: events 959; rotations 499: E_rot_pre 30.719439, E_rot_post 265.537074
S04: events 234; rotations 499: E_rot_pre 8.983968, E_rot_post 49.939880
pooled: events 1193; rotations 499: E_rot_pre 39.703407, E_rot_post 315.476954
evidence floor (pooled events >= 100, E_rot_pre >= 20): met
```

## `who_adjusts_check.py "$D" --gate`

```text
S19A: 1002 intervals; 959 events; 20 tags; 14 dates
  focal unknown=157; unknown end=2; duplicate flag=363; own overlap=0; origin blocked=6; no follow-up=50; retained=1002
  E_rot_pre=30.719438878; E_rot_post=265.537074148; no separate floor
  60 s window: pre_crossing=274; recent_end=357; post_start=7969; pre_reaching_late=9
S04: 244 intervals; 234 events; 3 tags; 2 dates
  focal unknown=0; unknown end=0; duplicate flag=17; own overlap=1; origin blocked=0; no follow-up=12; retained=244
  E_rot_pre=8.983967936; E_rot_post=49.939879760; S04 sign-check floor passes (E_rot_pre >= 5)
  60 s window: pre_crossing=34; recent_end=75; post_start=1444; pre_reaching_late=2
pooled: 1246 intervals; 1193 events; 23 tags; 16 dates
  focal unknown=157; unknown end=2; duplicate flag=380; own overlap=1; origin blocked=6; no follow-up=62; retained=1246
  E_rot_pre=39.703406814; E_rot_post=315.476953908; pooled evidence floor passes (events >= 100; E_rot_pre >= 20)
  60 s window: pre_crossing=308; recent_end=432; post_start=9413; pre_reaching_late=11
```

## `who_adjusts.py "$D" (scored run)`

```text
S19A: rows 3933, duplicate-flagged 457; candidate wearer rows: focal unknown 157, unknown end 2, duplicate flag 363, own overlap 0, origin blocked 6, no follow-up 50, retained 1002; intervals 1002, events 959, dates 14, tags with cases 20
S04: rows 847, duplicate-flagged 41; candidate wearer rows: focal unknown 0, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 12, retained 244; intervals 244, events 234, dates 2, tags with cases 3
S19A other codas within 60 s of an origin (pairs): began after 7865, began before, ended after 274, of which end more than 1 s after 9, ended in the 2 s before 357
S04 other codas within 60 s of an origin (pairs): began before, ended after 34, of which end more than 1 s after 2, began after 1426, ended in the 2 s before 75
S19A: events 959; rotations 499: E_rot_pre 30.719439, E_rot_post 265.537074
S04: events 234; rotations 499: E_rot_pre 8.983968, E_rot_post 49.939880
pooled: events 1193; rotations 499: E_rot_pre 39.703407, E_rot_post 315.476954
evidence floor (pooled events >= 100, E_rot_pre >= 20): met
== Reproduction: T-465's model (z, a, w) on each cohort
   S19A: O 135, E_own 158.397566, HR 0.775679
   S04: O 31, E_own 39.769790, HR 0.676369
== Primary (pooled): x = (z_pre, z_post, a, w, run, on), strata = tag
intervals 1246, events 1193
pre: O 30, E_own 34.577449, E_rot 39.703407; beta -0.089537, HR 0.914355 (date jackknife 0.523235 to 1.597837); rotation p_lower 0.0280, p_upper 0.9740, p_two 0.0560
post: O 137, E_own 164.975153, E_rot 315.476954; beta -0.286843, HR 0.750630 (date jackknife 0.585377 to 0.962534); rotation p_lower 0.0020, p_upper 1.0000, p_two 0.0040
all coefficients: pre -0.089537, post -0.286843, a 0.127725, w -0.259792, run 0.052882, on 0.846876
without the dominant date 2015-03-02: beta_pre -0.288322, beta_post -0.384769
S04 alone: beta_pre -0.448063, beta_post -0.344191; S04 E_rot_pre 8.983968
== Band model (pooled): z_pre and z_post split at 3 s since the wearer's own end
   pre, early: O 30, E_own 34.095397, HR 0.944783 (date jackknife 0.533141 to 1.674255)
   pre, late: O 0, E_own 0.482052, HR 0.736589 (date jackknife 0.570606 to 0.950854)
   post, early: O 48, E_own 42.589460, HR 1.051792 (date jackknife 0.452007 to 2.447451)
   post, late: O 89, E_own 122.385693, HR 0.639124 (date jackknife 0.496870 to 0.822105)
VERDICT: not separable with these data
-- reported, not decisive
   primary on S19A alone: O_pre 25, E_own_pre 26.565871, HR_pre 1.033358 (date jackknife 0.555781 to 1.921312); O_post 111, E_own_post 132.775504, HR_post 0.764433 (0.558933 to 1.045488)
   primary on S04 alone: O_pre 5, E_own_pre 8.011578, HR_pre 0.638864 (clip jackknife 0.309052 to 1.320643); O_post 26, E_own_post 32.199649, HR_post 0.708794 (0.357432 to 1.405551)
   primary without run and on: HR_pre 0.808286, HR_post 0.746088
   caller check (IPI-near codas removed from both cues): O_pre 25, E_own_pre 21.138853, HR_pre 1.304888 (0.766196 to 2.222318); O_post 105, E_own_post 120.322236, HR_post 0.821480 (0.601548 to 1.121823)
      463.53 real       459.70 user         2.20 sys
```

## `who_adjusts_check.py "$D" (recount)`

```text
pooled primary (pre, post, a, w, run, on): beta=[-0.08953666927685748, -0.2868426002653811, 0.12772515804921702, -0.25979231452151735, 0.05288196302666562, 0.8468760085821985]; HR=[0.9143547357826076, 0.7506298684813457, 1.1362406731752244, 0.7712117386512335, 1.0543051907807033, 2.332349220044566]; HR jackknife 95% CI=[(0.5232352848425038, 1.597836780254098), (0.5853769204196538, 0.9625340183422183), (1.0673205213132417, 1.2096112101256848), (0.6883971667507021, 0.8639889507982956), (0.6222971195814484, 1.7862197981163082), (1.4691810716929892, 3.7026429138335963)]
pooled without 2015-03-02: beta=[-0.2883222293502453, -0.38476939302855323, 0.1122595351442266, -0.24715276649027287, -0.1545763368149872, 1.0090155277285675]; HR=[0.7495200359686853, 0.6806075709594506, 1.1188031917155805, 0.781021370523727, 0.8567780859354466, 2.7428993770112666]
S19A primary: beta=[0.03281399199999516, -0.26862082385191444, 0.1038377797181969, -0.24115492408205103, 0.01245144131851098, 0.9155896625142586]; HR=[1.033358308451384, 0.7644330554835816, 1.1094204698161088, 0.7857198900259305, 1.0125292832599064, 2.4982479408295206]; HR jackknife 95% CI=[(0.5557814577499787, 1.9213116572267408), (0.5589331418692546, 1.0454880066007206), (1.0063974072573356, 1.2229898149293192), (0.6779377001005443, 0.9106378734960465), (0.4783518798784444, 2.14322466908532), (1.3073343073588561, 4.774022022314872)]
S19A unsplit (z, a, w): beta=[-0.25401633433096893, 0.18105534882690208, -0.21334785550794605]; HR=[0.7756791317433323, 1.198481512003217, 0.8078750645420504]
S04 primary: beta=[-0.4480629082067967, -0.34419077086401706, 0.25167901842175805, -0.38645485940590363, 0.17441019445550654, 0.5709375926582346]; HR=[0.6388644929481175, 0.7087936979647702, 1.2861831299296054, 0.6794613959734666, 1.19054382014797, 1.7699257431060145]; HR jackknife 95% CI=[(0.3090524166568223, 1.3206427723976366), (0.3574315996427621, 1.4055514587313773), (0.8860753555154475, 1.8669597720085518), (0.4279064407846178, 1.0788989008244154), (0.5005486525964875, 2.8316819560697937), (0.7185854028618714, 4.359450002231039)]
S04 unsplit (z, a, w): beta=[-0.39101678077997915, 0.36105192497549277, -0.4663844195355112]; HR=[0.6763688059479404, 1.4348379628703403, 0.6272661043487413]
pooled band (early pre, late pre, early post, late post, a, w, run, on): beta=[-0.05680034783230252, -0.3057253451462994, 0.05049518264887534, -0.4476574525541893, 0.12561963928015957, -0.2553602366214599, 0.03736573783674753, 0.8594969949499238]; HR=[0.9447826784475459, 0.7365888993926455, 1.051791796492405, 0.6391235766879676, 1.133850813941319, 0.7746373949345259, 1.0380726138503387, 2.361972310849065]; HR jackknife 95% CI=[(0.5331410736775641, 1.6742553773569493), (0.5706063373720976, 0.9508538044060635), (0.45200739985992433, 2.4474510450748137), (0.4968695871964922, 0.8221049482686151), (1.0657302349422793, 1.2063256029749612), (0.6888406854014778, 0.8711202841934533), (0.6317105046374614, 1.7058363660495182), (1.5183289151308426, 3.6743772325095367)]
band O and E_own: [(30, 34.095396783027816), (0, 0.48205224248274536), (48, 42.58945994752864), (89, 122.38569305383822)]
pooled no-run-on: beta=[-0.21283894509778586, -0.29291209616148645, 0.21053622487597692, -0.2527762930785507]; HR=[0.8082863052059566, 0.7460877217893774, 1.2343397662172624, 0.7766416024937185]
pooled caller: beta=[0.2661170665145137, -0.19664726859327247, 0.11687605543403284, -0.2552230009356318, 0.15513860436503513, 0.7606881813754095]; HR=[1.3048878084133768, 0.8214803441319863, 1.1239801098298767, 0.7747437101236399, 1.1678198148119583, 2.1397482488203883]
S19A pre: O=25; E_own=26.565870875; E_rot=30.719438878
S19A post: O=111; E_own=132.775503537; E_rot=265.537074148
S04 pre: O=5; E_own=8.011578150; E_rot=8.983967936
S04 post: O=26; E_own=32.199649464; E_rot=49.939879760
pooled pre: O=30; E_own=34.577449026; E_rot=39.703406814
pooled post: O=137; E_own=164.975153001; E_rot=315.476953908
pre rotation p_lower=0.028; p_upper=0.974; p_two=0.056
post rotation p_lower=0.002; p_upper=1.0; p_two=0.004
Not separable with these data. Neither attribution passed the frozen decision rule.
      310.67 real       307.85 user         2.13 sys
```

## `who_adjusts_posthoc.py "$D" (post hoc, after review)`

```text
== Gate 'began after' (other codas, interval-coda pairs)
   S19A: scorer 7865, recount 7969, begin within 60 s and end after it 104
   S04: scorer 1426, recount 1444, begin within 60 s and end after it 18
== Spread of beta under 499 rotations vs the date jackknife (pooled primary)
   pre: observed beta -0.089537; rotation median 0.277706, mean 0.277995, SD 0.177228, 2.5% -0.093636, 97.5% 0.603366, at or below observed 13; date jackknife SE 0.284789
   pre: smallest HR below 1 detected (two-sided 0.05, power 0.8): with the jackknife SE 0.450; with the rotation SD 0.609
   post: observed beta -0.286843; rotation median 0.073183, mean 0.069148, SD 0.085027, 2.5% -0.105781, 97.5% 0.220182, at or below observed 0; date jackknife SE 0.126866
   post: smallest HR below 1 detected (two-sided 0.05, power 0.8): with the jackknife SE 0.701; with the rotation SD 0.788
== By date (pooled primary design): O and E_own
   2014-04-16: events 73; pre O 0, E_own 0.41; post O 3, E_own 5.86
   2014-04-24: events 23; pre O 3, E_own 1.39; post O 4, E_own 2.91
   2014-04-29: events 2; pre O 0, E_own 0.00; post O 0, E_own 0.00
   2015-03-02: events 378; pre O 14, E_own 13.31; post O 69, E_own 76.90
   2015-03-19: events 60; pre O 0, E_own 1.32; post O 8, E_own 8.14
   2015-03-26: events 184; pre O 3, E_own 5.43; post O 10, E_own 14.78
   2015-03-31: events 59; pre O 0, E_own 0.99; post O 2, E_own 7.13
   2015-04-01: events 21; pre O 0, E_own 1.13; post O 2, E_own 2.40
   2015-04-07: events 13; pre O 0, E_own 0.00; post O 3, E_own 3.87
   2015-04-10: events 67; pre O 5, E_own 2.17; post O 5, E_own 6.81
   2016-04-12: events 40; pre O 0, E_own 0.05; post O 1, E_own 2.90
   2016-04-24: events 6; pre O 0, E_own 0.00; post O 1, E_own 0.65
   2016-05-12: events 18; pre O 0, E_own 0.00; post O 0, E_own 0.00
   2016-05-13: events 15; pre O 0, E_own 0.36; post O 3, E_own 0.43
   2018-05-20: events 129; pre O 5, E_own 6.58; post O 16, E_own 21.07
   2018-05-23: events 105; pre O 0, E_own 1.43; post O 10, E_own 11.13

real	7m10.590s
user	11m8.533s
sys	0m3.724s
```
