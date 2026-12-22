# Identified floor: counts and power before scoring

Computed from [identified_floor.py](identified_floor.py) after the [plan](identified-floor-plan.md) and before any outcome. Python 3.13.3, NumPy 2.3.5, xlrd 2.0.2. A first attempt on a Python 3.14 environment with NumPy 2.2.6 built from source failed with a singular matrix before printing anything; a fresh wheel install fixed it. No setting changed.

## Counts (`--counts`, outcome-blind)

Each line gives RECs, codas and, for cues of that direction, invalid, listener busy, no 10 s coverage and eligible. The eight skipped sw140b sheets have an empty `Focal` column on every row, so the wearer cannot be told apart.

```text
S19A note: sw061b sw061b002_14375 row 396 has 40 of 53 ICIs; invalid cue, start retained, end from annotated gaps
S04 skip sw140b_Coda_7.xls: non-binary Focal (all rows)
S04 skip sw140b_Coda_8.xls: non-binary Focal (all rows)
S04 skip sw140b_Coda_28.xls: non-binary Focal (all rows)
S04 skip sw140b_Coda_30.xls: non-binary Focal (all rows)
S04 skip sw140b_Coda_31.xls: non-binary Focal (all rows)
S04 skip sw140b_Coda_33.xls: non-binary Focal (all rows)
S04 skip sw140b_Coda_36.xls: non-binary Focal (all rows)
S04 skip sw140b_Coda_38.xls: non-binary Focal (all rows)
Counts: 16 dates, 20 tags
D1 sw106a 2014-04-16: RECs=8 codas=105 invalid=1 wearer_busy=8 no_coverage=19 eligible=27
D1 sw114b 2014-04-24: RECs=6 codas=50 invalid=0 wearer_busy=0 no_coverage=6 eligible=16
D1 sw119a 2014-04-29: RECs=8 codas=95 invalid=0 wearer_busy=5 no_coverage=5 eligible=26
D1 sw061b 2015-03-02: RECs=21 codas=1270 invalid=4 wearer_busy=167 no_coverage=28 eligible=664
D1 sw078a 2015-03-19: RECs=8 codas=182 invalid=0 wearer_busy=26 no_coverage=21 eligible=65
D1 sw085a 2015-03-26: RECs=27 codas=427 invalid=4 wearer_busy=40 no_coverage=33 eligible=151
D1 sw090a 2015-03-31: RECs=23 codas=333 invalid=0 wearer_busy=28 no_coverage=36 eligible=127
D1 sw091b 2015-04-01: RECs=11 codas=128 invalid=0 wearer_busy=7 no_coverage=21 eligible=46
D1 sw097a 2015-04-07: RECs=3 codas=44 invalid=1 wearer_busy=4 no_coverage=7 eligible=17
D1 sw100b 2015-04-10: RECs=7 codas=173 invalid=0 wearer_busy=19 no_coverage=20 eligible=79
D1 sw103a 2016-04-12: RECs=14 codas=134 invalid=0 wearer_busy=19 no_coverage=16 eligible=52
D1 sw115b 2016-04-24: RECs=2 codas=45 invalid=0 wearer_busy=1 no_coverage=6 eligible=31
D1 sw133a 2016-05-12: RECs=8 codas=52 invalid=0 wearer_busy=6 no_coverage=6 eligible=9
D1 sw134a 2016-05-13: RECs=5 codas=42 invalid=0 wearer_busy=7 no_coverage=11 eligible=7
D1 sw106b 2014-04-16: RECs=5 codas=68 invalid=1 wearer_busy=7 no_coverage=6 eligible=19
D1 sw119b 2014-04-29: RECs=8 codas=94 invalid=1 wearer_busy=3 no_coverage=5 eligible=31
D1 sw078c 2015-03-19: RECs=12 codas=58 invalid=0 wearer_busy=2 no_coverage=20 eligible=14
D1 sw090b 2015-03-31: RECs=21 codas=295 invalid=0 wearer_busy=8 no_coverage=55 eligible=192
D1 sw140b 2018-05-20: RECs=5 codas=171 invalid=0 wearer_busy=27 no_coverage=10 eligible=42
D1 sw143a 2018-05-23: RECs=9 codas=172 invalid=0 wearer_busy=21 no_coverage=2 eligible=32
D2 sw106a 2014-04-16: RECs=8 codas=105 invalid=0 non_wearer_busy=9 no_coverage=10 eligible=31
D2 sw114b 2014-04-24: RECs=6 codas=50 invalid=0 non_wearer_busy=10 no_coverage=9 eligible=9
D2 sw119a 2014-04-29: RECs=8 codas=95 invalid=0 non_wearer_busy=3 no_coverage=17 eligible=39
D2 sw061b 2015-03-02: RECs=21 codas=1270 invalid=2 non_wearer_busy=122 no_coverage=26 eligible=257
D2 sw078a 2015-03-19: RECs=8 codas=182 invalid=0 non_wearer_busy=21 no_coverage=6 eligible=43
D2 sw085a 2015-03-26: RECs=27 codas=427 invalid=0 non_wearer_busy=67 no_coverage=44 eligible=88
D2 sw090a 2015-03-31: RECs=23 codas=333 invalid=0 non_wearer_busy=35 no_coverage=30 eligible=77
D2 sw091b 2015-04-01: RECs=11 codas=128 invalid=0 non_wearer_busy=11 no_coverage=17 eligible=26
D2 sw097a 2015-04-07: RECs=3 codas=44 invalid=0 non_wearer_busy=2 no_coverage=2 eligible=11
D2 sw100b 2015-04-10: RECs=7 codas=173 invalid=0 non_wearer_busy=19 no_coverage=6 eligible=30
D2 sw103a 2016-04-12: RECs=14 codas=134 invalid=0 non_wearer_busy=16 no_coverage=15 eligible=16
D2 sw115b 2016-04-24: RECs=2 codas=45 invalid=0 non_wearer_busy=1 no_coverage=0 eligible=6
D2 sw133a 2016-05-12: RECs=8 codas=52 invalid=0 non_wearer_busy=13 no_coverage=11 eligible=7
D2 sw134a 2016-05-13: RECs=5 codas=42 invalid=0 non_wearer_busy=4 no_coverage=3 eligible=10
D2 sw106b 2014-04-16: RECs=5 codas=68 invalid=0 non_wearer_busy=15 no_coverage=7 eligible=13
D2 sw119b 2014-04-29: RECs=8 codas=94 invalid=0 non_wearer_busy=2 no_coverage=17 eligible=35
D2 sw078c 2015-03-19: RECs=12 codas=58 invalid=0 non_wearer_busy=3 no_coverage=12 eligible=7
D2 sw090b 2015-03-31: RECs=21 codas=295 invalid=0 non_wearer_busy=7 no_coverage=11 eligible=22
D2 sw140b 2018-05-20: RECs=5 codas=171 invalid=0 non_wearer_busy=18 no_coverage=4 eligible=70
D2 sw143a 2018-05-23: RECs=9 codas=172 invalid=0 non_wearer_busy=6 no_coverage=20 eligible=91
```

## Outcome-blind power (`--power`)

Simulated outcomes depend on the standardized cue only, mean probability 0.5. Share of 100 simulations meeting the development candidate rule (200 shuffles each).

| Odds ratio per SD of cue | D1 candidates | D2 candidates |
| ---: | ---: | ---: |
| 1.0 | 0/100 | 1/100 |
| 1.5 | 87/100 | 73/100 |
| 2.0 | 99/100 | 91/100 |

Each direction took about 39 s on an Apple laptop.
