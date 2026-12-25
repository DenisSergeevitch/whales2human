# Run of T-208's plan: step 1 output before any reply timing

Printed by `own_tag_reply.py` (first implementation) at the commit that adds this file. The second implementation, `own_tag_reply_check.py`, printed the same counts, anchors, clock and checks for every pair, in both modes.

Frozen plan (`--step1`):

```text
run (frozen plan)
== 2014-04-16 sw106a/sw106b: rows 105/68
   nominal Delta (TagOn A - TagOn B) -12898 s; candidates 0
   STATUS: not built (no candidates)
== 2014-04-24 sw114a/sw114b: rows 1/50
   nominal Delta (TagOn A - TagOn B) -4286 s; candidates 0
   STATUS: not built (no candidates)
== 2014-04-29 sw119a/sw119b: rows 95/94
   nominal Delta (TagOn A - TagOn B) -1870 s; candidates 69
   window -0.173200 to 2.826800 s; in window 69; matches 69: A 6, B 15, conflict 37, third 11
   anchors 5
   STATUS: not built (fewer than ten anchors)
== 2015-03-19 sw078a/sw078b: rows 182/14
   nominal Delta (TagOn A - TagOn B) -4883 s; candidates 0
   STATUS: not built (no candidates)
== 2015-03-19 sw078a/sw078c: rows 182/58
   nominal Delta (TagOn A - TagOn B) -6066 s; candidates 0
   STATUS: not built (no candidates)
== 2015-03-19 sw078b/sw078c: rows 14/58
   nominal Delta (TagOn A - TagOn B) -1183 s; candidates 4
   window -59.615700 to -56.615700 s; in window 4; matches 4: third 4
   STATUS: not built (fewer than five matches)
== 2015-03-31 sw090a/sw090b: rows 333/295
   nominal Delta (TagOn A - TagOn B) 2150 s; candidates 0
   STATUS: not built (no candidates)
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
```

Amendment A (`--step1 --hour`):

```text
run (Amendment A: whole-hour nominal)
== 2014-04-16 sw106a/sw106b: rows 105/68
   nominal Delta (TagOn A - TagOn B + k * 3600 s) -12898 s (k 0); candidates 0
   STATUS: not built (no candidates)
== 2014-04-24 sw114a/sw114b: rows 1/50
   nominal Delta (TagOn A - TagOn B + k * 3600 s) -4286 s (k 0); candidates 0
   STATUS: not built (no candidates)
== 2014-04-29 sw119a/sw119b: rows 95/94
   nominal Delta (TagOn A - TagOn B + k * 3600 s) -1870 s (k 0); candidates 69
   window -0.173200 to 2.826800 s; in window 69; matches 69: A 6, B 15, conflict 37, third 11
   anchors 5
   STATUS: not built (fewer than ten anchors)
== 2015-03-19 sw078a/sw078b: rows 182/14
   nominal Delta (TagOn A - TagOn B + k * 3600 s) -4883 s (k 0); candidates 0
   STATUS: not built (no candidates)
== 2015-03-19 sw078a/sw078c: rows 182/58
   nominal Delta (TagOn A - TagOn B + k * 3600 s) -2466 s (k 1); candidates 9
   window -0.886200 to 2.113800 s; in window 9; matches 9: A 5, B 3, third 1
   anchors 0
   STATUS: not built (fewer than ten anchors)
== 2015-03-19 sw078b/sw078c: rows 14/58
   nominal Delta (TagOn A - TagOn B + k * 3600 s) -1183 s (k 0); candidates 4
   window -59.615700 to -56.615700 s; in window 4; matches 4: third 4
   STATUS: not built (fewer than five matches)
== 2015-03-31 sw090a/sw090b: rows 333/295
   nominal Delta (TagOn A - TagOn B + k * 3600 s) -1450 s (k -1); candidates 169
   window 0.194300 to 3.194300 s; in window 169; matches 169: A 61, B 13, conflict 8, third 87
   anchors 1
   STATUS: not built (fewer than ten anchors)
== 2015-04-01 sw091a/sw091b: rows 119/128
   nominal Delta (TagOn A - TagOn B + k * 3600 s) -2010 s (k 0); candidates 59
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
   nominal Delta (TagOn A - TagOn B + k * 3600 s) -2751 s (k 0); candidates 0
   STATUS: not built (no candidates)
== 2016-05-12 sw133a/sw133b: rows 52/157
   STATUS: not built (no TagOnTime)
table agreement on scored tags ['sw091a', 'sw091b']: 245 of 245 paired rows within 1 ms on start and first gap; exceptions 0
```

Development (`--dev`, frozen plan):

```text
######## development: reply test on 0 built pairs
VERDICT: failed instrument (no development pair passed step 1)
```

## Second implementation, step 1 (appended after the F04 test)

Full output of `own_tag_reply_check.py --step1`. It includes the plan's report of third-whale calls outside the travel bound and the table check's unpaired rows, which the first implementation printed only later, in `--diagnostics`.

```text
checksums: 19 verified
2014-04-16 sw106a/sw106b
  nominal_s=-12898.000000 candidates=0 window_delta_minus_nominal_s=n/a in_window=0 matches=0 A=0 B=0 third=0 conflict=0 unknown=0
  fail: fewer than five matches; anchors/clock/residual/step/order/depth/distance=n/a
  table sw106a: agree=104/104 paired, unpaired=1
    sw106a002_9999 TsTo=10009.127800 nClicks=23: unpaired
  table sw106b: agree=66/66 paired, unpaired=2
    sw106b004_27027 TsTo=27044.519200 nClicks=6: unpaired
    sw106b004_27027 TsTo=27048.613500 nClicks=6: unpaired
2014-04-24 sw114a/sw114b
  nominal_s=-4286.000000 candidates=0 window_delta_minus_nominal_s=n/a in_window=0 matches=0 A=0 B=0 third=0 conflict=0 unknown=0
  fail: fewer than five matches; anchors/clock/residual/step/order/depth/distance=n/a
  table sw114a: agree=1/1 paired, unpaired=0
  table sw114b: agree=49/49 paired, unpaired=1
    sw114b001_3534 TsTo=3569.475300 nClicks=6: unpaired
2014-04-29 sw119a/sw119b
  nominal_s=-1870.000000 candidates=69 window_delta_minus_nominal_s=[-0.173200,2.826800] in_window=69 matches=69 A=6 B=15 third=11 conflict=37 unknown=0
  anchors=5 order=5/5 (1.000000)
  fail: fewer than ten anchors; clock/residual/step/depth/distance=n/a
  table sw119a: agree=95/95 paired, unpaired=0
  table sw119b: agree=93/93 paired, unpaired=1
    sw119b001_1020 TsTo=1033.363600 nClicks=5: unpaired
2015-03-19 sw078a/sw078b
  nominal_s=-4883.000000 candidates=0 window_delta_minus_nominal_s=n/a in_window=0 matches=0 A=0 B=0 third=0 conflict=0 unknown=0
  fail: fewer than five matches; anchors/clock/residual/step/order/depth/distance=n/a
  table sw078a: agree=177/177 paired, unpaired=5
    sw078a001_3209 TsTo=3233.700000 nClicks=17: unpaired
    sw078a001_3209 TsTo=3252.909500 nClicks=39: unpaired
    sw078a001_3209 TsTo=3287.531700 nClicks=10: unpaired
    sw078a001_3209 TsTo=3293.444300 nClicks=8: unpaired
    sw078a002_8636 TsTo=8782.488000 nClicks=6: unpaired
  table sw078b: agree=13/13 paired, unpaired=1
    sw078b001_1935 TsTo=1960.066100 nClicks=13: unpaired
2015-03-19 sw078a/sw078c
  nominal_s=-6066.000000 candidates=0 window_delta_minus_nominal_s=n/a in_window=0 matches=0 A=0 B=0 third=0 conflict=0 unknown=0
  fail: fewer than five matches; anchors/clock/residual/step/order/depth/distance=n/a
  table sw078a: agree=177/177 paired, unpaired=5
    sw078a001_3209 TsTo=3233.700000 nClicks=17: unpaired
    sw078a001_3209 TsTo=3252.909500 nClicks=39: unpaired
    sw078a001_3209 TsTo=3287.531700 nClicks=10: unpaired
    sw078a001_3209 TsTo=3293.444300 nClicks=8: unpaired
    sw078a002_8636 TsTo=8782.488000 nClicks=6: unpaired
  table sw078c: agree=57/57 paired, unpaired=1
    sw078c001_695 TsTo=717.449600 nClicks=13: unpaired
2015-03-19 sw078b/sw078c
  nominal_s=-1183.000000 candidates=4 window_delta_minus_nominal_s=[-59.615700,-56.615700] in_window=4 matches=4 A=0 B=0 third=4 conflict=0 unknown=0
  fail: fewer than five matches; anchors/clock/residual/step/order/depth/distance=n/a
  table sw078b: agree=13/13 paired, unpaired=1
    sw078b001_1935 TsTo=1960.066100 nClicks=13: unpaired
  table sw078c: agree=57/57 paired, unpaired=1
    sw078c001_695 TsTo=717.449600 nClicks=13: unpaired
2015-03-31 sw090a/sw090b
  nominal_s=2150.000000 candidates=0 window_delta_minus_nominal_s=n/a in_window=0 matches=0 A=0 B=0 third=0 conflict=0 unknown=0
  fail: fewer than five matches; anchors/clock/residual/step/order/depth/distance=n/a
  table sw090a: agree=328/330 paired, unpaired=3
    sw090a001_587 TsTo=652.402700 nClicks=5: dt_s=0.000000 dgap_s=0.009561
    sw090a004_29065 TsTo=29161.615900 nClicks=6: unpaired
    sw090a005_32985 TsTo=32991.248700 nClicks=6: unpaired
    sw090a005_32985 TsTo=33042.493500 nClicks=6: unpaired
    sw090a005_33673 TsTo=33686.548700 nClicks=5: dt_s=0.000000 dgap_s=0.024994
  table sw090b: agree=290/290 paired, unpaired=5
    sw090b002_11617 TsTo=11679.338200 nClicks=6: unpaired
    sw090b004_27614 TsTo=27629.620500 nClicks=23: unpaired
    sw090b004_27614 TsTo=27642.938400 nClicks=21: unpaired
    sw090b005_32163 TsTo=32169.113300 nClicks=10: unpaired
    sw090b005_32219 TsTo=32256.619000 nClicks=6: unpaired
2015-04-01 sw091a/sw091b
  nominal_s=-2010.000000 candidates=59 window_delta_minus_nominal_s=[9.755200,12.755200] in_window=57 matches=57 A=25 B=24 third=2 conflict=6 unknown=0
  anchors=23 order=23/23 (1.000000)
  clock a_s=-2000.291567 b_s_per_s=0.000006 b_ppm=6.124705
  global residual_ms n=23 min/q25/median/q75/max=-1.065285/-0.127293/0.000000/0.078266/0.250309 MAD=0.079824
  steps=no cross_REC_anchors=0 eligible_REC_median_residual_ms=sw091a002_7862:6:0.061077,sw091a002_7973:3:-1.028065,sw091a003_15105:6:-0.102696,sw091a003_15145:8:0.012546
  depth=49/49 (1.000000) unchecked=0
  distance_m n=49 min/q25/median/q75/max=-1.195929/0.277666/1.354385/3.721754/4.644854
  third outside_travel_bound=2/2 unchecked=0
  decision=pass
  table sw091a: agree=119/119 paired, unpaired=0
  table sw091b: agree=126/126 paired, unpaired=2
    sw091b004_27401 TsTo=27418.306500 nClicks=10: unpaired
    sw091b004_27401 TsTo=27418.386100 nClicks=10: unpaired
2015-04-10 sw100a/sw100b
  nominal_s=-2751.000000 candidates=0 window_delta_minus_nominal_s=n/a in_window=0 matches=0 A=0 B=0 third=0 conflict=0 unknown=0
  fail: fewer than five matches; anchors/clock/residual/step/order/depth/distance=n/a
  table sw100a: agree=47/47 paired, unpaired=0
  table sw100b: agree=52/52 paired, unpaired=121
    sw100b001_10029 TsTo=10032.541200 nClicks=5: unpaired
    sw100b001_10029 TsTo=10040.405900 nClicks=5: unpaired
    sw100b001_10029 TsTo=10042.738600 nClicks=5: unpaired
    sw100b001_10029 TsTo=10047.976200 nClicks=5: unpaired
    sw100b001_10029 TsTo=10049.724900 nClicks=5: unpaired
    sw100b001_10029 TsTo=10049.790300 nClicks=18: unpaired
    sw100b001_10029 TsTo=10053.153800 nClicks=19: unpaired
    sw100b001_10029 TsTo=10053.332900 nClicks=5: unpaired
    sw100b001_10029 TsTo=10056.665100 nClicks=5: unpaired
    sw100b001_10029 TsTo=10060.303300 nClicks=4: unpaired
    sw100b001_10029 TsTo=10060.318500 nClicks=5: unpaired
    sw100b001_10029 TsTo=10063.793500 nClicks=5: unpaired
    sw100b001_10029 TsTo=10063.793500 nClicks=5: unpaired
    sw100b001_10029 TsTo=10067.208000 nClicks=5: unpaired
    sw100b001_10029 TsTo=10067.539000 nClicks=5: unpaired
    sw100b001_10029 TsTo=10071.022900 nClicks=5: unpaired
    sw100b001_10029 TsTo=10074.234500 nClicks=8: unpaired
    sw100b001_10029 TsTo=10074.541000 nClicks=5: unpaired
    sw100b001_10029 TsTo=10077.591300 nClicks=5: unpaired
    sw100b001_10029 TsTo=10078.088700 nClicks=10: unpaired
    sw100b001_10029 TsTo=10081.634300 nClicks=5: unpaired
    sw100b001_10029 TsTo=10085.651200 nClicks=7: unpaired
    sw100b001_10029 TsTo=10085.951400 nClicks=5: unpaired
    sw100b001_10029 TsTo=10089.108900 nClicks=5: unpaired
    sw100b001_10029 TsTo=10089.273900 nClicks=8: unpaired
    sw100b001_10029 TsTo=10092.857000 nClicks=5: unpaired
    sw100b001_10029 TsTo=10096.400600 nClicks=8: unpaired
    sw100b001_10029 TsTo=10096.841300 nClicks=5: unpaired
    sw100b001_10029 TsTo=10101.774900 nClicks=5: unpaired
    sw100b001_10029 TsTo=10105.336600 nClicks=5: unpaired
    sw100b001_10029 TsTo=10105.336600 nClicks=9: unpaired
    sw100b001_10029 TsTo=10108.461100 nClicks=5: unpaired
    sw100b001_10029 TsTo=10113.432600 nClicks=5: unpaired
    sw100b001_10029 TsTo=10113.647200 nClicks=8: unpaired
    sw100b001_10029 TsTo=10117.368200 nClicks=8: unpaired
    sw100b001_10029 TsTo=10117.823800 nClicks=5: unpaired
    sw100b001_10029 TsTo=10121.732500 nClicks=5: unpaired
    sw100b001_10029 TsTo=10124.837800 nClicks=8: unpaired
    sw100b001_10029 TsTo=10127.232600 nClicks=5: unpaired
    sw100b001_10029 TsTo=10131.770600 nClicks=5: unpaired
    sw100b001_10029 TsTo=10132.237900 nClicks=7: unpaired
    sw100b001_10029 TsTo=10136.991100 nClicks=5: unpaired
    sw100b001_10029 TsTo=10139.610600 nClicks=8: unpaired
    sw100b001_10029 TsTo=10142.377900 nClicks=5: unpaired
    sw100b001_10029 TsTo=10147.947500 nClicks=8: unpaired
    sw100b001_10029 TsTo=10149.686600 nClicks=5: unpaired
    sw100b001_10029 TsTo=10153.396200 nClicks=8: unpaired
    sw100b001_10029 TsTo=10158.932500 nClicks=18: unpaired
    sw100b001_18335 TsTo=18338.422700 nClicks=5: unpaired
    sw100b001_18335 TsTo=18342.786500 nClicks=5: unpaired
    sw100b001_18335 TsTo=18346.766700 nClicks=5: unpaired
    sw100b001_18335 TsTo=18346.840900 nClicks=5: unpaired
    sw100b001_18335 TsTo=18350.884900 nClicks=5: unpaired
    sw100b001_18335 TsTo=18354.987300 nClicks=5: unpaired
    sw100b001_18335 TsTo=18359.477000 nClicks=5: unpaired
    sw100b001_18335 TsTo=18363.762200 nClicks=5: unpaired
    sw100b001_18335 TsTo=18368.326800 nClicks=5: unpaired
    sw100b001_18335 TsTo=18373.013700 nClicks=5: unpaired
    sw100b001_18335 TsTo=18377.346600 nClicks=5: unpaired
    sw100b001_18335 TsTo=18381.555100 nClicks=5: unpaired
    sw100b001_18335 TsTo=18385.883700 nClicks=5: unpaired
    sw100b001_18335 TsTo=18389.612900 nClicks=5: unpaired
    sw100b001_18335 TsTo=18397.811100 nClicks=5: unpaired
    sw100b001_18335 TsTo=18404.987800 nClicks=5: unpaired
    sw100b001_18335 TsTo=18409.560900 nClicks=5: unpaired
    sw100b001_18335 TsTo=18409.560900 nClicks=5: unpaired
    sw100b001_18335 TsTo=18413.282600 nClicks=5: unpaired
    sw100b001_18335 TsTo=18413.801900 nClicks=5: unpaired
    sw100b001_18335 TsTo=18417.498200 nClicks=5: unpaired
    sw100b001_18335 TsTo=18417.693500 nClicks=5: unpaired
    sw100b001_18335 TsTo=18421.716300 nClicks=5: unpaired
    sw100b001_18335 TsTo=18421.952700 nClicks=5: unpaired
    sw100b001_18335 TsTo=18430.830400 nClicks=5: unpaired
    sw100b001_18335 TsTo=18434.655700 nClicks=5: unpaired
    sw100b001_18335 TsTo=18438.944600 nClicks=5: unpaired
    sw100b001_18335 TsTo=18439.918400 nClicks=5: unpaired
    sw100b001_18335 TsTo=18443.271400 nClicks=5: unpaired
    sw100b001_18335 TsTo=18445.652700 nClicks=5: unpaired
    sw100b001_18335 TsTo=18448.844300 nClicks=5: unpaired
    sw100b001_18335 TsTo=18449.790500 nClicks=5: unpaired
    sw100b001_18335 TsTo=18453.831300 nClicks=5: unpaired
    sw100b001_18335 TsTo=18454.603900 nClicks=5: unpaired
    sw100b001_18335 TsTo=18459.250700 nClicks=5: unpaired
    sw100b001_18335 TsTo=18467.255300 nClicks=5: unpaired
    sw100b001_18335 TsTo=18471.767900 nClicks=5: unpaired
    sw100b001_18335 TsTo=18476.301200 nClicks=5: unpaired
    sw100b001_18335 TsTo=18479.025800 nClicks=5: unpaired
    sw100b001_18335 TsTo=18480.346600 nClicks=5: unpaired
    sw100b001_18335 TsTo=18483.503500 nClicks=5: unpaired
    sw100b001_18335 TsTo=18484.260500 nClicks=5: unpaired
    sw100b001_18335 TsTo=18488.913600 nClicks=5: unpaired
    sw100b001_18335 TsTo=18493.222400 nClicks=5: unpaired
    sw100b001_18335 TsTo=18493.325700 nClicks=5: unpaired
    sw100b001_18335 TsTo=18497.440300 nClicks=5: unpaired
    sw100b001_18335 TsTo=18497.589900 nClicks=5: unpaired
    sw100b001_18335 TsTo=18501.771300 nClicks=5: unpaired
    sw100b001_18335 TsTo=18501.849500 nClicks=5: unpaired
    sw100b001_18335 TsTo=18505.655800 nClicks=5: unpaired
    sw100b001_18335 TsTo=18505.919400 nClicks=5: unpaired
    sw100b001_18335 TsTo=18509.974500 nClicks=5: unpaired
    sw100b001_18335 TsTo=18514.159700 nClicks=5: unpaired
    sw100b001_18335 TsTo=18518.225900 nClicks=5: unpaired
    sw100b001_18335 TsTo=18522.494800 nClicks=5: unpaired
    sw100b001_19048 TsTo=19052.016600 nClicks=8: unpaired
    sw100b001_19048 TsTo=19057.079300 nClicks=8: unpaired
    sw100b001_19048 TsTo=19061.963000 nClicks=5: unpaired
    sw100b001_19048 TsTo=19062.286200 nClicks=5: unpaired
    sw100b001_19048 TsTo=19066.332900 nClicks=5: unpaired
    sw100b001_19048 TsTo=19067.190300 nClicks=5: unpaired
    sw100b001_19048 TsTo=19070.541900 nClicks=6: unpaired
    sw100b001_19048 TsTo=19075.204200 nClicks=6: unpaired
    sw100b001_19092 TsTo=19095.365800 nClicks=5: unpaired
    sw100b001_19092 TsTo=19095.873200 nClicks=6: unpaired
    sw100b001_19092 TsTo=19100.354800 nClicks=5: unpaired
    sw100b001_19092 TsTo=19100.435600 nClicks=5: unpaired
    sw100b001_19092 TsTo=19104.678400 nClicks=5: unpaired
    sw100b001_19092 TsTo=19104.902900 nClicks=5: unpaired
    sw100b001_19092 TsTo=19109.450800 nClicks=6: unpaired
    sw100b001_19092 TsTo=19109.501000 nClicks=5: unpaired
    sw100b001_19092 TsTo=19113.170300 nClicks=5: unpaired
    sw100b001_19092 TsTo=19113.690600 nClicks=5: unpaired
2016-05-12 sw133a/sw133b
  not built: missing TagOnTime; candidates/window/matches/labels/anchors/clock/order/depth/distance=n/a
  table sw133a: agree=0/0 paired, unpaired=52
    sw133a002_281 TsTo=287.009000 nClicks=5: unpaired
    sw133a002_281 TsTo=291.802700 nClicks=6: unpaired
    sw133a002_281 TsTo=296.349000 nClicks=5: unpaired
    sw133a002_281 TsTo=300.862400 nClicks=5: unpaired
    sw133a002_2852 TsTo=2858.090400 nClicks=5: unpaired
    sw133a002_2852 TsTo=2862.850500 nClicks=5: unpaired
    sw133a002_2852 TsTo=2867.271800 nClicks=5: unpaired
    sw133a004_16361 TsTo=16365.942800 nClicks=5: unpaired
    sw133a004_16361 TsTo=16369.914800 nClicks=5: unpaired
    sw133a004_16361 TsTo=16373.867100 nClicks=5: unpaired
    sw133a004_16361 TsTo=16378.262700 nClicks=5: unpaired
    sw133a004_16361 TsTo=16382.515500 nClicks=5: unpaired
    sw133a004_16361 TsTo=16386.700000 nClicks=5: unpaired
    sw133a004_16361 TsTo=16391.036100 nClicks=5: unpaired
    sw133a004_19533 TsTo=19539.854800 nClicks=7: unpaired
    sw133a004_19644 TsTo=19651.168400 nClicks=7: unpaired
    sw133a004_20239 TsTo=20243.686700 nClicks=5: unpaired
    sw133a004_20239 TsTo=20244.076800 nClicks=6: unpaired
    sw133a004_20239 TsTo=20248.390900 nClicks=5: unpaired
    sw133a004_20239 TsTo=20248.560600 nClicks=5: unpaired
    sw133a004_20239 TsTo=20252.840400 nClicks=5: unpaired
    sw133a004_20239 TsTo=20252.930900 nClicks=5: unpaired
    sw133a004_20239 TsTo=20257.090500 nClicks=5: unpaired
    sw133a004_20239 TsTo=20257.130700 nClicks=5: unpaired
    sw133a004_20239 TsTo=20261.472100 nClicks=5: unpaired
    sw133a004_20239 TsTo=20261.743500 nClicks=5: unpaired
    sw133a004_20239 TsTo=20266.218300 nClicks=5: unpaired
    sw133a004_20239 TsTo=20266.322900 nClicks=5: unpaired
    sw133a004_20239 TsTo=20270.697300 nClicks=5: unpaired
    sw133a004_20239 TsTo=20270.921400 nClicks=5: unpaired
    sw133a004_20239 TsTo=20275.016700 nClicks=5: unpaired
    sw133a004_20239 TsTo=20275.089800 nClicks=5: unpaired
    sw133a004_20239 TsTo=20279.583900 nClicks=5: unpaired
    sw133a004_20239 TsTo=20284.016700 nClicks=5: unpaired
    sw133a004_20239 TsTo=20284.031400 nClicks=5: unpaired
    sw133a004_20239 TsTo=20287.944400 nClicks=5: unpaired
    sw133a004_20239 TsTo=20288.081400 nClicks=5: unpaired
    sw133a004_20239 TsTo=20291.941200 nClicks=5: unpaired
    sw133a004_20239 TsTo=20291.944700 nClicks=5: unpaired
    sw133a004_20239 TsTo=20296.323400 nClicks=5: unpaired
    sw133a004_20304 TsTo=20307.796200 nClicks=5: unpaired
    sw133a004_20304 TsTo=20312.632000 nClicks=5: unpaired
    sw133a004_20304 TsTo=20317.423100 nClicks=5: unpaired
    sw133a004_20304 TsTo=20327.929500 nClicks=5: unpaired
    sw133a004_20304 TsTo=20336.643900 nClicks=5: unpaired
    sw133a004_20304 TsTo=20342.914200 nClicks=5: unpaired
    sw133a004_20304 TsTo=20348.571800 nClicks=5: unpaired
    sw133a004_20304 TsTo=20348.578600 nClicks=5: unpaired
    sw133a004_20304 TsTo=20353.598100 nClicks=5: unpaired
    sw133a004_20304 TsTo=20353.809600 nClicks=5: unpaired
    sw133a004_20365 TsTo=20368.950200 nClicks=5: unpaired
    sw133a004_20365 TsTo=20374.961600 nClicks=5: unpaired
  table sw133b: agree=157/157 paired, unpaired=0
```
