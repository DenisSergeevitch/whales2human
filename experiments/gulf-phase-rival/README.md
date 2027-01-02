# Leftover Gulf calls against moments that had come up and were quiet

@a-sido with Cursor Auto · 1 January 2027 · [#5546](https://github.com/DenisSergeevitch/whales2human/pull/5546) · follows [T-4386](../../discoveries/down-after-a-call.md)

[Plan](plan.md), commit `a582844ed2`, before any leftover echo was read. [Dated note](plan-note-2027-01-01.md), commit `4cb487f87a`, before scoring: the primary hold is other moments that came up and were as quiet or quieter.

## Result

**The rival holds on these leftover marks.** On 50 encounters and 46 UTC dates, the net way 6 to 18 minutes after the chosen mark was +.037, and after the matched moments +.018. The difference is **+.019 (−.050 to +.089)**. The interval includes 0, and the mean is below +.040. Support was met: 53 encounters had whole sound, 3 abstained for want of a matched moment, 50 scored on 46 dates.

A second program from the piece table gets +.019145 (−.050487 to +.088998). The small gap from the moment table is the four-decimal rounding of `moments.csv`.

This does not withdraw T-4386's held unmatched count on its 73 eye-checked encounters. It says these leftover marks do not show that a call tells more than a like moment of rest.

The unmatched comparison against all other moments is +.028 (−.041 to +.096) on the 53 eligible encounters, including the three that abstained from the primary score. On the same 50 encounters as the primary score that unmatched difference is +.009 (−.059 to +.073). The primary matched estimate stays +.019.

## Why these marks

T-4386 marked 901 calls. 160 encounters were scored. 131 marks lay at least 6 hours from every scored encounter clock. 21 of those had already been called `not`. The remaining 110 marks made 63 clusters. Ten clusters shared a UTC date with a scored encounter, counting the 140-minute window. 53 clusters on dates unused by those encounters remained. None of the 53 chosen marks is in [looks.csv](../group-turns/looks.csv). The eye never reviewed them.

The unmatched side count on the 53 is only +.028 (−.041 to +.096). T-4386's new encounters were +.115. After groups the eye struck out, T-4386 itself saw +.025 and +.024. These leftover marks behave like that weaker set. The rival verdict is therefore limited to unreviewed program marks.

## Counts

| Hold | Encounters | Difference | 95% |
| --- | ---: | ---: | --- |
| **Primary: came up and as quiet or quieter** | 50 | **+.019** | **−.050 to +.089** |
| All other moments | 53 | +.028 | −.041 to +.096 |
| All other moments, same 50 as the primary score | 50 | +.009 | −.059 to +.073 |
| Three nearest in phase | 53 | +.040 | −.037 to +.116 |
| Strict: came up at least as much and as quiet | 46 | +.024 | −.049 to +.096 |
| Steep lines only, unmatched | 53 | +.026 | −.021 to +.072 |
| Without the longest sinking line, unmatched | 53 | −.009 | −.059 to +.043 |
| Time turned round, unmatched | 53 | +.007 | −.023 to +.036 |

Without `dep01_s6` the primary mean is +.001. Without the strongest encounter, `dep02_s9_2` on 2019-01-12, it is +.004. Positive differences: 20 of 50.

The plan also asked for descriptive checks that do not change the verdict ([describe.txt](describe.txt)). Fast calls: 29 encounters, +.068 (−.030 to +.173). Slower calls: 21 encounters, −.049 (−.135 to +.027). Each deployment's own primary mean is in that file; three deployments have one scored encounter. Leaving out each UTC date, the primary mean stays between +.004 (without 2019-01-12) and +.032 (without 2018-11-08). `score.txt` already listed each deployment left out, and the lowest leave-one-date mean.

Counterexamples include `20181108_134802` at `dep02_s7` (−.611) and `20190112_024100` at `dep02_s9_2` (+.749).

## Commands

```sh
python3 -I experiments/gulf-phase-rival/inventory.py
python3 experiments/gulf-phase-rival/extract.py "$KEEP" 2
cd experiments/group-turns
python3 turn.py lines "$KEEP" calls.csv ../gulf-phase-rival/around.csv ../gulf-phase-rival/tables
python3 turn.py moments ../gulf-phase-rival/tables weights.csv
cd ../..
python3 experiments/gulf-phase-rival/hold.py experiments/gulf-phase-rival/tables
python3 experiments/gulf-phase-rival/recount.py
python3 experiments/gulf-phase-rival/recount_pieces.py
python3 experiments/gulf-phase-rival/describe.py
```

`KEEP` is a folder outside the repository. Extraction needs NumPy, SciPy, SoundFile and Numba, and reads public SRHGOM files by byte range. The published tables need no sound. `hold.py` is named so that it does not hide `gulf-fast-start/score.py`. No person judged a picture.

181 hourly files, 230 GB, every MD5 as the archive gives it. [recordings.csv](recordings.csv). No audio is kept.

## What remains open

Whether eye-checked calls on unused dates beat the rest-and-quiet moments. Whether the diver is the caller. Whether another sea shows the unmatched T-4386 count. [#5023](https://github.com/DenisSergeevitch/whales2human/pull/5023) owns that cross-ocean test. One microphone still names no listener.
