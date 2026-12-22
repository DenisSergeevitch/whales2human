# Gate and alignment before scoring

Committed before any unmarked candidate was counted. Command: `reply_gap_audio.py "$D" --gate`. [Plan](reply-gap-audio-plan.md). The plan named a new manifest, `reply-gap-audio.sha256`; the 19 FLAC files turned out byte-identical to the existing [may-audio.sha256](may-audio.sha256) from [#7](https://github.com/DenisSergeevitch/whales2human/pull/7), so the scripts check that manifest and read the FLACs from `$D/S04` beside the worksheets.

All 19 recordings align without an offset: annotated wearer clicks sit on loud transients (median peak 5,658–32,198 times the random-time level). The threshold is 0.5 × the 10th percentile of annotated wearer click peaks in each recording (each has at least 20 wearer clicks).

| Recording | Threshold | Wearer clicks above | Non-wearer clicks above |
| --- | ---: | ---: | ---: |
| sw140a_Coda_2 | 0.516 | 0.980 (50) | 0.080 (100) |
| sw140a_Coda_3 | 0.516 | 1.000 (25) | 0.273 (55) |
| sw140a_Coda_15 | 0.499 | 0.974 (38) | 0.179 (56) |
| sw140a_Coda_16 | 0.452 | 1.000 (71) | 0.103 (39) |
| sw140b_Coda_11 | 0.334 | 0.958 (120) | 0.583 (96) |
| sw140b_Coda_12 | 0.437 | 1.000 (64) | 0.000 (49) |
| sw140b_Coda_13 | 0.290 | 1.000 (66) | 0.673 (52) |
| sw140b_Coda_14 | 0.431 | 1.000 (40) | none |
| sw140b_Coda_25 | 0.325 | 0.991 (117) | 0.337 (273) |
| sw140b_Coda_27 | 0.208 | 0.974 (153) | 0.228 (290) |
| sw143a_Coda_1 | 0.418 | 1.000 (40) | none |
| sw143a_Coda_2 | 0.494 | 1.000 (68) | 0.000 (10) |
| sw143a_Coda_3 | 0.460 | 1.000 (109) | 0.414 (29) |
| sw143a_Coda_4 | 0.502 | 1.000 (48) | 1.000 (10) |
| sw143a_Coda_5 | 0.503 | 0.980 (50) | 0.000 (24) |
| sw143a_Coda_6 | 0.376 | 1.000 (40) | none |
| sw143a_Coda_7 | 0.494 | 1.000 (137) | 0.101 (168) |
| sw143a_Coda_8 | 0.504 | 0.990 (99) | 0.600 (55) |
| sw143a_Coda_9 | 0.280 | 1.000 (28) | none |

Click counts in brackets. **Recall** of voice-checked wearer codas: **230/239 = 0.962** overall and **53/54 = 0.981** for wearer codas that follow a non-wearer coda ending 0–4 s earlier. **Gate: pass.**

**Caveat recorded before scoring.** Loudness does not separate the wearer from every other voice. In sw140b_Coda_11, sw140b_Coda_13, sw143a_Coda_4 and sw143a_Coda_8 more than half the annotated non-wearer clicks reach the threshold. An unmarked loud candidate in those recordings may be another whale. The plan is unchanged; this limits how a large unmarked count could be read, not a small one.

## Long trains (planned report, added after review)

Printed by `reply_gap_audio.py --trains` after the maintainer's and @siriusfreak's reviews. The plan lists long trains under "Reported, not decisive", and this mode prints them.

```text
Planned report (long trains), added after review
  sw140b_Coda_25: long train at 112.316 s, 16 clicks over 2.517 s, gap after the preceding non-wearer coda none
  sw140b_Coda_25: wearer coda at 112.315 s not covered; inside a long train: yes
  sw140b_Coda_27: long train at 123.070 s, 12 clicks over 3.109 s, gap after the preceding non-wearer coda none
  sw140b_Coda_27: wearer coda at 123.070 s not covered; inside a long train: yes
  sw143a_Coda_4: long train at 3.580 s, 18 clicks over 1.043 s, gap after the preceding non-wearer coda none
  sw143a_Coda_4: long train at 11.615 s, 20 clicks over 1.149 s, gap after the preceding non-wearer coda none
  sw143a_Coda_4: wearer coda at 3.580 s not covered; inside a long train: yes
  sw143a_Coda_4: wearer coda at 11.615 s not covered; inside a long train: yes
  sw143a_Coda_6: long train at 28.548 s, 16 clicks over 12.559 s, gap after the preceding non-wearer coda none
  sw143a_Coda_7: long train at 62.110 s, 9 clicks over 3.238 s, gap after the preceding non-wearer coda none
  sw143a_Coda_7: wearer coda at 62.110 s not covered; inside a long train: yes
  sw143a_Coda_7: wearer coda at 64.202 s not covered; inside a long train: yes
  sw143a_Coda_8: long train at 31.222 s, 9 clicks over 3.160 s, gap after the preceding non-wearer coda none
  sw143a_Coda_8: long train at 43.619 s, 9 clicks over 3.267 s, gap after the preceding non-wearer coda 4.063 s
  sw143a_Coda_8: wearer coda at 33.088 s not covered; inside a long train: yes
  sw143a_Coda_8: wearer coda at 31.222 s not covered; inside a long train: yes
  sw143a_Coda_8: wearer coda at 43.619 s not covered; inside a long train: yes
  long trains 8; starting 0-2 s after a non-wearer coda 0
```

## Tag-pair inventory (`--pair`, recorded after review)

Printed by `reply_gap_audio.py --pair`, which reads only the seven 20 May worksheets and needs no audio.

```text
sw140a_Coda_15 / sw140b_Coda_19: 9 shared codas, 3 credited to both wearers, offset spread 9 ms; overlap 151.6 s holds 9 sw140a and 8 sw140b wearer codas
sw140a_Coda_16 / sw140b_Coda_21: 13 shared codas, 6 credited to both wearers, offset spread 7 ms; overlap 117.3 s holds 10 sw140a and 15 sw140b wearer codas
```
