# Run of T-208's plan: F04 reply test output

The F04 dates were scored once, after the development verdict and Amendment A were committed ([own-tag-reply-step1.md](own-tag-reply-step1.md)). They are reported only and never enter the verdict. Below are the full output of `own_tag_reply.py --f04` and the reply section of `own_tag_reply_check.py --f04`. The second implementation's step-1 lines match the first's and are left out here, along with its table-agreement listing of 121 unpaired sw100b rows. The last two blocks repeat the run with `--review`, the checks asked in the maintainer's review of #208, run after the F04 test.

First implementation (`own_tag_reply.py --f04`):

```text
run (frozen plan)
== 2015-04-01 sw091a/sw091b: rows 119/128
   nominal Delta (TagOn A - TagOn B) -2010 s; candidates 59
   window 9.755200 to 12.755200 s; in window 57; matches 57: A 25, B 24, conflict 6, third 2
   anchors 23
   clock offset = -2000.291567 + 0.000006125 t; residual median |r| 0.080 ms, max |r| 1.065 ms
   file medians (ms): sw091a002_7862 0.061 (n 6), sw091a002_7973 -1.028 (n 3), sw091a003_15105 -0.103 (n 6), sw091a003_15145 0.013 (n 8)
   per-file steps > 2 ms: 0; per-file clocks fitted: 0
   order check: 1.000000 of anchors with travel > -0.5 ms -> pass; anchor travel median 0.400 ms
   distance fixes 49: median 1.354 m, min -1.196, max 4.645
   depth check: 49 of 49 checked fixes pass (1.000000); unchecked 0 -> pass
   STATUS: built
== 2015-04-10 sw100a/sw100b: rows 47/173
   nominal Delta (TagOn A - TagOn B) -2751 s; candidates 0
   STATUS: not built (no candidates)
== 2016-05-12 sw133a/sw133b: rows 52/157
   STATUS: not built (no TagOnTime)
table agreement on scored tags ['sw091a', 'sw091b']: 245 of 245 paired rows within 1 ms on start and first gap; exceptions 0
######## F04 dates: reply test on 1 built pairs
== view: own tags; scored calls 55; conflict calls among the 39 comparison-2-eligible calls 3
   comparison 2, 0-0.25 s: calls 39, O 5, E 1.882247, O/E 2.656399 (exchange bootstrap 1.323098 to 8.094021)
   comparison 2, 0.25-2 s: calls 39, O 9, E 9.497565, O/E 0.947611 (exchange bootstrap 0.414475 to 1.129166)
   comparison 2, 2-5 s: calls 39, O 24, E 22.074695, O/E 1.087218 (exchange bootstrap 1.029294 to 1.259327)
   comparison 1, 0-0.25 s: calls 43, O 5, E 1.680126, O/E 2.975968 (exchange bootstrap withheld, 56 undefined draws)
   comparison 1, 0.25-2 s: calls 43, O 11, E 14.762632, O/E 0.745125 (exchange bootstrap 0.000000 to 0.940909)
   comparison 1, 2-5 s: calls 43, O 27, E 25.316993, O/E 1.066477 (exchange bootstrap 1.034480 to 1.600000)
   comparison 2, 0.25-2 s by date: 2015-04-01 O 9 E 9.497565 O/E 0.947611
   comparison 2, 0.25-2 s by direction: sw091a->sw091b O 3 E 2.977999; sw091b->sw091a O 6 E 6.519566
   comparison 2, 0.25-2 s leaving one date out: without 2015-04-01 nan
   comparison 1, 0.25-2 s by date: 2015-04-01 O 11 E 14.762632 O/E 0.745125
   comparison 1, 0.25-2 s by direction: sw091a->sw091b O 5 E 8.255596; sw091b->sw091a O 6 E 6.507036
   comparison 1, 0.25-2 s leaving one date out: without 2015-04-01 nan
== view: single tag (copies on the listener tag); scored calls 38
   comparison 2, 0-0.25 s: calls 29, O 2, E 0.686901, O/E 2.911627 (exchange bootstrap withheld, 56 undefined draws)
   comparison 2, 0.25-2 s: calls 29, O 7, E 5.058983, O/E 1.383677 (exchange bootstrap withheld, 56 undefined draws)
   comparison 2, 2-5 s: calls 29, O 19, E 15.743851, O/E 1.206820 (exchange bootstrap withheld, 56 undefined draws)
   comparison 1, 0-0.25 s: calls 33, O 2, E 1.000318, O/E 1.999364 (exchange bootstrap withheld, 56 undefined draws)
   comparison 1, 0.25-2 s: calls 33, O 9, E 10.783786, O/E 0.834586 (exchange bootstrap 0.000000 to 1.090842)
   comparison 1, 2-5 s: calls 33, O 22, E 18.691993, O/E 1.176975 (exchange bootstrap 0.727273 to 1.353495)
   comparison 2, 0.25-2 s by date: 2015-04-01 O 7 E 5.058983 O/E 1.383677
   comparison 2, 0.25-2 s by direction: sw091a->sw091b O 3 E 2.406571; sw091b->sw091a O 4 E 2.652412
   comparison 2, 0.25-2 s leaving one date out: without 2015-04-01 nan
   comparison 1, 0.25-2 s by date: 2015-04-01 O 9 E 10.783786 O/E 0.834586
   comparison 1, 0.25-2 s by direction: sw091a->sw091b O 5 E 5.943096; sw091b->sw091a O 4 E 4.840690
   comparison 1, 0.25-2 s leaving one date out: without 2015-04-01 nan
-- missed marks: share with a copy on the listener tag, overlapped 5/7, not overlapped 27/32; difference 0.129464 (-0.125000 to 0.333333) -> masking not shown
-- distance: own-tag calls eligible in either comparison 48, travel median 0.667 ms, share > 100 ms 0.000000
   2015-04-01: distance median 1.024 m, range -1.196 to 4.445 (n 48)
-- mutually blind starts: O 1, E 0.076923, Poisson tail 0.074039
-- near/far (comparison 2, 0.25-2 s; median travel 1.395 ms, calls at the median left out): near O/E 0.824093 (n 19), far O/E 1.064123 (n 19)
```

Second implementation (`own_tag_reply_check.py --f04`), from its reply section on:

```text
own-tag comparison=2
  pooled: eligible=39 exchanges=2 conflicts=3
    [0,0.25] O=5 E=1.882247 O/E=2.656399 CI=[1.323098,8.094021] undefined_draws=0
    (0.25,2] O=9 E=9.497565 O/E=0.947611 CI=[0.414475,1.129166] undefined_draws=0
    (2,5] O=24 E=22.074695 O/E=1.087218 CI=[1.029294,1.259327] undefined_draws=0
  2015-04-01: eligible=39 conflicts=3
    [0,0.25] O=5 E=1.882247 O/E=2.656399
    (0.25,2] O=9 E=9.497565 O/E=0.947611
    (2,5] O=24 E=22.074695 O/E=1.087218
  2015-04-10: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  2016-05-12: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw091a->sw091b: eligible=17 conflicts=1
    [0,0.25] O=2 E=0.728411 O/E=2.745702
    (0.25,2] O=3 E=2.977999 O/E=1.007388
    (2,5] O=12 E=10.905975 O/E=1.100314
  sw091b->sw091a: eligible=22 conflicts=2
    [0,0.25] O=3 E=1.153836 O/E=2.600022
    (0.25,2] O=6 E=6.519566 O/E=0.920307
    (2,5] O=12 E=11.168720 O/E=1.074429
  sw100a->sw100b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw100b->sw100a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133a->sw133b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133b->sw133a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-01: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-10: eligible=39 conflicts=3
    [0,0.25] O=5 E=1.882247 O/E=2.656399
    (0.25,2] O=9 E=9.497565 O/E=0.947611
    (2,5] O=24 E=22.074695 O/E=1.087218
  without 2016-05-12: eligible=39 conflicts=3
    [0,0.25] O=5 E=1.882247 O/E=2.656399
    (0.25,2] O=9 E=9.497565 O/E=0.947611
    (2,5] O=24 E=22.074695 O/E=1.087218
own-tag comparison=1
  pooled: eligible=43 exchanges=3 conflicts=2
    [0,0.25] O=5 E=1.680126 O/E=2.975968 CI=[n/a,n/a] undefined_draws=56
    (0.25,2] O=11 E=14.762632 O/E=0.745125 CI=[0.000000,0.940909] undefined_draws=0
    (2,5] O=27 E=25.316993 O/E=1.066477 CI=[1.034480,1.600000] undefined_draws=0
  2015-04-01: eligible=43 conflicts=2
    [0,0.25] O=5 E=1.680126 O/E=2.975968
    (0.25,2] O=11 E=14.762632 O/E=0.745125
    (2,5] O=27 E=25.316993 O/E=1.066477
  2015-04-10: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  2016-05-12: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw091a->sw091b: eligible=24 conflicts=1
    [0,0.25] O=3 E=0.824128 O/E=3.640213
    (0.25,2] O=5 E=8.255596 O/E=0.605650
    (2,5] O=16 E=13.388253 O/E=1.195077
  sw091b->sw091a: eligible=19 conflicts=1
    [0,0.25] O=2 E=0.855998 O/E=2.336454
    (0.25,2] O=6 E=6.507036 O/E=0.922079
    (2,5] O=11 E=11.928739 O/E=0.922143
  sw100a->sw100b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw100b->sw100a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133a->sw133b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133b->sw133a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-01: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-10: eligible=43 conflicts=2
    [0,0.25] O=5 E=1.680126 O/E=2.975968
    (0.25,2] O=11 E=14.762632 O/E=0.745125
    (2,5] O=27 E=25.316993 O/E=1.066477
  without 2016-05-12: eligible=43 conflicts=2
    [0,0.25] O=5 E=1.680126 O/E=2.975968
    (0.25,2] O=11 E=14.762632 O/E=0.745125
    (2,5] O=27 E=25.316993 O/E=1.066477
single-tag comparison=2
  pooled: eligible=29 exchanges=3 conflicts=0
    [0,0.25] O=2 E=0.686901 O/E=2.911627 CI=[n/a,n/a] undefined_draws=56
    (0.25,2] O=7 E=5.058983 O/E=1.383677 CI=[n/a,n/a] undefined_draws=56
    (2,5] O=19 E=15.743851 O/E=1.206820 CI=[n/a,n/a] undefined_draws=56
  2015-04-01: eligible=29 conflicts=0
    [0,0.25] O=2 E=0.686901 O/E=2.911627
    (0.25,2] O=7 E=5.058983 O/E=1.383677
    (2,5] O=19 E=15.743851 O/E=1.206820
  2015-04-10: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  2016-05-12: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw091a->sw091b: eligible=14 conflicts=0
    [0,0.25] O=1 E=0.299840 O/E=3.335115
    (0.25,2] O=3 E=2.406571 O/E=1.246587
    (2,5] O=11 E=8.477404 O/E=1.297567
  sw091b->sw091a: eligible=15 conflicts=0
    [0,0.25] O=1 E=0.387061 O/E=2.583569
    (0.25,2] O=4 E=2.652412 O/E=1.508061
    (2,5] O=8 E=7.266447 O/E=1.100951
  sw100a->sw100b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw100b->sw100a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133a->sw133b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133b->sw133a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-01: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-10: eligible=29 conflicts=0
    [0,0.25] O=2 E=0.686901 O/E=2.911627
    (0.25,2] O=7 E=5.058983 O/E=1.383677
    (2,5] O=19 E=15.743851 O/E=1.206820
  without 2016-05-12: eligible=29 conflicts=0
    [0,0.25] O=2 E=0.686901 O/E=2.911627
    (0.25,2] O=7 E=5.058983 O/E=1.383677
    (2,5] O=19 E=15.743851 O/E=1.206820
single-tag comparison=1
  pooled: eligible=33 exchanges=3 conflicts=0
    [0,0.25] O=2 E=1.000318 O/E=1.999364 CI=[n/a,n/a] undefined_draws=56
    (0.25,2] O=9 E=10.783786 O/E=0.834586 CI=[0.000000,1.090842] undefined_draws=0
    (2,5] O=22 E=18.691993 O/E=1.176975 CI=[0.727273,1.353495] undefined_draws=0
  2015-04-01: eligible=33 conflicts=0
    [0,0.25] O=2 E=1.000318 O/E=1.999364
    (0.25,2] O=9 E=10.783786 O/E=0.834586
    (2,5] O=22 E=18.691993 O/E=1.176975
  2015-04-10: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  2016-05-12: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw091a->sw091b: eligible=19 conflicts=0
    [0,0.25] O=1 E=0.522205 O/E=1.914958
    (0.25,2] O=5 E=5.943096 O/E=0.841312
    (2,5] O=14 E=9.962292 O/E=1.405299
  sw091b->sw091a: eligible=14 conflicts=0
    [0,0.25] O=1 E=0.478114 O/E=2.091553
    (0.25,2] O=4 E=4.840690 O/E=0.826329
    (2,5] O=8 E=8.729701 O/E=0.916412
  sw100a->sw100b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw100b->sw100a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133a->sw133b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133b->sw133a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-01: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-10: eligible=33 conflicts=0
    [0,0.25] O=2 E=1.000318 O/E=1.999364
    (0.25,2] O=9 E=10.783786 O/E=0.834586
    (2,5] O=22 E=18.691993 O/E=1.176975
  without 2016-05-12: eligible=33 conflicts=0
    [0,0.25] O=2 E=1.000318 O/E=1.999364
    (0.25,2] O=9 E=10.783786 O/E=0.834586
    (2,5] O=22 E=18.691993 O/E=1.176975
masking: overlap=5/7 (0.714286) no_overlap=27/32 (0.843750) deficit=0.129464 CI=[-0.125000,0.333333] undefined_draws=0 present=no
secondary pooled: fix_distance_m n=49 min/q25/median/q75/max=-1.195929/0.277666/1.354385/3.721754/4.644854; eligible_distance_m n=48 min/q25/median/q75/max=-1.195929/0.281398/1.023967/3.640279/4.445417; travel_gt_100ms=0/48 (0.000000)
secondary 2015-04-01: fix_distance_m n=49 min/q25/median/q75/max=-1.195929/0.277666/1.354385/3.721754/4.644854; eligible_distance_m n=48 min/q25/median/q75/max=-1.195929/0.281398/1.023967/3.640279/4.445417; travel_gt_100ms=0/48 (0.000000)
mutually blind: O=1 E=0.076923 poisson_tail=0.074039 anticipation=no
near/far cutoff_m=2.142342 equal=1
  near: n=19 O=3 E=3.640368 O/E=0.824093
  far: n=19 O=6 E=5.638447 O/E=1.064123
```

First implementation (`own_tag_reply.py --f04 --review`), from the reply test on:

```text
######## F04 dates: reply test on 1 built pairs
-- review sw091a/sw091b: held-out anchor error (ms) median 0.111, max 1.082 (n 23)
-- review sw091a/sw091b: 6 conflict copies on sw091a left out of its calls and starts
-- review sw091a/sw091b: 6 conflict copies on sw091b left out of its calls and starts
== view: own tags; scored calls 47; conflict calls among the 37 comparison-2-eligible calls 0
   comparison 2, 0-0.25 s: calls 37, O 4, E 1.882247, O/E 2.125119 (exchange bootstrap withheld, 56 undefined draws)
   comparison 2, 0.25-2 s: calls 37, O 9, E 8.497565, O/E 1.059127 (exchange bootstrap withheld, 56 undefined draws)
   comparison 2, 2-5 s: calls 37, O 24, E 20.074695, O/E 1.195535 (exchange bootstrap withheld, 56 undefined draws)
   comparison 1, 0-0.25 s: calls 41, O 5, E 1.480126, O/E 3.378091 (exchange bootstrap withheld, 56 undefined draws)
   comparison 1, 0.25-2 s: calls 41, O 11, E 13.962632, O/E 0.787817 (exchange bootstrap 0.000000 to 0.940909)
   comparison 1, 2-5 s: calls 41, O 27, E 24.116993, O/E 1.119543 (exchange bootstrap 1.034480 to 1.600000)
   comparison 2, 0.25-2 s by date: 2015-04-01 O 9 E 8.497565 O/E 1.059127
   comparison 2, 0.25-2 s by direction: sw091a->sw091b O 3 E 2.977999; sw091b->sw091a O 6 E 5.519566
   comparison 2, 0.25-2 s leaving one date out: without 2015-04-01 nan
   comparison 1, 0.25-2 s by date: 2015-04-01 O 11 E 13.962632 O/E 0.787817
   comparison 1, 0.25-2 s by direction: sw091a->sw091b O 5 E 7.855596; sw091b->sw091a O 6 E 6.107036
   comparison 1, 0.25-2 s leaving one date out: without 2015-04-01 nan
== view: single tag (copies on the listener tag); scored calls 38
   comparison 2, 0-0.25 s: calls 31, O 2, E 0.723938, O/E 2.762667 (exchange bootstrap 0.000000 to 27.000000)
   comparison 2, 0.25-2 s: calls 31, O 7, E 5.318242, O/E 1.316224 (exchange bootstrap 0.000000 to 1.458967)
   comparison 2, 2-5 s: calls 31, O 20, E 16.299407, O/E 1.227039 (exchange bootstrap 1.084212 to 3.600000)
   comparison 1, 0-0.25 s: calls 33, O 2, E 1.000318, O/E 1.999364 (exchange bootstrap withheld, 56 undefined draws)
   comparison 1, 0.25-2 s: calls 33, O 9, E 10.783786, O/E 0.834586 (exchange bootstrap 0.000000 to 1.090842)
   comparison 1, 2-5 s: calls 33, O 22, E 18.691993, O/E 1.176975 (exchange bootstrap 0.727273 to 1.353495)
   comparison 2, 0.25-2 s by date: 2015-04-01 O 7 E 5.318242 O/E 1.316224
   comparison 2, 0.25-2 s by direction: sw091a->sw091b O 3 E 2.406571; sw091b->sw091a O 4 E 2.911672
   comparison 2, 0.25-2 s leaving one date out: without 2015-04-01 nan
   comparison 1, 0.25-2 s by date: 2015-04-01 O 9 E 10.783786 O/E 0.834586
   comparison 1, 0.25-2 s by direction: sw091a->sw091b O 5 E 5.943096; sw091b->sw091a O 4 E 4.840690
   comparison 1, 0.25-2 s leaving one date out: without 2015-04-01 nan
-- missed marks: share with a copy on the listener tag, overlapped 3/5, not overlapped 27/32; difference 0.243750 (withheld, 56 undefined draws) -> masking not shown
-- distance: own-tag calls eligible in either comparison 46, travel median 0.871 ms, share > 100 ms 0.000000
   2015-04-01: distance median 1.337 m, range -1.196 to 4.445 (n 46)
-- mutually blind starts: O 0, E 0.076923, Poisson tail 1.000000
-- near/far (comparison 2, 0.25-2 s; median travel 1.550 ms, calls at the median left out): near O/E 1.049275 (n 18), far O/E 1.237935 (n 18)
```

Second implementation (`own_tag_reply_check.py --f04 --review`), from its review section on:

```text
Maintainer review: held-out clock and conflict-copy sensitivity (not part of verdict)
  2015-04-01 sw091a/sw091b held-out clock: n=23 undefined=0 median_ms=0.111 max_ms=1.082
  2015-04-01 sw091a/sw091b wearer copies removed: sw091a=6 sw091b=6
own-tag comparison=2
  pooled: eligible=37 exchanges=3 conflicts=0
    [0,0.25] O=4 E=1.882247 O/E=2.125119 CI=[n/a,n/a] undefined_draws=56
    (0.25,2] O=9 E=8.497565 O/E=1.059127 CI=[n/a,n/a] undefined_draws=56
    (2,5] O=24 E=20.074695 O/E=1.195535 CI=[n/a,n/a] undefined_draws=56
  2015-04-01: eligible=37 conflicts=0
    [0,0.25] O=4 E=1.882247 O/E=2.125119
    (0.25,2] O=9 E=8.497565 O/E=1.059127
    (2,5] O=24 E=20.074695 O/E=1.195535
  2015-04-10: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  2016-05-12: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw091a->sw091b: eligible=16 conflicts=0
    [0,0.25] O=2 E=0.728411 O/E=2.745702
    (0.25,2] O=3 E=2.977999 O/E=1.007388
    (2,5] O=12 E=9.905975 O/E=1.211390
  sw091b->sw091a: eligible=21 conflicts=0
    [0,0.25] O=2 E=1.153836 O/E=1.733348
    (0.25,2] O=6 E=5.519566 O/E=1.087042
    (2,5] O=12 E=10.168720 O/E=1.180090
  sw100a->sw100b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw100b->sw100a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133a->sw133b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133b->sw133a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-01: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-10: eligible=37 conflicts=0
    [0,0.25] O=4 E=1.882247 O/E=2.125119
    (0.25,2] O=9 E=8.497565 O/E=1.059127
    (2,5] O=24 E=20.074695 O/E=1.195535
  without 2016-05-12: eligible=37 conflicts=0
    [0,0.25] O=4 E=1.882247 O/E=2.125119
    (0.25,2] O=9 E=8.497565 O/E=1.059127
    (2,5] O=24 E=20.074695 O/E=1.195535
own-tag comparison=1
  pooled: eligible=41 exchanges=3 conflicts=0
    [0,0.25] O=5 E=1.480126 O/E=3.378091 CI=[n/a,n/a] undefined_draws=56
    (0.25,2] O=11 E=13.962632 O/E=0.787817 CI=[0.000000,0.940909] undefined_draws=0
    (2,5] O=27 E=24.116993 O/E=1.119543 CI=[1.034480,1.600000] undefined_draws=0
  2015-04-01: eligible=41 conflicts=0
    [0,0.25] O=5 E=1.480126 O/E=3.378091
    (0.25,2] O=11 E=13.962632 O/E=0.787817
    (2,5] O=27 E=24.116993 O/E=1.119543
  2015-04-10: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  2016-05-12: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw091a->sw091b: eligible=23 conflicts=0
    [0,0.25] O=3 E=0.724128 O/E=4.142916
    (0.25,2] O=5 E=7.855596 O/E=0.636489
    (2,5] O=16 E=12.788253 O/E=1.251148
  sw091b->sw091a: eligible=18 conflicts=0
    [0,0.25] O=2 E=0.755998 O/E=2.645509
    (0.25,2] O=6 E=6.107036 O/E=0.982473
    (2,5] O=11 E=11.328739 O/E=0.970982
  sw100a->sw100b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw100b->sw100a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133a->sw133b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133b->sw133a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-01: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-10: eligible=41 conflicts=0
    [0,0.25] O=5 E=1.480126 O/E=3.378091
    (0.25,2] O=11 E=13.962632 O/E=0.787817
    (2,5] O=27 E=24.116993 O/E=1.119543
  without 2016-05-12: eligible=41 conflicts=0
    [0,0.25] O=5 E=1.480126 O/E=3.378091
    (0.25,2] O=11 E=13.962632 O/E=0.787817
    (2,5] O=27 E=24.116993 O/E=1.119543
single-tag comparison=2
  pooled: eligible=31 exchanges=3 conflicts=0
    [0,0.25] O=2 E=0.723938 O/E=2.762667 CI=[0.000000,27.000000] undefined_draws=0
    (0.25,2] O=7 E=5.318242 O/E=1.316224 CI=[0.000000,1.458967] undefined_draws=0
    (2,5] O=20 E=16.299407 O/E=1.227039 CI=[1.084212,3.600000] undefined_draws=0
  2015-04-01: eligible=31 conflicts=0
    [0,0.25] O=2 E=0.723938 O/E=2.762667
    (0.25,2] O=7 E=5.318242 O/E=1.316224
    (2,5] O=20 E=16.299407 O/E=1.227039
  2015-04-10: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  2016-05-12: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw091a->sw091b: eligible=14 conflicts=0
    [0,0.25] O=1 E=0.299840 O/E=3.335115
    (0.25,2] O=3 E=2.406571 O/E=1.246587
    (2,5] O=11 E=8.477404 O/E=1.297567
  sw091b->sw091a: eligible=17 conflicts=0
    [0,0.25] O=1 E=0.424098 O/E=2.357943
    (0.25,2] O=4 E=2.911672 O/E=1.373781
    (2,5] O=9 E=7.822003 O/E=1.150600
  sw100a->sw100b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw100b->sw100a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133a->sw133b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133b->sw133a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-01: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-10: eligible=31 conflicts=0
    [0,0.25] O=2 E=0.723938 O/E=2.762667
    (0.25,2] O=7 E=5.318242 O/E=1.316224
    (2,5] O=20 E=16.299407 O/E=1.227039
  without 2016-05-12: eligible=31 conflicts=0
    [0,0.25] O=2 E=0.723938 O/E=2.762667
    (0.25,2] O=7 E=5.318242 O/E=1.316224
    (2,5] O=20 E=16.299407 O/E=1.227039
single-tag comparison=1
  pooled: eligible=33 exchanges=3 conflicts=0
    [0,0.25] O=2 E=1.000318 O/E=1.999364 CI=[n/a,n/a] undefined_draws=56
    (0.25,2] O=9 E=10.783786 O/E=0.834586 CI=[0.000000,1.090842] undefined_draws=0
    (2,5] O=22 E=18.691993 O/E=1.176975 CI=[0.727273,1.353495] undefined_draws=0
  2015-04-01: eligible=33 conflicts=0
    [0,0.25] O=2 E=1.000318 O/E=1.999364
    (0.25,2] O=9 E=10.783786 O/E=0.834586
    (2,5] O=22 E=18.691993 O/E=1.176975
  2015-04-10: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  2016-05-12: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw091a->sw091b: eligible=19 conflicts=0
    [0,0.25] O=1 E=0.522205 O/E=1.914958
    (0.25,2] O=5 E=5.943096 O/E=0.841312
    (2,5] O=14 E=9.962292 O/E=1.405299
  sw091b->sw091a: eligible=14 conflicts=0
    [0,0.25] O=1 E=0.478114 O/E=2.091553
    (0.25,2] O=4 E=4.840690 O/E=0.826329
    (2,5] O=8 E=8.729701 O/E=0.916412
  sw100a->sw100b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw100b->sw100a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133a->sw133b: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  sw133b->sw133a: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-01: eligible=0 conflicts=0
    [0,0.25] O=0 E=0.000000 O/E=n/a
    (0.25,2] O=0 E=0.000000 O/E=n/a
    (2,5] O=0 E=0.000000 O/E=n/a
  without 2015-04-10: eligible=33 conflicts=0
    [0,0.25] O=2 E=1.000318 O/E=1.999364
    (0.25,2] O=9 E=10.783786 O/E=0.834586
    (2,5] O=22 E=18.691993 O/E=1.176975
  without 2016-05-12: eligible=33 conflicts=0
    [0,0.25] O=2 E=1.000318 O/E=1.999364
    (0.25,2] O=9 E=10.783786 O/E=0.834586
    (2,5] O=22 E=18.691993 O/E=1.176975
masking: overlap=3/5 (0.600000) no_overlap=27/32 (0.843750) deficit=0.243750 CI=[n/a,n/a] undefined_draws=56 present=undetermined
secondary pooled: fix_distance_m n=49 min/q25/median/q75/max=-1.195929/0.277666/1.354385/3.721754/4.644854; eligible_distance_m n=46 min/q25/median/q75/max=-1.195929/0.278910/1.337443/3.643123/4.445417; travel_gt_100ms=0/46 (0.000000)
secondary 2015-04-01: fix_distance_m n=49 min/q25/median/q75/max=-1.195929/0.277666/1.354385/3.721754/4.644854; eligible_distance_m n=46 min/q25/median/q75/max=-1.195929/0.278910/1.337443/3.643123/4.445417; travel_gt_100ms=0/46 (0.000000)
mutually blind: O=0 E=0.076923 poisson_tail=1.000000 anticipation=no
near/far cutoff_m=2.381156 equal=1
  near: n=18 O=3 E=2.859118 O/E=1.049275
  far: n=18 O=6 E=4.846780 O/E=1.237935
```
