# T03 · Moved-boundary results

**Owner:** @zom-2018 · **PR:** [#167](https://github.com/DenisSergeevitch/whales2human/pull/167) · **Status:** exploratory sensitivity analysis, not replication.

This record corresponds to the frozen plan in [PR #107](https://github.com/DenisSergeevitch/whales2human/pull/107). It reuses the seven S01 development encounters and the single S05 birth encounter. The score rule and the plan-compliant verdict are reported separately.

Run from the repository root with raw inputs outside the checkout:

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/moved_boundary_independent.py --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv" --details --sweep --deletions
python3 -I experiments/moved_boundary_check.py --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv"
python3 -I experiments/moved_boundary_independent.py --self-check
```

The primary replay used Python 3.15.3 and only the standard library plus the tracked `closing.py`. The independent checker reproduces the full report without importing either project module and also passed under Python 3.12. The S01 and S05 SHA-256 checks are built into the scripts. The full output below includes all hit-to-miss rows, coverage/short-call diagnostics, leave-one-date/recording-out rows and the threshold sweep.

**Interpretation:** the score rule says `survives`, but literal trigger-gap cuts abstain in every forecast. The final plan-compliant verdict is therefore `no verdict`. Deletion ratios are sensitivity analyses, not confidence intervals. Blind independent annotation on new encounters remains necessary.

## Review comparison

The primary `moved_boundary_independent.py` and independent `moved_boundary_check.py` outputs match line-for-line; the checker adds only `independent full-report check passed`. Their counts are:

| Check | Primary | Independent checker |
| --- | --- | --- |
| Dominica eligible / no forecast / forecasts | 115 / 41 / 74 | 115 / 41 / 74 |
| Dominica unjoined raw / matched / O−E | 71/74; 52/54 vs 32.6667; +19.3333 | same |
| Dominica joined raw / matched / O−E | 68/74; 50/54 vs 31.6667; +18.3333 | same |
| Dominica any-voice raw / matched / O−E | 60/74; 44/54 vs 30.3333; +13.6667 | same |
| Dominica no-boundary raw / matched / O−E | 68/74; 50/54 vs 31.6667; +18.3333 | same |
| Birth eligible / no forecast / forecasts | 96 / 12 / 84 | 96 / 12 / 84 |
| Birth unjoined raw / matched / O−E | 79/84; 72/76 vs 42.1667; +29.8333 | same |
| Birth joined raw / matched / O−E | 64/84; 57/76 vs 33.0000; +24.0000 | same |
| Birth any-voice raw / matched / O−E | 55/84; 48/76 vs 29.3333; +18.6667 | same |
| Birth no-boundary raw / matched / O−E | 61/84; 54/76 vs 28.1667; +25.8333 | same |

Both implementations identify the same **18 hit-to-miss forecasts**: Dominica rows **400, 401, 1362** and birth rows **394, 960, 1040, 1157, 1243, 1855, 1895, 1993, 2048, 2115, 2742, 4442, 4751, 4978, 5004**. The checker asserts this exact list; before/after remaining counts are in the full output below.

Both deletion reports contain **24 omissions** (7 Dominica dates and 17 birth recordings), each with an omitted-forecast count. Dominica omissions are **8, 0, 0, 40, 5, 10, 11** for dates 2014-04-16 through 2015-03-31 in the table order below. Birth omissions are **3, 0, 15, 2, 4, 2, 14, 3, 0, 3, 0, 1, 0, 0, 29, 5, 3** for CETI23-277, 278, 279, 280, 281, 282, 283, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294 respectively. The full named rows and scores are below.

For S05, `SegmentWhale` is an **overlap index**, not a verified caller. Any-voice results are sensitivity checks; a recurring number does not establish continuity of caller. #107 supplies the frozen plan only (commit `c1fa1c3`); #167 supplies the independent implementation and second checker. Reused encounters make this a reproducibility/sensitivity check, not biological replication or a new #107 result.

## Full replay output

```text
dominica: eligible 115; no forecast 41; forecasts 74
dominica unjoined: raw 71/74; matched 52/54 vs 32.6667; O-E=+19.3333
birth: eligible 96; no forecast 12; forecasts 84
birth unjoined: raw 79/84; matched 72/76 vs 42.1667; O-E=+29.8333
dominica joined T=0.600: raw 68/74; matched 50/54 vs 31.6667; O-E=+18.3333
dominica any-voice T=0.600: raw 60/74; matched 44/54 vs 30.3333; O-E=+13.6667
dominica no boundaries 1s: raw 68/74; matched 50/54 vs 31.6667; O-E=+18.3333
dominica planted cuts: literal trigger-gap abstentions 74/74; post-forecast recovery 66/66; failures 0; valid False
coverage: dropped forecasts 0; dropped peer entries 1
coverage joined T=0.600: raw 68/74; matched 49/53 vs 30.6667; O-E=+18.3333
short calls: forecasts with peer remaining>=3 38; forecasts total>=12 71; peer total>=12 entries 134
  hit-to-miss dominica row 400 sw061b002_14375: remaining 1 -> 24
  hit-to-miss dominica row 401 sw061b002_14375: remaining 2 -> 7
  hit-to-miss dominica row 1362 sw078a001_3209: remaining 1 -> 19
birth joined T=0.600: raw 64/84; matched 57/76 vs 33.0000; O-E=+24.0000
birth any-voice T=0.600: raw 55/84; matched 48/76 vs 29.3333; O-E=+18.6667
birth no boundaries 1s: raw 61/84; matched 54/76 vs 28.1667; O-E=+25.8333
birth planted cuts: literal trigger-gap abstentions 84/84; post-forecast recovery 69/69; failures 0; valid False
coverage: dropped forecasts 0; dropped peer entries 0
coverage joined T=0.600: raw 64/84; matched 57/76 vs 33.0000; O-E=+24.0000
short calls: forecasts with peer remaining>=3 57; forecasts total>=12 83; peer total>=12 entries 211
  hit-to-miss birth row 394 CETI23-277: remaining 1 -> 6
  hit-to-miss birth row 960 CETI23-279: remaining 2 -> 6
  hit-to-miss birth row 1040 CETI23-279: remaining 2 -> 7
  hit-to-miss birth row 1157 CETI23-279: remaining 0 -> 15
  hit-to-miss birth row 1243 CETI23-279: remaining 1 -> 5
  hit-to-miss birth row 1855 CETI23-282: remaining 1 -> 6
  hit-to-miss birth row 1895 CETI23-283: remaining 1 -> 13
  hit-to-miss birth row 1993 CETI23-283: remaining 0 -> 8
  hit-to-miss birth row 2048 CETI23-283: remaining 1 -> 15
  hit-to-miss birth row 2115 CETI23-285: remaining 2 -> 7
  hit-to-miss birth row 2742 CETI23-287: remaining 1 -> 6
  hit-to-miss birth row 4442 CETI23-292: remaining 2 -> 7
  hit-to-miss birth row 4751 CETI23-292: remaining 1 -> 6
  hit-to-miss birth row 4978 CETI23-292: remaining 2 -> 7
  hit-to-miss birth row 5004 CETI23-292: remaining 1 -> 11
score rule: survives; planted control valid: False
verdict: no verdict
dominica delete 2014-04-16: unjoined O-E=+19.0000; joined O-E=+18.0000; retention=0.947; omitted forecasts=8
dominica delete 2014-04-24: unjoined O-E=+19.3333; joined O-E=+18.3333; retention=0.948; omitted forecasts=0
dominica delete 2014-04-29: unjoined O-E=+19.3333; joined O-E=+18.3333; retention=0.948; omitted forecasts=0
dominica delete 2015-03-02: unjoined O-E=+5.8333; joined O-E=+5.8333; retention=1.000; omitted forecasts=40
dominica delete 2015-03-19: unjoined O-E=+19.3333; joined O-E=+18.3333; retention=0.948; omitted forecasts=5
dominica delete 2015-03-26: unjoined O-E=+17.8333; joined O-E=+16.8333; retention=0.944; omitted forecasts=10
dominica delete 2015-03-31: unjoined O-E=+15.3333; joined O-E=+14.3333; retention=0.935; omitted forecasts=11
birth delete CETI23-277: unjoined O-E=+30.0000; joined O-E=+23.3333; retention=0.778; omitted forecasts=3
birth delete CETI23-278: unjoined O-E=+29.8333; joined O-E=+24.0000; retention=0.804; omitted forecasts=0
birth delete CETI23-279: unjoined O-E=+27.3333; joined O-E=+24.6667; retention=0.902; omitted forecasts=15
birth delete CETI23-280: unjoined O-E=+29.5000; joined O-E=+23.3333; retention=0.791; omitted forecasts=2
birth delete CETI23-281: unjoined O-E=+21.1667; joined O-E=+19.1667; retention=0.906; omitted forecasts=4
birth delete CETI23-282: unjoined O-E=+28.8333; joined O-E=+23.6667; retention=0.821; omitted forecasts=2
birth delete CETI23-283: unjoined O-E=+25.8333; joined O-E=+23.0000; retention=0.890; omitted forecasts=14
birth delete CETI23-285: unjoined O-E=+32.0000; joined O-E=+27.0000; retention=0.844; omitted forecasts=3
birth delete CETI23-286: unjoined O-E=+29.8333; joined O-E=+24.0000; retention=0.804; omitted forecasts=0
birth delete CETI23-287: unjoined O-E=+34.3333; joined O-E=+22.3333; retention=0.650; omitted forecasts=3
birth delete CETI23-288: unjoined O-E=+29.8333; joined O-E=+24.0000; retention=0.804; omitted forecasts=0
birth delete CETI23-289: unjoined O-E=+30.1667; joined O-E=+24.3333; retention=0.807; omitted forecasts=1
birth delete CETI23-290: unjoined O-E=+29.8333; joined O-E=+24.0000; retention=0.804; omitted forecasts=0
birth delete CETI23-291: unjoined O-E=+29.8333; joined O-E=+24.0000; retention=0.804; omitted forecasts=0
birth delete CETI23-292: unjoined O-E=+18.1667; joined O-E=+13.6667; retention=0.752; omitted forecasts=29
birth delete CETI23-293: unjoined O-E=+27.5000; joined O-E=+21.3333; retention=0.776; omitted forecasts=5
birth delete CETI23-294: unjoined O-E=+28.5000; joined O-E=+22.3333; retention=0.784; omitted forecasts=3
dominica sweep: first T at half launch score = 2.3000000000000003
birth sweep: first T at half launch score = 1.55
```
