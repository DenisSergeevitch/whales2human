# Does the wearer repeat more often after no other marked start?

**Inconclusive.** Only 14 and 19 anchors cleared matching, below the [planned](silent-repeat-plan.md) minimum of 20 per arm (d2ac7a4b). On four reused dates, the wearer repeated the same type and count 11/14 times after no other marked start and 16/19 after a prompt start. All matched anchors were five-click 1+1+3. There is little information about switching and none about contrasts across initial types.

Unlike [#1071](https://github.com/DenisSergeevitch/whales2human/pull/1071), which examines timing among repeats, this test includes switches and missing returns. The exposure is any other-role start in the first three seconds after the anchor ends, regardless of type agreement ([#257](https://github.com/DenisSergeevitch/whales2human/pull/257)) or brevity ([#302](https://github.com/DenisSergeevitch/whales2human/pull/302)). Both arms require no wearer start by second three. The first marked wearer start in (3, 10] seconds determines the outcome.

| 2015 date | Strata | No other start | Prompt | Difference, pp | Rotated, pp |
|---|---:|---:|---:|---:|---:|
| March 2 | 5 | 5/7 | 8/11 | −4.29 | −14.29 |
| March 19 | 2 | 2/2 | 3/3 | 0 | 0 |
| March 26 | 3 | 3/3 | 3/3 | 0 | 0 |
| March 31 | 2 | 1/2 | 2/2 | −50 | +50 |

Differences weight strata equally within each date, then dates equally. The observed −13.57 percentage points missed the +5 target and trailed +8.93 after rotating exposure labels left by half the rows (rounded down) within each stratum. This preserves arm counts but can leave individual labels unchanged. Omitting each date in table order gives −16.67, −18.10, −18.10 and −1.43 points. No 2014 date contributed both arms within a stratum. Windows share calls, so row-level uncertainty would overstate precision.

The largest contrast rests on two anchors in sw090a001_587. After S01 row 2007 there was no other prompt mark and no marked return by ten seconds. After row 2003 there was a prompt mark and row 2005 repeated. The other no-prompt misses were 460 and 701. Prompt misses were 842 and 919 without return and 951 switching at 955. Rows include the header.

## Replay and check

From the repository root with Python 3.11+ and NumPy, place Sharma et al.'s [S01](../SOURCES.md#s01-dominica-dialogues) under `../inputs/S01/sperm-whale-dialogues.csv` and Assayag et al.'s [S19A](../SOURCES.md#s19a-retagged-deployment) under `../inputs/Assayag/roles.csv`. Both reuse Dominica Sperm Whale Project observations. [masked.py](masked.py) checks the ledger hashes, role agreement, disputed credits and alternative tag views.

```sh
../inputs/env/bin/python -IB experiments/silent_repeat.py ../inputs
```

[Code](silent_repeat.py) prints each matched day, REC, type, count, prior wearer and other counts capped at two, prompt flag, outcome and S01 locators. Of 13,973 clicks in 2,491 codas across 103 recordings, 966 codas were wearer anchors. Sequential exclusions were 296 lacking flanking marks, 94 failing quality checks, 343 overlapping or within 2 ms of another train, 53 early returns and zero untyped returns. Of 180 remaining anchors, 108 without and 39 with a prompt mark lacked a comparator.

Codex independently revisited the 33 printed anchor rows for @alitsvin. Using S01 TsTo plus Duration instead of reconstructed intervals, scanning the same REC for subsequent starts and directly joining S19A by tag, onset and first two gaps within 1 ms recovered the same repeat, switch and missing counts (11/0/3 and 16/1/2). This checks scoring conditional on selection.

Flanking marks and quality checks use later annotations. These are retrospective frequencies. Uneven annotation or changing activity within a recording could explain them. Local roles and the overlap guard cannot verify direct paths, exclude echoes or establish arrival at another animal. An empty interval establishes neither silence nor lack of a reply. Seek continuous recordings of independently localized pairs with enough comparable windows on new dates before retesting.
