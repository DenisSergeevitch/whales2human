# Counts before scoring

Committed before any model was fitted, and before anyone printed where the faint codas fall relative to wearer starts. [Plan](own-cycle-2018-robust-plan.md). Commands: `own_cycle_2018_robust.py "$D" --gate` and the independent `own_cycle_2018_robust_check.py "$D" --gate`. The two scripts print the same thresholds, pick counts, group counts, screen counts, previous-gap cuts and level counts.

## Arm A: faint click groups in the 19 clips

| | Count |
| --- | ---: |
| Picks at the faint threshold T_f | 3,376 |
| Unmarked picks (more than 50 ms from every annotated row) | 551 |
| Groups of 3–15 picks within 3 s | 42 |
| Loud (median level at or above the wearer threshold T_w; #404's subject, not added) | 3 |
| Faint | 39 |
| Faint groups flagged as echoes of an annotated row | 0 |
| Faint groups that match an annotated coda's rhythm | 8 |
| **Validated faint codas** | **8** |

The validated codas come from three clips: sw140a_Coda_3 (1), sw140a_Coda_15 (3) and sw140b_Coda_27 (4). The other faint groups sit in sw140a_Coda_15 (11 more), sw140b_Coda_25 (3), sw140b_Coda_27 (8 more), sw143a_Coda_4 (1) and sw143a_Coda_7 (8). T_f comes from the tag pool in sw140b_Coda_14 and in sw143a clips 1, 2, 4, 6 and 9, which have fewer than 20 annotated other-voice clicks. In sw140a_Coda_15 it is 0.0046, far below the other recordings (0.021–0.148), so that clip yields most of the unmarked picks.

**How strict the screens are, on the 241 annotated other-voice codas.** The echo rule would flag 1 of them against another annotated coda in the same clip. The repertoire rule keeps 215 (89%), matching another annotated coda's rhythm. So the repertoire screen also rejects about one real coda in nine, and it is the screen that decides here: it rejected 31 of the 39 faint groups, the echo screen none.

## Datasets

| | Added rows | Intervals | Events | Activity clusters | E_rot |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary (T-738) | 0 | 244 | 234 | 28 | 58.64 |
| Arm A, validated faint codas | 8 | 244 | 234 | 26 | 57.68 |
| Arm A worst case, every faint group | 39 | 246 | 234 | 24 | 61.11 |

Adding the validated faint codas reduces the activity clusters from 28 to 26. The retained intervals and events stay the same. The worst case retains two more intervals, both censored. Every dataset meets the evidence floor (100 events and E_rot of at least 30).

## Arm B: previous-gap levels

Cuts at 3.100 s and 4.334 s, identical in the primary and Arm A datasets.

| Level | Previous gap | Intervals | Events |
| --- | --- | ---: | ---: |
| 0 | at most 3.100 s | 76 | 75 |
| 1 | 3.100–4.334 s | 75 | 70 |
| 2 | over 4.334 s | 74 | 70 |
| 3 | none: the first wearer coda of its clip, or one that starts before the previous wearer coda ends | 19 | 19 |

**Power, as in the plan.** At most 8 validated faint codas can add cue starts. The decision rests on rotations and T-465's gates, because the primary's clip interval already includes 1.

## Scored run (verbatim)

Added after scoring, following review on 21 December 2026. The full output of `own_cycle_2018_robust.py "$D"`, rerun once after the `--posthoc` mode was added; the frozen numbers are those of the first scored run. Python 3.13.3, NumPy 2.3.5, SciPy 1.16.3.

```text
-- Arm A detection (thresholds from annotated clicks; nothing here uses wearer start times)
recording: T_w (source), T_f (source); picks, unmarked picks, groups, loud, faint, faint echoes, faint coda-like, validated
   sw140a_Coda_2: 0.511501 (own), 0.021198 (own); 159, 3, 0, 0, 0, 0, 0, 0
   sw140a_Coda_3: 0.515726 (own), 0.035860 (own); 78, 4, 1, 0, 1, 0, 1, 1
   sw140a_Coda_15: 0.493023 (own), 0.004614 (own); 446, 289, 14, 0, 14, 0, 3, 3
   sw140a_Coda_16: 0.331192 (own), 0.115668 (own); 114, 1, 0, 0, 0, 0, 0, 0
   sw140b_Coda_11: 0.334073 (own), 0.089644 (own); 203, 1, 0, 0, 0, 0, 0, 0
   sw140b_Coda_12: 0.439436 (own), 0.084545 (own); 117, 1, 0, 0, 0, 0, 0, 0
   sw140b_Coda_13: 0.291866 (own), 0.148067 (own); 112, 0, 0, 0, 0, 0, 0, 0
   sw140b_Coda_14: 0.431374 (own), 0.050462 (tag pool); 40, 0, 0, 0, 0, 0, 0, 0
   sw140b_Coda_25: 0.332709 (own), 0.044629 (own); 515, 43, 4, 1, 3, 0, 0, 0
   sw140b_Coda_27: 0.214923 (own), 0.048020 (own); 559, 100, 12, 0, 12, 0, 4, 4
   sw143a_Coda_1: 0.417936 (own), 0.048976 (tag pool); 40, 0, 0, 0, 0, 0, 0, 0
   sw143a_Coda_2: 0.491077 (own), 0.048976 (tag pool); 125, 24, 2, 2, 0, 0, 0, 0
   sw143a_Coda_3: 0.461473 (own), 0.075449 (own); 144, 1, 0, 0, 0, 0, 0, 0
   sw143a_Coda_4: 0.502299 (own), 0.048976 (tag pool); 66, 8, 1, 0, 1, 0, 0, 0
   sw143a_Coda_5: 0.502743 (own), 0.115434 (own); 73, 0, 0, 0, 0, 0, 0, 0
   sw143a_Coda_6: 0.368136 (own), 0.048976 (tag pool); 65, 18, 0, 0, 0, 0, 0, 0
   sw143a_Coda_7: 0.494555 (own), 0.039904 (own); 319, 42, 8, 0, 8, 0, 0, 0
   sw143a_Coda_8: 0.504383 (own), 0.056164 (own); 165, 8, 0, 0, 0, 0, 0, 0
   sw143a_Coda_9: 0.279993 (own), 0.048976 (tag pool); 36, 8, 0, 0, 0, 0, 0, 0
   all: picks 3376, unmarked 551, groups 42, loud 3, faint 39, echo 0, coda 8, validated 8
annotated other-voice rows: 241; coda-like against another annotated row 215; echo of another annotated row in the same clip 1
-- datasets: added rows; candidate wearer rows by reason; intervals, events, clusters, E_rot
   primary: added 0; focal unknown 0, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 12, retained 244; intervals 244, events 234, clusters 28, E_rot 58.635271; evidence floor met
   Arm A, validated faint codas: added 8; focal unknown 0, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 12, retained 244; intervals 244, events 234, clusters 26, E_rot 57.679359; evidence floor met
   Arm A worst case, every faint group: added 39; focal unknown 0, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 10, retained 246; intervals 246, events 234, clusters 24, E_rot 61.108216; evidence floor met
-- previous-gap levels: cuts (s); intervals and events per level 0, 1, 2, 3 (3 = no previous gap)
   primary: cuts 3.100333, 4.334194; 0: 76/75, 1: 75/70, 2: 74/70, 3: 19/19
   Arm A: cuts 3.100333, 4.334194; 0: 76/75, 1: 75/70, 2: 74/70, 3: 19/19
== validated faint codas: recording, first pick (s), clicks, span (s), level / T_w
   sw140a_Coda_3 44.474 3 0.772 0.141
   sw140a_Coda_15 12.143 3 0.798 0.015
   sw140a_Coda_15 14.955 4 1.399 0.010
   sw140a_Coda_15 23.500 3 0.861 0.011
   sw140b_Coda_27 24.548 5 0.787 0.283
   sw140b_Coda_27 31.643 5 0.788 0.300
   sw140b_Coda_27 288.526 8 1.540 0.559
   sw140b_Coda_27 425.206 3 0.297 0.524
== Primary (T-738, reproduced)
intervals 244, events 234 (232 with a competitor, 220 with a cue contrast)
O 31; E_own 39.769790 (O/E_own 0.779486); E_rot 58.635271 (O/E_rot 0.528692)
beta (cue, other activity, own activity) = -0.391017, 0.361052, -0.466384; HR 0.676369; clip jackknife SE 0.230929, HR 0.430143 to 1.063541
beta cue on each date alone: 2018-05-20 -0.434262, 2018-05-23 -0.294175; without the dominant date 2018-05-20: -0.294175
held-out gain 0.007197 nats/event; 2018-05-20: events 129, gain 0.011088, 2018-05-23: events 105, gain 0.002416
rotations 499: median rotated beta 0.083399, p_lower 0.0060, p_upper 0.9960
VERDICT: supported (waiting); READING: residual survives
== Arm A: validated faint codas added as other-voice codas
intervals 244, events 234 (232 with a competitor, 220 with a cue contrast)
O 32; E_own 40.633420 (O/E_own 0.787529); E_rot 57.679359 (O/E_rot 0.554791)
beta (cue, other activity, own activity) = -0.390986, 0.392041, -0.497583; HR 0.676390; clip jackknife SE 0.225507, HR 0.434752 to 1.052331
beta cue on each date alone: 2018-05-20 -0.438871, 2018-05-23 -0.294175; without the dominant date 2018-05-20: -0.294175
held-out gain 0.006781 nats/event; 2018-05-20: events 129, gain 0.011171, 2018-05-23: events 105, gain 0.001386
rotations 499: median rotated beta 0.064201, p_lower 0.0080, p_upper 0.9940
VERDICT: supported (waiting); READING: residual survives
validated faint codas 8: ending within 2 s before an annotated wearer start 1, before a retained event start 1; O 32 against 31 in the primary
== Arm A worst case: every faint group added (reported only)
intervals 246, events 234 (233 with a competitor, 222 with a cue contrast)
O 36; E_own 41.951572 (O/E_own 0.858132); E_rot 61.108216 (O/E_rot 0.589119)
beta (cue, other activity, own activity) = -0.274097, 0.294492, -0.414010; HR 0.760259; clip jackknife SE 0.223659, HR 0.490432 to 1.178539
beta cue on each date alone: 2018-05-20 -0.345401, 2018-05-23 -0.177369; without the dominant date 2018-05-20: -0.177369
held-out gain 0.000829 nats/event; 2018-05-20: events 129, gain 0.005257, 2018-05-23: events 105, gain -0.004611
rotations 499: median rotated beta 0.051820, p_lower 0.0300, p_upper 0.9720
VERDICT: supported (waiting); READING: residual survives
== Arm B: strata tag x activity cluster x previous-gap level
intervals 244, events 234 (174 with a competitor, 81 with a cue contrast)
O 31; E_own 40.497343 (O/E_own 0.765482); E_rot 58.635271 (O/E_rot 0.528692)
beta (cue, other activity, own activity) = -0.526038, 0.592194, -0.791277; HR 0.590942; clip jackknife SE 0.294656, HR 0.331687 to 1.052836
beta cue on each date alone: 2018-05-20 -0.461305, 2018-05-23 -0.568835; without the dominant date 2018-05-20: -0.568835
held-out gain 0.010039 nats/event; 2018-05-20: events 129, gain 0.010228, 2018-05-23: events 105, gain 0.009807
rotations 499: median rotated beta 0.012666, p_lower 0.0060, p_upper 0.9960
VERDICT: supported (waiting); READING: residual survives
== Arm B secondary: strata tag x previous-gap level (reported)
intervals 244, events 234 (225 with a competitor, 176 with a cue contrast)
O 31; E_own 37.759069 (O/E_own 0.820995); E_rot 58.635271 (O/E_rot 0.528692)
beta (cue, other activity, own activity) = -0.319678, 0.372556, -0.693049; HR 0.726383; clip jackknife SE 0.176631, HR 0.513824 to 1.026874
beta cue on each date alone: 2018-05-20 -0.256761, 2018-05-23 -0.378460; without the dominant date 2018-05-20: -0.378460
held-out gain 0.005433 nats/event; 2018-05-20: events 129, gain 0.004487, 2018-05-23: events 105, gain 0.006596
rotations 499: median rotated beta 0.077494, p_lower 0.0100, p_upper 0.9920
VERDICT: supported (waiting); READING: residual survives
== Arms A and B: validated faint codas, strata tag x cluster x level
intervals 244, events 234 (174 with a competitor, 81 with a cue contrast)
O 32; E_own 41.497343 (O/E_own 0.771134); E_rot 57.679359 (O/E_rot 0.554791)
beta (cue, other activity, own activity) = -0.529147, 0.620368, -0.806870; HR 0.589107; clip jackknife SE 0.296188, HR 0.329666 to 1.052724
beta cue on each date alone: 2018-05-20 -0.465811, 2018-05-23 -0.568835; without the dominant date 2018-05-20: -0.568835
held-out gain 0.010140 nats/event; 2018-05-20: events 129, gain 0.010374, 2018-05-23: events 105, gain 0.009852
rotations 499: median rotated beta -0.005829, p_lower 0.0080, p_upper 0.9940
VERDICT: supported (waiting); READING: residual survives
== Decision
A: residual survives; B: residual survives; A + B: residual survives
OVERALL: the 2018 residual survives both explanations
```

## Post hoc strata (verbatim)

Added after scoring, following review on 21 December 2026; not in the plan. `own_cycle_2018_robust.py "$D" --posthoc` fits the primary dataset under each of the four strata, to attribute Arm B's shift. Run once. The gate lines it prints first are identical to the scored run above and are omitted here.

```text
== POST HOC (added after scoring, following review; not in the plan): primary dataset, four strata
== strata tag (the primary)
intervals 244, events 234 (232 with a competitor, 220 with a cue contrast)
O 31; E_own 39.769790 (O/E_own 0.779486); E_rot 58.635271 (O/E_rot 0.528692)
beta (cue, other activity, own activity) = -0.391017, 0.361052, -0.466384; HR 0.676369; clip jackknife SE 0.230929, HR 0.430143 to 1.063541
beta cue on each date alone: 2018-05-20 -0.434262, 2018-05-23 -0.294175; without the dominant date 2018-05-20: -0.294175
held-out gain 0.007197 nats/event; 2018-05-20: events 129, gain 0.011088, 2018-05-23: events 105, gain 0.002416
rotations 499: median rotated beta 0.083399, p_lower 0.0060, p_upper 0.9960
VERDICT: supported (waiting); READING: residual survives
== strata tag x previous-gap level
intervals 244, events 234 (225 with a competitor, 176 with a cue contrast)
O 31; E_own 37.759069 (O/E_own 0.820995); E_rot 58.635271 (O/E_rot 0.528692)
beta (cue, other activity, own activity) = -0.319678, 0.372556, -0.693049; HR 0.726383; clip jackknife SE 0.176631, HR 0.513824 to 1.026874
beta cue on each date alone: 2018-05-20 -0.256761, 2018-05-23 -0.378460; without the dominant date 2018-05-20: -0.378460
held-out gain 0.005433 nats/event; 2018-05-20: events 129, gain 0.004487, 2018-05-23: events 105, gain 0.006596
rotations 499: median rotated beta 0.077494, p_lower 0.0100, p_upper 0.9920
VERDICT: supported (waiting); READING: residual survives
== strata tag x activity cluster
intervals 244, events 234 (215 with a competitor, 141 with a cue contrast)
O 31; E_own 45.548342 (O/E_own 0.680596); E_rot 58.635271 (O/E_rot 0.528692)
beta (cue, other activity, own activity) = -0.569447, 0.303416, -0.435774; HR 0.565838; clip jackknife SE 0.239072, HR 0.354152 to 0.904053
beta cue on each date alone: 2018-05-20 -0.646869, 2018-05-23 -0.357012; without the dominant date 2018-05-20: -0.357012
held-out gain 0.013491 nats/event; 2018-05-20: events 129, gain 0.021416, 2018-05-23: events 105, gain 0.003754
rotations 499: median rotated beta -0.003266, p_lower 0.0020, p_upper 1.0000
VERDICT: supported (waiting); READING: residual survives
== strata tag x activity cluster x previous-gap level (Arm B)
intervals 244, events 234 (174 with a competitor, 81 with a cue contrast)
O 31; E_own 40.497343 (O/E_own 0.765482); E_rot 58.635271 (O/E_rot 0.528692)
beta (cue, other activity, own activity) = -0.526038, 0.592194, -0.791277; HR 0.590942; clip jackknife SE 0.294656, HR 0.331687 to 1.052836
beta cue on each date alone: 2018-05-20 -0.461305, 2018-05-23 -0.568835; without the dominant date 2018-05-20: -0.568835
held-out gain 0.010039 nats/event; 2018-05-20: events 129, gain 0.010228, 2018-05-23: events 105, gain 0.009807
rotations 499: median rotated beta 0.012666, p_lower 0.0060, p_upper 0.9960
VERDICT: supported (waiting); READING: residual survives
```
