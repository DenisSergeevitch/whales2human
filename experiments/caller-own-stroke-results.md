# caller-own-stroke: output of the frozen run

[Plan](caller-own-stroke-plan.md) (commit `978d4fb`) · [scorer](caller_own_stroke.py) (development selection and `FROZEN_CUE = "C1"` committed in `8d23563` before the held run) · [result page](../theories/failed/caller-own-stroke.md)

```sh
D="$HOME/whales-data"
python3 -I experiments/caller_own_stroke.py --retag "$D/S01/retag.csv" --tags "$D/S06" --held
```

The `--dev` run prints the first two sections only. Output of the `--held` run, copied unchanged (the tag-by-tag development counts are shortened to the total line):

```
## Development dates
[13 development tags, all sha256 ok; sw106a skipped 94 edge points]
total points 3189; C1+ 955; C2+ 228; mean Y 0.898

## Development selection (leave one development date out)
 C1
  2014-04-16: n=144 cue+=53 rival=0.21172 cue=0.21236 gain=-0.00064 scored
  2014-04-24: n=106 cue+=26 rival=0.20885 cue=0.21037 gain=-0.00151 scored
  2014-04-29: n=304 cue+=97 rival=0.23853 cue=0.23846 gain=+0.00006 scored
  2015-03-02: n=1021 cue+=347 rival=0.24549 cue=0.24549 gain=-0.00000 scored
  2015-03-19: n=330 cue+=86 rival=0.31310 cue=0.31304 gain=+0.00006 scored
  2015-03-26: n=448 cue+=177 rival=0.19845 cue=0.19870 gain=-0.00024 scored
  2015-03-31: n=836 cue+=169 rival=0.22151 cue=0.22202 gain=-0.00051 scored
  C1: equal-date mean gain -0.00040; positive on 2/7 scored dates
 C2
  2014-04-16: n=144 cue+=23 rival=0.21172 cue=0.21312 gain=-0.00140 scored
  2014-04-24: n=106 cue+=6 rival=0.20885 cue=0.20846 gain=+0.00040 scored
  2014-04-29: n=304 cue+=28 rival=0.23853 cue=0.23861 gain=-0.00009 scored
  2015-03-02: n=1021 cue+=79 rival=0.24549 cue=0.24569 gain=-0.00020 scored
  2015-03-19: n=330 cue+=20 rival=0.31310 cue=0.31322 gain=-0.00012 scored
  2015-03-26: n=448 cue+=25 rival=0.19845 cue=0.19844 gain=+0.00001 scored
  2015-03-31: n=836 cue+=47 rival=0.22151 cue=0.22247 gain=-0.00095 scored
  C2: equal-date mean gain -0.00034; positive on 2/7 scored dates
selection: C1 -0.00040, C2 -0.00034 -> chosen C1 (default: neither positive)
frozen cue model on all 3189 development points: cue coefficient (per unit cue, log-RMS units) -0.0095; standardized weights const=+0.898 turn0=+0.015 turn1=+0.006 depth=-0.011 vspeed=+0.067 pitch=+0.059 absroll=-0.017 rollsd=-0.003 activity=-0.000 ownhist=-0.010 elapsed=-0.031 stroke0=+0.250 stroke1=+0.079 C1=-0.004

## Held-out dates
sw091a 2015-04-01 sw15_091aprh10.mat sha256 ok codas=119 own=56 ownfast=43 points=174 C1+=47 C2+=36 skipped={} names(own)=TBB:56
sw091b 2015-04-01 sw15_091bprh10.mat sha256 ok codas=128 own=54 ownfast=49 points=157 C1+=49 C2+=44 skipped={} names(own)=SAM:54
sw097a 2015-04-07 sw15_097aprh10.mat sha256 ok codas=44 own=15 ownfast=13 points=52 C1+=13 C2+=11 skipped={} names(own)=TBB:15
sw100a 2015-04-10 sw15_100aprh10.mat sha256 ok codas=47 own=25 ownfast=0 points=69 C1+=22 C2+=0 skipped={} names(own)=LAIUS:25
sw100b 2015-04-10 sw15_100bprh10.mat sha256 ok codas=173 own=55 ownfast=17 points=154 C1+=48 C2+=17 skipped={} names(own)=SOPH:55
sw103a 2016-04-12 sw16_103aprh10.mat sha256 ok codas=134 own=47 ownfast=0 points=218 C1+=45 C2+=0 skipped={} names(own)=UNID:47
sw115b 2016-04-24 sw16_115bprh10.mat sha256 ok codas=45 own=7 ownfast=0 points=50 C1+=7 C2+=0 skipped={} names(own)=LADYO:7
sw133a 2016-05-12 sw16_133aprh10.mat sha256 ok codas=52 own=31 ownfast=20 points=108 C1+=30 C2+=20 skipped={} names(own)=JOCASTA:31
sw133b: excluded (no own codas)
sw134a 2016-05-13 sw16_134aprh13.mat sha256 ok codas=42 own=17 ownfast=0 points=60 C1+=13 C2+=0 skipped={'edge': 2} names(own)=LAIUS:17
total points 1042; C1+ 274; C2+ 128; mean Y 0.947

## Held-out test, frozen development models, cue C1
  2015-04-01: n=331 cue+=96 rival=0.18839 cue=0.18824 gain=+0.00015 scored
  2015-04-07: n=52 cue+=13 rival=0.24516 cue=0.24495 gain=+0.00021 scored
  2015-04-10: n=223 cue+=70 rival=0.16476 cue=0.16488 gain=-0.00012 scored
  2016-04-12: n=218 cue+=45 rival=0.18198 cue=0.18179 gain=+0.00019 scored
  2016-04-24: n=50 cue+=7 rival=0.23360 cue=0.23419 gain=-0.00059 scored
  2016-05-12: n=108 cue+=30 rival=0.12245 cue=0.12245 gain=-0.00000 scored
  2016-05-13: n=60 cue+=13 rival=0.16955 cue=0.17002 gain=-0.00047 scored
  held: equal-date mean gain -0.00009; positive on 3/7 scored dates

## Rotation null (999 draws; own codas rotated within each tag's covered time)
null mean -0.00019 95th pct +0.00006 p=0.269

## Future placebo (own coda starting in (t+15, t+20]), fitted on development
  2015-04-01: placebo+=71 gain=+0.00260
  2015-04-07: placebo+=9 gain=-0.00419
  2015-04-10: placebo+=57 gain=-0.00098
  2016-04-12: placebo+=39 gain=+0.00008
  2016-04-24: placebo+=7 gain=+0.00396
  2016-05-12: placebo+=14 gain=-0.00213
  2016-05-13: placebo+=5 gain=-0.00279
placebo mean gain on scored dates -0.00049 (real -0.00009)

## Sensitivities (do not change the verdict)
  without 2015-04-01: -0.00013 (2/6)
  without 2015-04-07: -0.00014 (2/6)
  without 2015-04-10: -0.00009 (3/6)
  without 2016-04-12: -0.00014 (2/6)
  without 2016-04-24: -0.00001 (3/6)
  without 2016-05-12: -0.00011 (3/6)
  without 2016-05-13: -0.00003 (3/6)
  one tag per date ['sw091a', 'sw097a', 'sw100b', 'sw103a', 'sw115b', 'sw133a', 'sw134a']: -0.00015 (2/7)
  drop held tags whose own-coda Name appears in development ['sw091a', 'sw097a', 'sw100b', 'sw133a']: -0.00005 (3/5)
  drop cue points with a heard coda within 1 s of the cue coda (155 points): +0.00002 (4/5)
  secondary outcome window (t+5, t+15], refit on development: -0.00006 (4/7)
  descriptive mean Y by cue per held date: 2015-04-01 0.945 vs 0.943; 2015-04-07 0.672 vs 0.963; 2015-04-10 0.997 vs 0.929; 2016-04-12 1.034 vs 0.991; 2016-04-24 0.754 vs 0.857; 2016-05-12 0.934 vs 1.114; 2016-05-13 0.904 vs 0.635

## Verdict (plan rule)
NOT HELD
```

## Independent recount

[caller_own_stroke_check.py](caller_own_stroke_check.py) shares no code with the scorer. It rereads the S19A table and every prh file, rebuilds the grid, features and outcome, refits both models on development and scores the held dates. The rotation null is not recomputed. With G ≤ 0 the verdict does not depend on it.

```sh
python3 -I experiments/caller_own_stroke_check.py "$D/S01/retag.csv" "$D/S06"
```

```
sw133b no own coda
dev points 3189 cue 955
held points 1042 cue 274
0401 n=331 cue=96 gain=+0.00015
0407 n=52 cue=13 gain=+0.00021
0410 n=223 cue=70 gain=-0.00012
1604 n=218 cue=45 gain=+0.00019
1612 n=108 cue=30 gain=-0.00000
1613 n=60 cue=13 gain=-0.00047
1624 n=50 cue=7 gain=-0.00059
equal-date gain -0.00009, positive 3/7
verdict without rotation: NOT HELD (G <= 0)
```

(Date keys: 0401 = 2015-04-01, 1604 = 2016-04-12, 1612 = 2016-05-12, 1613 = 2016-05-13, 1624 = 2016-04-24.)
