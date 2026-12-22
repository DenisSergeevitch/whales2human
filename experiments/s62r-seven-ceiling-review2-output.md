# Recorded output · S62R seven-click ceiling, second review (post hoc)

**Post hoc, after a second independent review.** Verbatim output of [`s62r_seven_ceiling_review2.py`](s62r_seven_ceiling_review2.py), run on 22 December 2026 from commit `a99f9cc87`, after the frozen verdict and the first review. It imports the scorer, `w04_remote.py`, `remote_shortage.py` and `s62r_seven_merge.py` unchanged and takes eligibility and counts from the scorer's `row_record()`. It changes nothing in the plan, the scorer or [the scorer's recorded output](s62r-seven-ceiling-output.md). No separate code recounts these numbers. `$D` was the local data folder. Result: [seven-ceiling.md](../theories/current/seven-ceiling.md).

Section C counts, per click count and side, the rows with at least one match and, of those, the rows with a match at 0.85–1.15 times the adjacent gap (the last gap after the end, the first gap before the start). "If spread evenly" is the expected number of such rows if each row's matches fell uniformly over its window. Section E repeats the scorer's bootstrap (seed 20261222, 10,000 draws) with other group labels; with other labels the random draws differ, so the first line reproduces the scorer exactly and the others are Monte Carlo estimates of the same kind. Section F treats two kept rows in one sheet that list four or more of the same click times (within 2 ms) as one coda annotated twice.

*Replaced post hoc after a third review:* section E's second grouping is labelled "documented day", but only 205 and 225 are dated; 221–224 join by file number and 213 is left out. Its third grouping ("203..205, 213 and 221..225 as one day (inferred dates)", 69 of 92 sevens) puts 203, 203b and 203c on 13 March, against their file numbers: S120 dates their neighbours 202 and 204 to 11 March. The grouping by file number (205, 213 and 221..225 together, 203 files apart) is in [the third-review output](s62r-seven-ceiling-review3-output.md), section H. The lines below are left as printed.

```text
$ python3 -I experiments/s62r_seven_ceiling_review2.py "$D/S62R" "$D/S62R/wav" "$D/S01/DominicaCodas.csv"
A. rows in the 33 sheets: 1184; by click count {3: 2, 4: 164, 5: 730, 6: 120, 7: 162, 9: 5, 10: 1}; rows with >= 9 clicks 6
   sheet width (columns): <= 7 in 30 of 33 (exactly 7: 23, narrower: 7); wider: CETI23-203 (9), CETI23-203b (10), CETI23-224 (9)
   n=5: kept 663, untested 134 (20.2%: ipi 133, edge 0, window 1)
   n=6: kept 118, untested 35 (29.7%: ipi 34, edge 0, window 1)
   n=7: kept 157, untested 65 (41.4%: ipi 65, edge 0, window 0)

B. S01 DominicaCodas.csv: 8719 codas, years 2005-2016 (2005, 2007, 2008, 2009, 2010, 2011, 2012, 2014, 2015, 2016)
   all rows: sevens 405, eights 275, >= 8 clicks 567; eights expected for 162 S62R sevens 110.0; share >= 8 among >= 7 0.583
      expected after-minus-decoy excess if sevens were cut: share x recall7 x (1 - d7) = 0.583 x 0.864 x (1 - 0.402) = +0.301 (without the decoy term +0.504)
   2005-2012 rows: sevens 321, eights 180, >= 8 clicks 374; eights expected for 162 S62R sevens 90.8; share >= 8 among >= 7 0.538
      expected after-minus-decoy excess if sevens were cut: share x recall7 x (1 - d7) = 0.538 x 0.864 x (1 - 0.402) = +0.278 (without the decoy term +0.465)

C. Window length L (after window 20 ms to L; decoy 20 ms to L + 20 ms) and matches at 0.85-1.15 x the adjacent gap (last gap after the end, first gap before the start)
  n=5: eligible 529, median L 526 ms
    after : rows with a match 28; with one at the rhythm 5 (if spread evenly over the window 3.1); files 2; within 0.5 ms of the gap 0 []
    before: rows with a match 32; with one at the rhythm 10 (if spread evenly over the window 5.9); files 7; within 0.5 ms of the gap 0 []
  n=6: eligible 83, median L 200 ms
    after : rows with a match 31; with one at the rhythm 12 (if spread evenly over the window 5.9); files 7; within 0.5 ms of the gap 4 ['222:21', '223:11', '224:31', '224:33']
    before: rows with a match 38; with one at the rhythm 13 (if spread evenly over the window 6.2); files 5; within 0.5 ms of the gap 1 ['163c:7']
  n=7: eligible 92, median L 372 ms
    after : rows with a match 28; with one at the rhythm 11 (if spread evenly over the window 5.2); files 6; within 0.5 ms of the gap 2 ['203:30', '222:71']
    before: rows with a match 37; with one at the rhythm 16 (if spread evenly over the window 4.8); files 9; within 0.5 ms of the gap 0 []

D. Decoy at the after window's length (20 ms to L before the first click)
  n=5: after 28, decoy 32, equal-length decoy 32; r-d -0.0076 -> -0.0076
  n=6: after 31, decoy 38, equal-length decoy 37; r-d -0.0843 -> -0.0723
  n=7: after 28, decoy 37, equal-length decoy 37; r-d -0.0978 -> -0.0978

E. Resampling groups. T-1056's page dates CETI23-205 and 225 (unit R) to 13 March 2023 from S120; recording numbers put them in different groups.
  as scored (recording numbers at most 5 apart): groups 17; sixes 31/83, sevens 28/92; D -0.0691, bootstrap 95% [-0.1997, +0.3121] (10000 draws); leave one out -0.1115 (without CETI23-203..205) to +0.0556 (without CETI23-221..225); DiD -0.0135; groups D>0 2/4; VERDICT INCONCLUSIVE
      most sevens: CETI23-221..225 with 56 of 92 sevens and 41 of 83 sixes; sevens r-d -0.0978 [-0.2258, +0.1053]
  CETI23-205 joined to 221..225 (documented day): groups 17; sixes 31/83, sevens 28/92; D -0.0691, bootstrap 95% [-0.1939, +0.2717] (10000 draws); leave one out -0.0941 (without CETI23-104..109) to +0.0214 (without CETI23-205+221..225); DiD -0.0135; groups D>0 1/3; VERDICT INCONCLUSIVE
      most sevens: CETI23-205+221..225 with 57 of 92 sevens and 43 of 83 sixes; sevens r-d -0.0978 [-0.2188, +0.1111]
  203..205, 213 and 221..225 as one day (inferred dates): groups 15; sixes 31/83, sevens 28/92; D -0.0691, bootstrap 95% [-0.2467, +0.2692] (10000 draws); leave one out -0.0941 (without CETI23-104..109) to -0.0201 (without CETI23-163..164); DiD -0.0135; groups D>0 1/3; VERDICT INCONCLUSIVE
      most sevens: CETI23-13-March with 69 of 92 sevens and 47 of 83 sixes; sevens r-d -0.0978 [-0.2647, +0.2353]
  inside CETI23-221..225: n=5 after 17/229, decoy 22; n=6 after 17/41, decoy 20; n=7 after 14/56, decoy 21

F. Rows annotated twice
  CETI23-037: 80 rows; 38 repeat every click of an earlier row (first at row 40); rows 0-39 span 10.7-135.1 s, rows 40- span 7.6-135.1 s
  CETI23-224: 97 rows; 44 repeat every click of an earlier row (first at row 48); rows 0-47 span 1.7-150.0 s, rows 48- span 1.7-150.0 s
  kept-row pairs in one sheet sharing >= 3 clicks within 2 ms:
    6 shared: 224:5 (n=7, ok continued) and 224:53 (n=6, ok not continued)
    6 shared: 224:26 (n=7, ok not continued) and 224:75 (n=6, ok not continued)
    6 shared: 224:29 (n=7, ok continued) and 224:77 (n=7, ok continued)
    5 shared: 164:15 (n=6, ok continued) and 164:16 (n=6, ok continued)
    4 shared: 163b:4 (n=6, ipi) and 163b:6 (n=7, ok not continued)
    4 shared: 192:6 (n=4, ok) and 192:7 (n=5, ok not continued)
    4 shared: 222:4 (n=6, ok continued) and 222:6 (n=4, ok)
    4 shared: 224:31 (n=6, ok continued) and 224:79 (n=4, ok)
    4 shared: 224:33 (n=6, ok continued) and 224:81 (n=4, ok)
    4 shared: 224:39 (n=6, ok not continued) and 224:88 (n=7, ok not continued)
    3 shared: 038:8 (n=7, ok not continued) and 038:9 (n=7, ok continued)
    3 shared: 223:134 (n=6, ok not continued) and 223:135 (n=6, ipi)
    3 shared: 224:20 (n=5, ipi) and 224:68 (n=4, ipi)
  continued sixes and sevens whose earliest match is another row's earliest match: ['164:15', '164:16', '224:29', '224:77', '232:7', '232:8']
  without the later row of each pair (same resampling as the scorer):
   >= 4 shared, any kept rows: dropped ['163b:6', '164:16', '192:7', '222:6', '224:53', '224:75', '224:77', '224:79', '224:81', '224:88']; fives 28/528
       : groups 17; sixes 30/80, sevens 27/89; D -0.0716, bootstrap 95% [-0.1939, +0.3141] (10000 draws); leave one out -0.1158 (without CETI23-203..205) to +0.0829 (without CETI23-221..225); DiD -0.0261; groups D>0 2/4; VERDICT INCONCLUSIVE
      most sevens: CETI23-221..225 with 54 of 89 sevens and 39 of 80 sixes; sevens r-d -0.1011 [-0.2321, +0.1081]
   >= 4 shared, both rows eligible (any click count): dropped ['164:16', '192:7', '222:6', '224:53', '224:75', '224:77', '224:79', '224:81', '224:88']; fives 28/528
       : groups 17; sixes 30/80, sevens 27/90; D -0.0750, bootstrap 95% [-0.1994, +0.3125] (10000 draws); leave one out -0.1191 (without CETI23-203..205) to +0.0718 (without CETI23-221..225); DiD -0.0250; groups D>0 2/4; VERDICT INCONCLUSIVE
      most sevens: CETI23-221..225 with 54 of 90 sevens and 39 of 80 sixes; sevens r-d -0.1000 [-0.2264, +0.1053]
   >= 3 shared, any kept rows: dropped ['038:9', '163b:6', '164:16', '192:7', '222:6', '223:135', '224:53', '224:68', '224:75', '224:77', '224:79', '224:81', '224:88']; fives 28/528
       : groups 17; sixes 30/80, sevens 26/88; D -0.0795, bootstrap 95% [-0.2048, +0.2961] (10000 draws); leave one out -0.1252 (without CETI23-203..205) to +0.0653 (without CETI23-221..225); DiD -0.0386; groups D>0 2/4; VERDICT INCONCLUSIVE
      most sevens: CETI23-221..225 with 54 of 88 sevens and 39 of 80 sixes; sevens r-d -0.1136 [-0.2703, +0.0645]
```
