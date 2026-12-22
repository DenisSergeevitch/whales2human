# Recorded output · S62R seven-click ceiling, third review (post hoc)

**Post hoc, after a third independent review.** Verbatim output of [`s62r_seven_ceiling_review3.py`](s62r_seven_ceiling_review3.py), run on 22 December 2026 from commit `56a8bb8eb`, after the frozen verdict and both earlier reviews. It imports the scorer, `w04_remote.py`, `remote_shortage.py`, `s62r_seven_merge.py` and `s62r_seven_ceiling_review2.py` unchanged and takes eligibility and counts from the scorer's `row_record()` for the kept 5-, 6- and 7-click rows. It changes nothing in the plan, the scorer or the earlier recorded outputs. No separate code recounts these numbers. `$D` was the local data folder. With six worker processes the run took about 6 minutes on a loaded machine. Result: [seven-ceiling.md](../theories/current/seven-ceiling.md).

Section G counts sevens in the raw sheets. A sheet has a second annotation pass when five or more of its rows repeat every click (within 2 ms) of an earlier row; the pass starts at the first such row. A re-annotation is a kept seven in a second pass that shares four or more clicks with a kept first-pass row. Section H repeats the scorer's bootstrap (seed 20261222, 10,000 draws) with group labels; the first line reproduces the scorer exactly, and with other labels the random draws differ, so the second line is a Monte Carlo estimate of the same kind. Section I uses review2's band (0.85–1.15 times the last gap after the end, the first gap before the start) and its "if spread evenly" expectation; a starred row belongs to a pair of kept rows in one sheet sharing four or more clicks.

```text
$ python3 -I experiments/s62r_seven_ceiling_review3.py "$D/S62R" "$D/S62R/wav"
rows measured: 938 (kept 5-, 6- and 7-click rows); eligible n=5 529, n=6 83, n=7 92

G. raw rows by click count: sevens 162, eights 0
   sevens repeating every click of an earlier row in their sheet: 5 ['037:46', '037:69', '224:52', '224:54', '224:65']
   sevens dropped by #1058's duplicate rule: 5 ['037:46', '037:69', '224:52', '224:54', '224:65']; same rows: True
   CETI23-037: second pass from row 40; rows 0-39: 40 ({4: 4, 5: 34, 7: 2}), rows 40-: 40 ({4: 5, 5: 32, 7: 3}); 38 repeat every click of a first-pass row; not repeating one: ['58 (n=4, 85.3 s)', '79 (n=7, 7.6 s)']; first-pass rows not repeated in full: 2
      sevens and their status: ['6 (ipi)', '29 (ipi)', '46 (dropped)', '69 (dropped)', '79 (ipi)']
   CETI23-224: second pass from row 48; rows 0-47: 48 ({4: 5, 5: 29, 6: 5, 7: 7, 9: 2}), rows 48-: 49 ({4: 8, 5: 30, 6: 4, 7: 5, 9: 2}); 44 repeat every click of a first-pass row; not repeating one: ['68 (n=4, 69.5 s)', '77 (n=7, 56.5 s)', '84 (n=5, 39.9 s)', '86 (n=5, 35.9 s)', '88 (n=7, 30.9 s)']; first-pass rows not repeated in full: 8
      sevens and their status: ['4 (ipi)', '5 (ok)', '6 (ok)', '17 (ok)', '26 (ok)', '29 (ok)', '38 (ok)', '52 (dropped)', '54 (dropped)', '65 (dropped)', '77 (ok)', '88 (ok)']
   kept sevens in a second pass sharing >= 4 clicks with a first-pass kept row: {'224:77': ['29 (n=7, 6 shared)'], '224:88': ['39 (n=6, 4 shared)']}
   other kept sevens sharing >= 4 clicks with an earlier kept row: {'163b:6': ['4 (n=6, 4 shared)']}
   sevens without the second passes' repeats: 162 - 5 - 2 = 155
      eights expected at the DominicaCodas.csv 2005-2016 ratio (405 sevens, 275 eights): 162 sevens 110.0, 155 sevens 105.2
      eights expected at the DominicaCodas.csv 2005-2012 ratio (321 sevens, 180 eights): 162 sevens 90.8, 155 sevens 86.9
      eights expected at the dialogue table ratio (88 sevens, 91 eights): 162 sevens 167.5, 155 sevens 160.3

H. Resampling groups (scorer's bootstrap, seed and draws; other labels give other draws)
  as scored (recording numbers at most 5 apart): groups 17; sixes 31/83, sevens 28/92; D -0.0691, bootstrap 95% [-0.1997, +0.3121] (10000 draws); leave one out -0.1115 (without CETI23-203..205) to +0.0556 (without CETI23-221..225); DiD -0.0135; groups D>0 2/4; VERDICT INCONCLUSIVE
      most sevens: CETI23-221..225 with 56 of 92 sevens and 41 of 83 sixes; sevens r-d -0.0978 [-0.2258, +0.1053]
  13 March by file numbers: 205, 213, 213b and 221..225 together; 203, 203b, 203c apart: groups 16; sixes 31/83, sevens 28/92; D -0.0691, bootstrap 95% [-0.2090, +0.2847] (10000 draws); leave one out -0.0941 (without CETI23-104..109) to +0.0066 (without CETI23-205+213+221..225); DiD -0.0135; groups D>0 1/3; VERDICT INCONCLUSIVE
      most sevens: CETI23-205+213+221..225 with 60 of 92 sevens and 45 of 83 sixes; sevens r-d -0.0978 [-0.2086, +0.1667]
      eligible sixes and sevens per file in that group: 205 2/1; 213 2/3; 221 1/0; 222 15/27; 223 13/16; 224 7/8; 225 5/5

I. Rows with a match at 0.85-1.15 x the adjacent gap; * = in a pair of kept rows sharing >= 4 clicks (partner, shared clicks)
  n=6 after : 12 (if spread evenly 5.9) ['184:5', '190:5', '203b:23', '222:21', '222:154', '222:167', '223:11', '223:110', '223:127', '224:31*', '224:33*', '225:5']
      in a pair: ['224:31 with 224:79 (4)', '224:33 with 224:81 (4)']; without them 10 (if spread evenly 4.1)
  n=6 before: 13 (if spread evenly 6.2) ['163c:5', '163c:7', '164:13', '164:16*', '205:0', '222:4*', '222:50', '222:65', '222:96', '222:100', '222:168', '222:169', '223:73']
      in a pair: ['164:16 with 164:15 (5)', '222:4 with 222:6 (4)']; without them 11 (if spread evenly 5.0)
  n=7 after : 11 (if spread evenly 5.2) ['070:6', '164:10', '203:30', '203:32', '222:25', '222:64', '222:71', '222:98', '223:137', '224:17', '224:77*']
      in a pair: ['224:77 with 224:29 (6)']; without them 10 (if spread evenly 4.8)
  n=7 before: 16 (if spread evenly 4.8) ['163b:0', '163c:2', '164:5', '203:26', '203:30', '203:32', '203b:3', '213:0', '213:8', '222:8', '222:13', '222:24', '222:33', '223:66', '223:68', '224:26*']
      in a pair: ['224:26 with 224:75 (6)']; without them 15 (if spread evenly 4.3)
  matches of eligible sixes and sevens: 255; closest annotated click (any of the 6221 click times of the raw rows in the same sheet) 8.6 ms; all >= 5 ms: True
```
