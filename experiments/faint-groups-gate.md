# Faint groups: outcome-free gate

Printed by `faint_groups.py --gate` before any candidate was placed relative to a wearer coda and before any O/E was computed. The second implementation, `faint_groups_check.py`, written from the plan alone, printed the same clips, thresholds, pick counts, candidates, class counts, pulse recall and injection counts. Its s0 values matched once both followed the [readings](faint-groups-readings.md).

```text
clips 19; aligned with offsets none; dropped none
  sw140a_Coda_2: threshold 0.021198, picks 159, candidates 0, long trains 0, s0 0.426183, possible codas with pulse structure 0
  sw140a_Coda_3: threshold 0.035860, picks 78, candidates 1, long trains 0, s0 0.414196, possible codas with pulse structure 0
  sw140a_Coda_15: threshold 0.004614, picks 446, candidates 14, long trains 4, s0 0.423454, possible codas with pulse structure 0
  sw140a_Coda_16: threshold 0.115668, picks 114, candidates 0, long trains 0, s0 0.407127, possible codas with pulse structure 0
  sw140b_Coda_11: threshold 0.089644, picks 203, candidates 0, long trains 0, s0 0.407170, possible codas with pulse structure 0
  sw140b_Coda_12: threshold 0.084545, picks 117, candidates 0, long trains 0, s0 0.404592, possible codas with pulse structure 0
  sw140b_Coda_13: threshold 0.148067, picks 112, candidates 0, long trains 0, s0 0.401731, possible codas with pulse structure 0
  sw140b_Coda_14: not searched (0 annotated non-wearer clicks)
  sw140b_Coda_25: threshold 0.044629, picks 515, candidates 4, long trains 0, s0 0.411115, possible codas with pulse structure 0
  sw140b_Coda_27: threshold 0.048020, picks 559, candidates 12, long trains 0, s0 0.381340, possible codas with pulse structure 2
  sw143a_Coda_1: not searched (0 annotated non-wearer clicks)
  sw143a_Coda_2: threshold 0.081635, picks 115, candidates 2, long trains 0, s0 0.410491, possible codas with pulse structure 2
  sw143a_Coda_3: threshold 0.075449, picks 144, candidates 0, long trains 0, s0 0.401880, possible codas with pulse structure 0
  sw143a_Coda_4: threshold 0.564498, picks 56, candidates 0, long trains 0, s0 0.430871, possible codas with pulse structure 0
  sw143a_Coda_5: threshold 0.115434, picks 73, candidates 0, long trains 0, s0 0.414741, possible codas with pulse structure 0
  sw143a_Coda_6: not searched (0 annotated non-wearer clicks)
  sw143a_Coda_7: threshold 0.039904, picks 319, candidates 8, long trains 0, s0 0.413918, possible codas with pulse structure 0
  sw143a_Coda_8: threshold 0.056164, picks 165, candidates 0, long trains 0, s0 0.399352, possible codas with pulse structure 0
  sw143a_Coda_9: not searched (0 annotated non-wearer clicks)
searched clips 15; candidates 41: delayed copy 0, buzz-like 4, slow train 1, possible coda 36
pulse recall on annotated non-wearer codas (all): 80/241 (0.331950)
pulse recall on annotated non-wearer codas (faint): 37/119 (0.310924)
pulse result not used (faint-half recall 0.310924, needs >= 0.7)
injection skips: a listed coda starts in between 114, donor starts within 3 s before 13, outside the recording 4, touches an annotated row 241
  planted 0.25 s before a wearer coda: 118/132 recovered (0.893939)
  planted 0.75 s before a wearer coda: 108/122 recovered (0.885246)
  planted 1.25 s before a wearer coda: 94/112 recovered (0.839286)
  planted 1.75 s before a wearer coda: 78/94 recovered (0.829787)
injection recovery overall: 398/460 (0.865217)
```

Second implementation (`faint_groups_check.py --gate`, after the readings):

```text
sw140a_Coda_2: threshold=0.021198 picks=159 s0=0.426183 recall all=13/20 (0.650000) faint=4/10 (0.400000)
sw140a_Coda_3: threshold=0.035860 picks=78 s0=0.414196 recall all=9/11 (0.818182) faint=3/5 (0.600000)
sw140a_Coda_15: threshold=0.004614 picks=446 s0=0.423454 recall all=2/8 (0.250000) faint=1/4 (0.250000)
sw140a_Coda_16: threshold=0.115668 picks=114 s0=0.407127 recall all=8/10 (0.800000) faint=4/5 (0.800000)
sw140b_Coda_11: threshold=0.089644 picks=203 s0=0.407170 recall all=11/16 (0.687500) faint=4/8 (0.500000)
sw140b_Coda_12: threshold=0.084545 picks=117 s0=0.404592 recall all=8/10 (0.800000) faint=4/5 (0.800000)
sw140b_Coda_13: threshold=0.148067 picks=112 s0=0.401731 recall all=6/9 (0.666667) faint=4/4 (1.000000)
sw140b_Coda_25: threshold=0.044629 picks=515 s0=0.411115 recall all=9/44 (0.204545) faint=4/22 (0.181818)
sw140b_Coda_27: threshold=0.048020 picks=559 s0=0.381340 recall all=2/58 (0.034483) faint=2/29 (0.068966)
sw143a_Coda_2: threshold=0.081635 picks=115 s0=0.410491 recall all=0/2 (0.000000) faint=0/1 (0.000000)
sw143a_Coda_3: threshold=0.075449 picks=144 s0=0.401880 recall all=6/6 (1.000000) faint=3/3 (1.000000)
sw143a_Coda_4: threshold=0.564498 picks=56 s0=0.430871 recall all=0/2 (0.000000) faint=0/1 (0.000000)
sw143a_Coda_5: threshold=0.115434 picks=73 s0=0.414741 recall all=2/5 (0.400000) faint=0/2 (0.000000)
sw143a_Coda_7: threshold=0.039904 picks=319 s0=0.413918 recall all=1/28 (0.035714) faint=1/14 (0.071429)
sw143a_Coda_8: threshold=0.056164 picks=165 s0=0.399352 recall all=3/12 (0.250000) faint=3/6 (0.500000)
searched=15 candidates=41; delayed copy=0, buzz-like=4, slow train=1, possible coda=36
pooled recall all=80/241 (0.331950) faint=37/119 (0.310924)
injection 0.250000: 118/132 (0.893939); skips annotated row=67, intervening coda=4, donor within 3 s=4, outside recording=1, no donor=0
injection 0.750000: 108/122 (0.885246); skips annotated row=53, intervening coda=29, donor within 3 s=3, outside recording=1, no donor=0
injection 1.250000: 94/112 (0.839286); skips annotated row=51, intervening coda=42, donor within 3 s=2, outside recording=1, no donor=0
injection 1.750000: 78/94 (0.829787); skips annotated row=70, intervening coda=39, donor within 3 s=4, outside recording=1, no donor=0
injection overall: 398/460 (0.865217); skips annotated row=241, intervening coda=114, donor within 3 s=13, outside recording=4, no donor=0
```

Clarification added after scoring, following a review: `--gate` computes each candidate's position in memory, and the injection uses positions, but neither prints them. No position was printed or inspected before scoring. Before the plan was frozen, a short facts script also printed each clip's annotated non-wearer click levels (the 10th-percentile thresholds above) from the audio. It generated no candidate groups.
