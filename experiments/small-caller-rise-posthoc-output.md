# Output: small caller and the wearer rising, post hoc after independent review

Verbatim output, 22 December 2026. **Post hoc, after independent review**: written and run after the frozen NOT SUPPORTED result, after the first review's checks ([small_caller_rise_review.py](small_caller_rise_review.py)) and after a second independent pre-publication review; regenerated after a further review (within-coda SD from valid IPIs only, #748's own band edges, a strict caller tier, residuals by arm). It is not a test, and the verdict under the [frozen plan](small-caller-rise-plan.md) is unchanged. [small_caller_rise_posthoc.py](small_caller_rise_posthoc.py) imports the scorer unchanged and verifies the S19A checksum through it. The frozen scorer's output is listed in [the replay entry](README.md#small-caller-and-the-wearer-rising) and is left as it was. Inputs: the S19A table and the 19 S06 prh files in [heard-coda-surfacing.sha256](heard-coda-surfacing.sha256).

A caller here is the annotators' `REC` × `Whale` label on one tag, a role number local to one recording and not a verified identity. "Valid IPIs" means 0.8–4.5 ms, the scorer's rule. "All IPIs" is the review's version, which also kept placeholder values such as 65535 and 32768. A coda's SD uses its valid IPIs only. Replaced: the earlier output took the SD over every positive IPI, placeholders included (061b short codas 0.393 ms, other heard 0.030 ms; 8 and 6 anchors with SD ≤ 0.1 ms), and used band edges 1.69 and 2.72 ms (66 and 104 codas). "Caller-confirmed" is now "caller-median small".

```text
$ python3 -I experiments/small_caller_rise_posthoc.py --retag "$R" --tags "$D/S06"
guard: tags 19 anchors 347 S1 64 G -0.1768 (1/4)

## Q1 small codas by caller (caller = REC x Whale on the tag)
sw061b sig 3.092 threshold 2.492: small 170, from callers with median IPI above the threshold 166, from callers whose median is also small 4, with a same-caller valid IPI above the threshold within 10 s 127 (counting IPIs above 4.5 ms 136), at or below 2.717 ms 170
sw078a sig 3.267 threshold 2.667: small 20, from callers with median IPI above the threshold 13, from callers whose median is also small 7, with a same-caller valid IPI above the threshold within 10 s 16, at or below 2.717 ms 20
sw078c sig 2.912 threshold 2.312: small 6, from callers with median IPI above the threshold 3, from callers whose median is also small 3, with a same-caller valid IPI above the threshold within 10 s 5, at or below 2.717 ms 6
sw085a sig 3.317 threshold 2.717: small 46, from callers with median IPI above the threshold 11, from callers whose median is also small 35, with a same-caller valid IPI above the threshold within 10 s 15, at or below 2.717 ms 46
sw090a sig 3.442 threshold 2.842: small 5, from callers with median IPI above the threshold 5, from callers whose median is also small 0, with a same-caller valid IPI above the threshold within 10 s 5, at or below 2.717 ms 4
sw090b sig 3.325 threshold 2.725: small 9, from callers with median IPI above the threshold 8 (all IPIs 9), from callers whose median is also small 1, with a same-caller valid IPI above the threshold within 10 s 7, at or below 2.717 ms 9
sw091a sig 2.917 threshold 2.317: small 8, from callers with median IPI above the threshold 7, from callers whose median is also small 1, with a same-caller valid IPI above the threshold within 10 s 7, at or below 2.717 ms 8
sw100a sig 3.150 threshold 2.550: small 1, from callers with median IPI above the threshold 1, from callers whose median is also small 0, with a same-caller valid IPI above the threshold within 10 s 1, at or below 2.717 ms 1
sw100b sig 3.242 threshold 2.642: small 1, from callers with median IPI above the threshold 1, from callers whose median is also small 0, with a same-caller valid IPI above the threshold within 10 s 1, at or below 2.717 ms 1
sw103a sig 3.050 threshold 2.450: small 29, from callers with median IPI above the threshold 9 (all IPIs 21), from callers whose median is also small 20, with a same-caller valid IPI above the threshold within 10 s 7 (counting IPIs above 4.5 ms 15), at or below 2.717 ms 29
sw106a sig 2.838 threshold 2.238: small 5, from callers with median IPI above the threshold 5, from callers whose median is also small 0, with a same-caller valid IPI above the threshold within 10 s 2, at or below 2.717 ms 5
sw119b sig 2.925 threshold 2.325: small 6, from callers with median IPI above the threshold 6, from callers whose median is also small 0, with a same-caller valid IPI above the threshold within 10 s 6, at or below 2.717 ms 6
sw133a sig 3.492 threshold 2.892: small 1, from callers with median IPI above the threshold 1, from callers whose median is also small 0, with a same-caller valid IPI above the threshold within 10 s 1, at or below 2.717 ms 1
sw134a sig 3.184 threshold 2.584: small 1, from callers with median IPI above the threshold 1, from callers whose median is also small 0, with a same-caller valid IPI above the threshold within 10 s 1, at or below 2.717 ms 1
all tags: small 308, from callers with median IPI above the threshold 237 (all IPIs 250), same-caller valid IPI above the threshold within 10 s 201 (counting IPIs above 4.5 ms 218), at or below 2.717 ms 307
sw061b: small codas 170, IPI 1.096-2.492 ms; <= 1.692 ms 67, 1.692-2.717 ms 103; expected wrong under #748's band rates (0.375, 0.429) 69.3 of 170 (41%)
sw061b: 166 of 170 come from callers whose median IPI is 2.567-3.179 ms (signature 3.092); callers involved 21
sw061b: median within-coda SD of valid IPIs (ms): small 0.196, other heard 0.028, wearer 0.007; small codas with SD <= 0.1 ms 65 of 170
sw061b: example, caller REC sw061b00 Whale 2 (most small codas, 74 of 412; caller median 2.725 ms), consecutive codas from 14755.9 s over 32 s: 2.58, 1.70*, 2.86, 2.15*, 2.26*, 3.20 (* small)

## Q2 S=1 anchors whose small coda comes from a caller with a small median IPI
caller median from valid IPIs: sw061b 34/0/0; sw078a 5/0/0; sw085a 11/7/6; sw090a 1/0/0; sw091a 2/1/0; sw103a 7/6/4; sw106a 1/0/0; sw119b 2/0/0; sw134a 1/0/0 (S1/caller-median small/also SD)
total: S1 64, caller-median small 14, also SD <= 0.1 10
cue = small coda from a caller-median-small caller (valid IPIs): S=1 anchors 14 (2015-03-26 7, 2015-04-01 1, 2016-04-12 6); scored dates 2; G -3.1677 (0/2)
   2015-03-26: n=43 S1=7 gain=-5.8766
   2016-04-12: n=17 S1=6 gain=-0.4587
   verdict under the plan rule: INCONCLUSIVE (fewer than three scored dates)
cue = caller-median small and SD <= 0.1 ms (valid IPIs): S=1 anchors 10 (2015-03-26 6, 2016-04-12 4); scored dates 2; G -0.7140 (0/2)
   2015-03-26: n=43 S1=6 gain=-0.4316
   2016-04-12: n=17 S1=4 gain=-0.9963
   verdict under the plan rule: INCONCLUSIVE (fewer than three scored dates)
caller median from all IPIs: sw061b 34/0/0; sw078a 5/0/0; sw085a 11/7/6; sw090a 1/0/0; sw091a 2/1/0; sw103a 7/2/2; sw106a 1/0/0; sw119b 2/0/0; sw134a 1/0/0 (S1/caller-median small/also SD)
total: S1 64, caller-median small 10, also SD <= 0.1 8
cue = small coda from a caller-median-small caller (all IPIs): S=1 anchors 10 (2015-03-26 7, 2015-04-01 1, 2016-04-12 2); scored dates 1; G -28.2321 (0/1)
   2015-03-26: n=43 S1=7 gain=-28.2321
   verdict under the plan rule: INCONCLUSIVE (fewer than three scored dates)
cue = caller-median small and SD <= 0.1 ms (all IPIs): S=1 anchors 8 (2015-03-26 6, 2016-04-12 2); scored dates 1; G -3.5711 (0/1)
   2015-03-26: n=43 S1=6 gain=-3.5711
   verdict under the plan rule: INCONCLUSIVE (fewer than three scored dates)
caller-median-small anchors (valid IPIs) and their callers: valid codas, small ones, IPI ranges (ms); strict = at least 3 valid codas, at least 80% small
  sw085a 902.7 s (2015-03-26): REC sw085a001_894 Whale 2: 3 valid, 2 small (1.27-1.30), 1 above (3.00-3.00) | all IPIs: yes | strict: no
  sw085a 1089.4 s (2015-03-26): REC sw085a001_1085 Whale 2: 1 valid, 1 small (2.32-2.32) | all IPIs: yes | strict: no
  sw085a 1121.6 s (2015-03-26): REC sw085a001_1109 Whale 4: 30 valid, 30 small (1.11-2.45) | all IPIs: yes | strict: yes
  sw085a 1152.9 s (2015-03-26): REC sw085a001_1109 Whale 4: 30 valid, 30 small (1.11-2.45) | all IPIs: yes | strict: yes
  sw085a 1182.9 s (2015-03-26): REC sw085a001_1109 Whale 4: 30 valid, 30 small (1.11-2.45) | all IPIs: yes | strict: yes
  sw085a 1213.2 s (2015-03-26): REC sw085a001_1109 Whale 4: 30 valid, 30 small (1.11-2.45) | all IPIs: yes | strict: yes
  sw085a 1246.3 s (2015-03-26): REC sw085a001_1240 Whale 2: 3 valid, 2 small (1.69-2.35), 1 above (3.36-3.36) | all IPIs: yes | strict: no
  sw091a 7000.4 s (2015-04-01): REC sw091a002_6996 Whale 2: 1 valid, 1 small (1.81-1.81) | all IPIs: yes | strict: no
  sw103a 4386.6 s (2016-04-12): REC sw103a001_4338 Whale 2: 1 valid, 1 small (1.35-1.35) | all IPIs: no | strict: no
  sw103a 11748.2 s (2016-04-12): REC sw103a002_11740 Whale 2: 21 valid, 11 small (1.39-2.13), 10 above (2.92-3.51) | all IPIs: no | strict: no
  sw103a 11783.7 s (2016-04-12): REC sw103a002_11740 Whale 2: 21 valid, 11 small (1.39-2.13), 10 above (2.92-3.51) | all IPIs: no | strict: no
  sw103a 11846.2 s (2016-04-12): REC sw103a002_11740 Whale 2: 21 valid, 11 small (1.39-2.13), 10 above (2.92-3.51) | all IPIs: no | strict: no
  sw103a 11905.7 s (2016-04-12): REC sw103a002_11893 Whale 2: 3 valid, 3 small (1.88-1.92) | all IPIs: yes | strict: yes
  sw103a 21812.8 s (2016-04-12): REC sw103a003_21809 Whale 2: 5 valid, 5 small (1.37-1.65) | all IPIs: yes | strict: yes
cue = strict tier (caller with >= 3 valid codas, >= 80% small): S=1 anchors 6 (2015-03-26 4, 2016-04-12 2); scored dates 1; G -1.9393 (0/1)
   2015-03-26: n=43 S1=4 gain=-1.9393
   verdict under the plan rule: INCONCLUSIVE (fewer than three scored dates)

## Q3 planted rise on the caller-median-small or strict-tier anchors only (frozen label S kept)
G_pre -0.2574 (unchanged by the plant); rotation 199 draws, seed 20261223
caller-median small, valid IPIs: planted rise 2 m on 14 anchors: G +0.1652 (+0.59%) positive 3/4 beta -0.52 rotation p 0.185 -> does not pass (INCONCLUSIVE)
   per date: 2015-03-02 -0.0214, 2015-03-19 +0.1143, 2015-03-26 +0.1730, 2016-04-12 +0.3948
caller-median small, valid IPIs: planted rise 5 m on 14 anchors: G +0.8872 (+2.87%) positive 4/4 beta -1.26 rotation p 0.030 -> passes (SUPPORTED (exploratory))
   per date: 2015-03-02 +0.1338, 2015-03-19 +0.1197, 2015-03-26 +0.9762, 2016-04-12 +2.3192
caller-median small, valid IPIs: planted rise 10 m on 14 anchors: G +2.6480 (+6.49%) positive 2/4 beta -2.50 rotation p 0.005 -> does not pass (INCONCLUSIVE)
   per date: 2015-03-02 -1.8652, 2015-03-19 -0.3677, 2015-03-26 +3.7434, 2016-04-12 +9.0817
caller-median small, all IPIs: planted rise 2 m on 10 anchors: G +0.0316 (+0.11%) positive 3/4 beta -0.38 rotation p 0.275 -> does not pass (NOT SUPPORTED)
   per date: 2015-03-02 -0.1589, 2015-03-19 +0.0866, 2015-03-26 +0.0736, 2016-04-12 +0.1250
caller-median small, all IPIs: planted rise 5 m on 10 anchors: G +0.3703 (+1.27%) positive 4/4 beta -0.91 rotation p 0.090 -> does not pass (INCONCLUSIVE)
   per date: 2015-03-02 +0.1728, 2015-03-19 +0.1340, 2015-03-26 +0.4623, 2016-04-12 +0.7122
caller-median small, all IPIs: planted rise 10 m on 10 anchors: G +1.0049 (+2.90%) positive 2/4 beta -1.79 rotation p 0.040 -> does not pass (INCONCLUSIVE)
   per date: 2015-03-02 -0.5111, 2015-03-19 -0.0600, 2015-03-26 +1.8312, 2016-04-12 +2.7595
strict tier: planted rise 2 m on 6 anchors: G -0.0482 (-0.18%) positive 3/4 beta -0.23 rotation p 0.420 -> does not pass (NOT SUPPORTED)
   per date: 2015-03-02 -0.3363, 2015-03-19 +0.0493, 2015-03-26 +0.0254, 2016-04-12 +0.0687
strict tier: planted rise 5 m on 6 anchors: G +0.1622 (+0.57%) positive 4/4 beta -0.52 rotation p 0.155 -> does not pass (INCONCLUSIVE)
   per date: 2015-03-02 +0.0024, 2015-03-19 +0.1148, 2015-03-26 +0.1598, 2016-04-12 +0.3721
strict tier: planted rise 10 m on 6 anchors: G +0.5601 (+1.76%) positive 4/4 beta -1.01 rotation p 0.045 -> passes (SUPPORTED (exploratory))
   per date: 2015-03-02 +0.0583, 2015-03-19 +0.1478, 2015-03-26 +0.6198, 2016-04-12 +1.4145

## Q4 Tweak's codas on Fork's tag (078c wearer heard on 078a)
wearers: 078a FORK (signature 3.267), 078c TWEAK (signature 2.912); TagOnTime differs by 6066 s
click-count and ICI1-3 matches 9; modal clock offset -3599 s; 9 pairs within 2 s of it
  078c 721.4 s Focal 1 IPI 2.917 | 078a 3188.3 s Focal 0 IPI 2.867 -> not small on 078a (threshold 2.667)
  078c 724.0 s Focal 1 IPI 2.908 | 078a 3190.9 s Focal 0 IPI 2.942 -> not small on 078a (threshold 2.667)
  078c 726.2 s Focal 1 IPI 2.908 | 078a 3193.1 s Focal 0 IPI 2.900 -> not small on 078a (threshold 2.667)
  078c 792.8 s Focal 0 IPI 3.208 | 078a 3259.6 s Focal 1 IPI 3.233 -> not small on 078a (threshold 2.667)
  078c 795.8 s Focal 0 IPI 3.258 | 078a 3262.7 s Focal 0 IPI 3.258 -> not small on 078a (threshold 2.667)
  078c 796.3 s Focal 0 IPI 3.217 | 078a 3263.1 s Focal 1 IPI 3.217 -> not small on 078a (threshold 2.667)
  078c 800.1 s Focal 0 IPI 3.250 | 078a 3267.0 s Focal 1 IPI 3.208 -> not small on 078a (threshold 2.667)
  078c 813.7 s Focal 0 IPI 3.267 | 078a 3280.5 s Focal 1 IPI 3.267 -> not small on 078a (threshold 2.667)
  078c 874.6 s Focal 0 IPI 3.237 | 078a 3341.4 s Focal 1 IPI 3.283 -> not small on 078a (threshold 2.667)
Tweak's codas heard on 078a: IPI 2.867-2.942 ms. Tags whose threshold reaches 2.867 ms: sw133a (2.892); 090a threshold 2.842

## Q5 scored dates and wearers
2015-03-02: sw061b ATWOOD anchors 114 S1 34 small codas 170
2015-03-19: sw078a FORK anchors 18 S1 5 small codas 20; sw078c TWEAK anchors 4 S1 0 small codas 6
2015-03-26: sw085a FORK anchors 43 S1 11 small codas 46
2016-04-12: sw103a UNID anchors 17 S1 7 small codas 29
sw085a (2015-03-26): 30 of 46 small codas come from one caller, REC sw085a001_1109 Whale 4 (caller median 2.325 ms, signature 3.317); it is in the cue window of 4 of 11 S=1 anchors

## Q6 heard codas within 0.1 ms of the wearer's signature (possible wearer codas)
heard codas on the 19 tags 2310
band: heard codas 793; anchors set by one 123 (S=0 114, S=1 9); without those anchors 224 anchors, S1 55, gain -0.2323 (0/4)
band and within 5 s of a wearer coda: heard codas 367; anchors set by one 56 (S=0 49, S=1 7); without those anchors 291 anchors, S1 57, gain -0.2335 (0/4)
example: 078a 3262.7 s Focal 0 IPI 3.258 (signature 3.267), wearer codas at 3259.6 and 3263.1 s

## Q7 census rule (IPI - signature < -0.6, no floor) against the scorer's rule (0.8-4.5 ms, <=)
tags where the counts differ: none; heard IPIs below 0.8 ms on these tags 0; codas exactly on the threshold: sw061b 2.4917 (the scorer counts it through '<='; the census's strict '<' counts it only through floating-point rounding of its subtraction)

## Q8 within-date residual by arm (R2 of small_caller_rise_review.py split; + = deeper than forecast)
2015-03-02: mean residual S=1 -0.28 m (34), S=0 +0.06 m (80), S=1 minus S=0 -0.34 m
2015-03-19: mean residual S=1 -1.51 m (5), S=0 -1.91 m (17), S=1 minus S=0 +0.40 m
2015-03-26: mean residual S=1 -1.51 m (11), S=0 -2.08 m (32), S=1 minus S=0 +0.57 m
2016-04-12: mean residual S=1 +0.54 m (7), S=0 +2.82 m (10), S=1 minus S=0 -2.28 m
```
