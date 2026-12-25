# Other whales after the wearer's coda: recorded outputs

Commands and inputs: [README](README.md#other-whales-after-the-wearers-coda). [Plan](other-shortage-plan.md). Outputs are verbatim.

## Self-tests

`python3 -I experiments/other_shortage.py "$D" --test`

```text
synthetic voice, ignores: HR 1.023
synthetic voice, holds back: HR 0.005
synthetic voice, credited: HR 0.739
self-tests passed
```

"Credited" hands 30% of the wearer's own codas to the listener, which otherwise ignores the wearer. It fakes a shortage, which is why the primary cohort keeps only codas far from the wearer's pulse interval.

## Gate, printed before scoring

`python3 -I experiments/other_shortage.py "$D" --gate`

```text
== Anchors: #548 recorded against recomputed
  all, one baseline per tag: silences 1774, starts 1617, joining cue O 275, E_own 156.3488; 0.711644, -0.419522, -0.097600, -0.065570, 0.296140: pass
  all, one baseline per voice: silences 1774, starts 1617, joining cue O 275, E_own 183.5428; 1.9233, 1.0288, 3.5954: pass
  without near, one baseline per voice: silences 1156, starts 1003, joining cue O 139, E_own 113.5446; 1.3766, 0.8249, 2.2971: pass
== Primary cohort (far codas, one baseline per voice): silences 1106, starts 957, voices 137, starts alone in their risk set 45
  non-wearer codas: duplicate flag 294, focal unknown 157, no follow-up 29, origin blocked 1, retained 1106, unknown end 9
  starts by date: 2014-04-16 22, 2014-04-24 19, 2015-03-02 523, 2015-03-19 53, 2015-03-26 116, 2015-03-31 62, 2015-04-01 20, 2015-04-07 23, 2015-04-10 63, 2016-04-12 36, 2016-05-12 16, 2016-05-13 4
GATE: pass
```

## Scored run, run once after the gate push

`python3 -I experiments/other_shortage.py "$D" --procs 6`. The part before the scores repeats the gate above line for line.

```text
== Primary: the end cue c after the wearer's coda
  far codas, one baseline per voice: starts 957, O 93, E_own 140.370065 (O/E_own 0.662534); c -0.457859, HR 0.632637 (date jackknife 0.392394 to 1.019968)
  full fit (z, c, w, o, q): 0.280404, -0.457859, -0.153221, 0.032130, 0.196671
  held-out gain of c 0.002289 nats per start, positive on 7 of 11 dates: 2014-04-16 0.001601 (22), 2014-04-24 -0.036939 (19), 2015-03-02 -0.003335 (523), 2015-03-19 0.030490 (53), 2015-03-26 0.013618 (116), 2015-03-31 0.008771 (62), 2015-04-01 -0.002354 (20), 2015-04-07 -0.011944 (23), 2015-04-10 0.017652 (63), 2016-04-12 0.004919 (36), 2016-05-12 0.008762 (16), 2016-05-13 -0.061290 (4)
  without 2015-03-02: c -0.705908 (HR 0.493660)
  rotations 499: median c 0.034771, p_lower 0.0020
VERDICT: inconclusive
== Reported, never in the verdict
  1. all labelled codas: starts 1617, O 148, E_own 200.107877 (O/E_own 0.739601); c -0.314794, HR 0.729940 (date jackknife 0.499296 to 1.067126)
  1. near labelled codas: starts 514, O 45, E_own 55.398032 (O/E_own 0.812303); c -0.183876, HR 0.832039 (date jackknife 0.630103 to 1.098692)
  2. end cue window (0.25, 2] s: starts 957, O 79, E_own 122.798175 (O/E_own 0.643332); c -0.470682, HR 0.624576 (date jackknife 0.316746 to 1.231573)
  3. with the voice's own recent rate: starts 957, O 93, E_own 140.370065 (O/E_own 0.662534); c -0.335989, HR 0.714631 (date jackknife 0.362839 to 1.407502)
  4. codas outside the cohort end the silence: starts 816, O 79, E_own 110.639674 (O/E_own 0.714030); c -0.339702, HR 0.711983 (date jackknife 0.405935 to 1.248769)
  5. stricter duplicate rule (682 codas): starts 920, O 92, E_own 139.203399 (O/E_own 0.660903); c -0.458406, HR 0.632291 (date jackknife 0.384068 to 1.040940)
```

## Row 6: codas missing on the wearer's tag

`python3 -I experiments/other_shortage.py "$D" --marks`. No recount was written for this row.

```text
  sw119b codas not the wearer's on sw119a: marked there 4 of 5 during or within 2 s after the wearer's coda, 31 of 31 otherwise
  sw119a codas not the wearer's on sw119b: marked there 3 of 4 during or within 2 s after the wearer's coda, 37 of 38 otherwise
  sw090b codas not the wearer's on sw090a: marked there 28 of 30 during or within 2 s after the wearer's coda, 134 of 143 otherwise
  sw090a codas not the wearer's on sw090b: marked there 4 of 4 during or within 2 s after the wearer's coda, 223 of 226 otherwise
  sw091b codas not the wearer's on sw091a: marked there 9 of 9 during or within 2 s after the wearer's coda, 26 of 26 otherwise
  sw091a codas not the wearer's on sw091b: marked there 12 of 13 during or within 2 s after the wearer's coda, 19 of 19 otherwise
  sw133b codas not the wearer's on sw133a: marked there 0 of 0 during or within 2 s after the wearer's coda, 0 of 0 otherwise
all pairs, during or within 2 s after the wearer's coda: 60 of 65 (0.923)
all pairs, otherwise: 470 of 483 (0.973)
```

sw133a has no usable codas here, because its partner's codas have no labels and all of them match the wearer's own.

## Independent recount

`python3 -I experiments/other_shortage_check.py "$D"`. A separate agent (OpenAI GPT-6.2) wrote it from this plan, #548's plan and #548's result page. It did not read the scorer or #548's code, and it leaves out the rotations, which depend on #548's random generator. It matches the scorer on every shared count, coefficient, interval and per-date gain.

```text
anchor-all-tag silences=1774 starts=1617 cue=z O=275 E_own=156.348802 beta(z,c,w,o,q)=[0.711644,-0.419522,-0.097600,-0.065570,0.296140] HR=2.037338 CI=1.184869–3.503129
anchor-all-voice silences=1774 starts=1617 cue=z O=275 E_own=183.542768 beta(z,c,w,o,q)=[0.654034,-0.314794,-0.086011,-0.088407,0.448285] HR=1.923284 CI=1.028810–3.595436
anchor-not-near-voice silences=1156 starts=1003 cue=z O=139 E_own=113.544596 beta(z,c,w,o,q)=[0.319586,-0.448995,-0.150951,0.024777,0.231219] HR=1.376558 CI=0.824909–2.297118
primary cohort silences=1106 starts=957 voices=137 dates=12
primary silences=1106 starts=957 cue=c O=93 E_own=140.370065 beta(z,c,w,o,q)=[0.280404,-0.457859,-0.153221,0.032130,0.196671] HR=0.632637 CI=0.392394–1.019968
held_out 2014-04-16 starts=22 gain=+0.00160112
held_out 2014-04-24 starts=19 gain=-0.03693892
held_out 2015-03-02 starts=523 gain=-0.00333518
held_out 2015-03-19 starts=53 gain=+0.03049010
held_out 2015-03-26 starts=116 gain=+0.01361772
held_out 2015-03-31 starts=62 gain=+0.00877112
held_out 2015-04-01 starts=20 gain=-0.00235369
held_out 2015-04-07 starts=23 gain=-0.01194350
held_out 2015-04-10 starts=63 gain=+0.01765186
held_out 2016-04-12 starts=36 gain=+0.00491938
held_out 2016-05-12 starts=16 gain=+0.00876157
held_out 2016-05-13 starts=4 gain=-0.06128996 (below 10 starts)
held_out pooled starts=957 gain=+0.00228939
without 2015-03-02 starts_removed=523 c=-0.705908
1-all silences=1774 starts=1617 cue=c O=148 E_own=200.107877 beta(z,c,w,o,q)=[0.654034,-0.314794,-0.086011,-0.088407,0.448285] HR=0.729940 CI=0.499296–1.067126
1-near silences=618 starts=514 cue=c O=45 E_own=55.398032 beta(z,c,w,o,q)=[0.862044,-0.183876,-0.144786,-0.013283,0.277021] HR=0.832039 CI=0.630103–1.098692
2-end-lag silences=1106 starts=957 cue=c O=79 E_own=122.798175 beta(z,c,w,o,q)=[0.269285,-0.470682,-0.156696,0.031269,0.198752] HR=0.624576 CI=0.316746–1.231573
3-own-rate silences=1106 starts=957 cue=c O=93 E_own=140.370065 beta(z,c,w,o,q,r)=[0.409233,-0.335989,-0.149330,-0.066717,0.168055,0.747275] HR=0.714631 CI=0.362839–1.407502
4-censor-removed silences=1106 starts=816 cue=c O=79 E_own=110.639674 beta(z,c,w,o,q)=[0.406637,-0.339702,-0.169771,-0.003024,0.163965] HR=0.711983 CI=0.405935–1.248769
5-strict-duplicates silences=1049 starts=920 cue=c O=92 E_own=139.203399 beta(z,c,w,o,q)=[0.260333,-0.458406,-0.154285,0.031272,0.233150] HR=0.632291 CI=0.384068–1.040940
```

It also reported where the plans can be read two ways, and the values under the other reading (its message, not a committed output):
- **A flagged coda starts together with an unflagged one of the listener's.** Censoring at the tie leaves 956 primary starts instead of 957 and HR 0.632629 instead of 0.632637.
- **A flagged next coda excludes the silence before #548's other censoring instead of after it.** 1,105 silences instead of 1,106; no coefficient changes at six decimals.
- **Row 3: the listener's own start exactly at t.** Leaving it out gives HR 0.641 instead of 0.715.
- Reading the window ends of row 2 the other way, or recomputing the wearer's interval under row 5's flags, changes nothing.

## Post hoc identity checks, after an internal review

`python3 -I experiments/other_shortage_posthoc.py "$D"`. The reviewer computed these values first, with its own code; they agree.

```text
  primary, as scored: starts 957, O 93, E_own 140.370065 (O/E_own 0.662534); c -0.457859, HR 0.632637 (date jackknife 0.392394 to 1.019968)
(a) codas labelled as the wearer's 1352, more than 0.10 ms from its median interval 130
  without them as cues: starts 957, O 91, E_own 134.960680 (O/E_own 0.674270); c -0.420278, HR 0.656864 (date jackknife 0.431963 to 0.998859)
(b) voices with two or more interval groups 2 of 202, holding 378 of 957 starts; the two busiest voices: sw061b00 role 2 (265 starts, 6 groups), sw061b00 role 3 (113 starts, 2 groups)
  without those voices: starts 579, O 53, E_own 77.397752 (O/E_own 0.684774); c -0.540829, HR 0.582265 (date jackknife 0.391010 to 0.867069)
(c) 523 of 957 starts are on 2015-03-02
  without 2015-03-02: starts 434, O 28, E_own 45.332792 (O/E_own 0.617654); c -0.705908, HR 0.493660 (date jackknife 0.330567 to 0.737219)
(d) marked close to the wearer's coda 60 of 65 = 0.923 (Wilson 95% 0.832 to 0.967), otherwise 0.973; such a loss alone would give HR 0.949 (0.855 to 0.993)
```

## Push times (fork activity log)

- 2026-12-22T01:27:23Z branch_creation 7b45d22a
- 2026-12-22T01:29:32Z push 9c3f4bf7

The plan is `7b45d22a` and the gate `9c3f4bf7`. Scoring ran from 01:29:33 to 01:33:29 UTC (local clock).
