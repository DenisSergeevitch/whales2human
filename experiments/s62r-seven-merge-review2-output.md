# Output: S62R seven-click merge check, post hoc after the second independent review

Verbatim output, 22 December 2026. **Post hoc**: written and run after the frozen score, the first independent review and a second one. Not a test, and the verdict stays UNRESOLVED under the [plan](s62r-seven-merge-plan.md)'s rule. The frozen output is in [s62r-seven-merge-output.md](s62r-seven-merge-output.md) and is left as committed. Inputs: the 33 S62R XLS sheets and 33 WAVs, all verified against [paired-opening.sha256](paired-opening.sha256) by the scripts.

Section 1 reads the frozen tally under the plan's three-way rule and under #1058's own rule ([fourth-remote.md](../theories/current/fourth-remote.md#next-test): "If fewer than 5 of the 9 sharp sevens are single-source, record that merged calls explain the S62R sharp sevens"). Section 5 rebuilds the separate recount's first run, which was described but not recorded and never committed, by removing the 1 µs gap rounding. It is a reconstruction, not the original output.

```text
$ python3 -I experiments/s62r_seven_merge_review2.py "$D/S62R" "$D/S62R/wav"
1. primary tally under two rules
  sharp sevens: two-source 1, single-source 1, unresolved 7
  plan's rule (>= 5 two-source: merged; >= 5 single-source: weakened; else unresolved): UNRESOLVED
  #1058's rule (fewer than 5 single-source: merged): merged calls explain the S62R sharp sevens
  scored in #1058's 6/7 (6): CETI23-203b:18, CETI23-203b:31, CETI23-223:205, CETI23-223:35, CETI23-223:47, CETI23-223:52
    two-source 1, single-source 0, unresolved 5
  no peer, not scored (3): CETI23-104:5 single-source, CETI23-104:6 unresolved, CETI23-222:57 unresolved

2. second consistent voice: clusters of flagged sharp sevens (click numbers 1-7)
  CETI23-104:6: 2.071 1.828 1.986 1.923 1.873 3.157 3.146 | main [2, 5] second [6, 7] | does not fit a tested junction
  CETI23-203b:18: 3.162 3.129 3.140 3.146 2.970 2.960 2.949 | main [1, 2, 3, 4] second [5, 6, 7] | fits a tested junction
  CETI23-222:57: 2.737 2.141 2.772 2.757 2.158 4.506 2.822 | main [1, 3, 4, 7] second [2, 5] | does not fit a tested junction
  CETI23-223:52: 3.594 4.625 3.586 2.778 3.594 2.759 2.763 | main [1, 3, 5] second [4, 6, 7] | does not fit a tested junction
  CETI23-223:205: 3.500 2.767 2.850 3.436 3.451 2.841 1.915 | main [1, 4, 5] second [3, 6] | does not fit a tested junction
  fit a tested junction: 1 of 5; do not fit: 4

3. second consistent voice: sharp sevens against other kept 7-click rows (rows not independent; descriptive)
  sharp 5/9 vs other sevens, without the 4 mild sevens (as in the post hoc section 4) 43/144: odds ratio 2.94, Fisher two-sided p 0.140
  sharp 5/9 vs all other sevens 43/148: odds ratio 3.05, Fisher two-sided p 0.133

4. overlapping rows: single-click IPI (ms) / level (dB); lag = ms after the nearest earlier click of the other row
  CETI23-203b:18: row IPI 3.142 agree 0.57 | clicks 3.16 3.13 3.14 3.15 2.97 2.96 2.95 | levels -39.7 -38.9 -39.0 -41.1 -39.7 -39.6 -39.8 | mean level -39.7
  CETI23-203b:19: row IPI 2.424 agree 0.20 | clicks 2.76 2.42 2.56 2.69 2.73 | levels -27.5 -28.1 -27.8 -28.7 -28.9 | mean level -28.2
    lags of CETI23-203b:18 clicks 1-7 after CETI23-203b:19: - 179 162 294 34 26 32
  CETI23-203b:31: row IPI 3.066 agree 0.71 | clicks 3.13 3.00 3.07 3.09 3.07 3.06 3.06 | levels -36.2 -36.8 -36.5 -34.0 -34.1 -34.2 -34.1 | mean level -35.1
  CETI23-203b:32: row IPI 3.174 agree 0.75 | clicks 3.08 3.18 3.17 3.16 | levels -45.1 -45.2 -44.1 -43.6 | mean level -44.5
    lags of CETI23-203b:31 clicks 1-7 after CETI23-203b:32: - - 135 276 388 130 320
  CETI23-223:47: row IPI 1.830 agree 0.29 | clicks 1.83 4.90 2.42 4.96 3.37 2.49 4.88 | levels -43.2 -38.1 -37.8 -39.4 -39.2 -39.6 -39.9 | mean level -39.6
  CETI23-223:48: row IPI 2.668 agree 1.00 | clicks 2.67 2.65 2.65 2.69 2.68 | levels -23.2 -25.6 -24.5 -23.6 -22.8 | mean level -23.9
    lags of CETI23-223:47 clicks 1-7 after CETI23-223:48: 17 35 140 229 378 446 502

5. reconstruction of the recount's first run (gap rounding removed; not the original output)
kept 1093; sharp sevens 9; mild sevens 4; matched cases 8
  sharp CETI23-104:5: single-source
  sharp CETI23-104:6: unresolved
  sharp CETI23-203b:18: two-source
  sharp CETI23-203b:31: unresolved
  sharp CETI23-222:57: unresolved
  sharp CETI23-223:205: unresolved
  sharp CETI23-223:35: unresolved
  sharp CETI23-223:47: unresolved
  sharp CETI23-223:52: unresolved
  mild CETI23-203:82: unresolved
  mild CETI23-222:22: single-source
  mild CETI23-222:64: single-source
  mild CETI23-225:40: single-source
primary: two-source 1, single 1, unresolved 7 -> UNRESOLVED
rescore (unresolved as annotated): 5/8 vs 0.00
rescore (unresolved fail): 0/8 vs 0.00
```
