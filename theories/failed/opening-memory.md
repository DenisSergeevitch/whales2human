# T-684 · Which of two lengths comes back?

**Repeating the latest length won.** Across 61 annotated returns, using
another voice's opening cost 1.475 clicks of mean absolute error versus
1.361 for repetition. This retires one rule for [shared rhythm](../current/shared-rhythm.md).
Unlike [latest gap](latest-gap.md), the target is how many clicks B makes.

[Plan](../../experiments/opening-memory-plan.md) at bf2146ce. At A's second
click we chose between B's two most recent different lengths by which
opening interval was nearer A's. B immediately preceded A. We scored
only immediate B returns starting 0.1 to 5 seconds after that click.
Both B starts had to fall within 30 seconds before A and finish before A.
No fitted parameters. The exact recording and two prior calls provide local
context. A shared bout rhythm could explain a match.

## Reproduce

Use the [S01 download](../../experiments/README.md#start-with-one-file)
from Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project
([credits, pinned revision and terms](../../SOURCES.md#s01-dominica-dialogues)).
No data redistributed. With D set there, run

```sh
python3 -I experiments/opening_memory.py "$D/S01/sperm-whale-dialogues.csv"
```

[Script](../../experiments/opening_memory.py) checks the hash and prints every
case as tag, four CSV lines (header 1, older B, latest B, A, returning B),
then older, latest, forecast and actual counts. No manual decisions.
Lines 3136–3139 predict ten when nine repeats. Lines 3130–3133 correctly
recover nine instead of eight. Switching changed 33 predictions, helping
15 and hurting 16 with two equal losses. Codex also rescored the printed
locators separately in PowerShell against the CSV and recovered 90 vs 83.
The script checks each choice again using the midpoint inequality.

| Development date | Tag | Returns | Cue error sum | Repeat | Average of two | Rotated cue |
|---|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 106a | 7 | 9 | 9 | 7.5 | 7 |
| 2014-04-24 | 114b | 0 | – | – | – | – |
| 2014-04-29 | 119a | 1 | 0 | 0 | 1 | 0 |
| 2015-03-02 | 061b | 42 | 71 | 67 | 73 | 67 |
| 2015-03-19 | 078a | 4 | 4 | 1 | 3.5 | 4 |
| 2015-03-26 | 085a | 3 | 1 | 1 | 2 | 2 |
| 2015-03-31 | 090a | 4 | 5 | 5 | 5 | 5 |
| Total | | 61 | 90 | 83 | 92 | 85 |

Rotating openings one scored case within date in REC/time order preserves
their distribution but can cross bouts and leaves the singleton unchanged.
It is a placebo only. Omitting each scoring date gives excess error of
0.070–0.158 clicks per return (3/19 without March 2). Cases share calls.
Six dates cannot support a precise population estimate.

Of 2,491 entries in 103 REC groups on one tag per development date,
953 lacked a switch, 161 lacked history, six lacked a needed interval,
594 had unfinished B history and 637 repeated a length. Eight had no
next entry, 25 started too early, 12 too late and 34 had another role
next. No tied-start exclusions. The initial interval assertion stopped
before scoring. Single clicks now stay in sequence and cannot supply gaps.
Spent dates were excluded.

**Post hoc check.** Requiring the return to start over 100 ms after A's
annotated end saved six clicks across 48 cases (five saved on March 2).
The other 13 cost 13. This reversal conditions on future duration and
return time. It cannot rescue the second-click forecast.

Roles come from annotations within REC. The timing margin exceeds CSV
rounding but cannot exclude echoes, competing clicks, propagation delay
or preparation already underway. Partial annotations cannot establish
silence, identity, exposure or movement. On fresh paired tags, independently
localize both voices and test a forecast issued at a detectable call end
against repetition with both animals' prior movement and pace recorded.

## Follow-up · Can we tell when the call has ended?

**Inconclusive on separate recordings.** Neither of two apparent returns
survived the two-tag checks. The original advantage depended on the day
and the waiting time. The primary failure above stands.

[Plan](../../experiments/opening-end-plan.md) frozen at 26ef1648.
From click two onward reset a 400 ms timer with each A mark, cancel on
competing marks and issue once. Count an immediate focal B return starting
100 ms to 5 s after issue. The cue still selects one of B's previous two
lengths. This simulates a decision on assigned marks. Roles and boundaries
come from retrospective annotations. An unmarked interval does not establish
silence. We did not identify calls automatically in continuous sound.

### Separate paired deployments

We checked 898 annotated calls (5,127 marks, 68 segments or clips including
duplicate views). Dates are disjoint from the original sample, but used in
other studies here. Counts of links below are unique two-way matches with
equal counts and all gaps within 2 ms. Reciprocal means exactly one tag
claims its wearer. Require all four calls to link in order within one
opposite segment, with offsets spanning at most 100 ms. Matching uses later
data only to check attribution, never to choose a forecast.

| Date | Tags a/b | Rows | Links | Reciprocal | Timers issued | Apparent returns | Verified |
|---|---|---:|---:|---:|---:|---:|---:|
| 2015-04-01 | 091 | 249 | 40 | 35 | 0 | 0 | 0 |
| 2015-04-10 | 100 | 220 | 2 | 1 | 1 | 1 | 0 |
| 2016-05-12 | 133 | 210 | 9 | 9 | 0 | 0 | 0 |
| 2016-05-13 | 134 | 42 | 0 | 0 | 0 | 0 | 0 |
| 2018-05-20 | 140 | 177 | 22 | 11 | 3 | 1 | 0 |

714 rows lacked the focal-to-nonfocal transition, 22 lacked history,
153 had overlap or equal lengths and five had competing marks. Of four
timers one fired prematurely, one next start was outside the window and
one failed the unique focal return rule. No missing next entry at 400 ms.
The two apparent returns were both on b, leaving the planned a-only
diagnostic empty. Even relaxing verification, neither changed the prediction.

* [S01](../../SOURCES.md#s01-dominica-dialogues) sw100b003 lines 3113–3116.
  Five predicted by both rules and five observed. No counterpart for
  any of the four rows. No waveform check on these partial annotations.
* [S04](../../SOURCES.md#s04-may-recordings) sw140b clip 21 rows 13–16.
  Both predict five and miss the four-click return. Clip 16 on sw140a
  rows 17–20 matches with only 1.17 ms spread in clock offsets. Both
  tags claim **both history calls**, despite reciprocal credits on the
  cue and return. Timing cannot settle this [source problem](../current/pair-range.md).
  The [raw audio audit](opening-voice.md) found three possible histories
  with identical agreement on the 11 single credits. Both disputed
  calls remain unassigned.
  The strongest first difference 10–400 ms after the last cue mark
  was 397.25 times the baseline at +12.92 ms. This could be a reflection
  or another pulse. All three May timers exceeded the 12-fold veto
  threshold relative to median 10 ms block peaks in the preceding second
  before A. The five cue marks themselves had peaks over 1,800 times
  baseline within 1 ms. Waiving the veto cannot repair the history.

At 200 ms both cases remain and sw134a001_10 rows 3804–3807 enter
(five predicted by both, five observed, no link). Both S01 timers then
fire before A finishes. At 600 ms the same two primary returns remain.
No paired score, rotation or date interval is estimable at any setting.
Zero verified returns is a coverage failure, not zero prediction error.
We need continuous synchronized recordings with independent caller
localization, motion history and at least 20 eligible returns on three
new dates before judging the cue.

### Replaying the reversal

After the empty audit we recorded a [diagnostic](../../experiments/opening-end-plan.md#diagnostic-after-paired-audit)
at d0df8eb8. Keep the original 61 returns and second-click horizon.
Require at least 100 ms from first timeout to B. Errors are absolute
click sums. Early counts timeouts followed by another annotated A click.

| Wait | Cases | Early | Cue vs repeat | Without March 2, cases | Cue vs repeat |
|---|---:|---:|---:|---:|---:|
| 400 ms | 40 | 5 | 56 vs 57 | 13 | 12 vs 10 |
| 200 ms | 50 | 36 | 65 vs 64 | 15 | 13 vs 12 |
| 600 ms | 37 | 0 | 54 vs 57 | 11 | 10 vs 10 |

At 400 ms the gain was 0.025 clicks per forecast, below 0.1. Premature
timeouts on S01 cue lines 381, 1029 and 1134 saved three clicks together,
offset by three lost on 1401 and 2230. A separate PowerShell recount
summing intervals through the first gap over 400 ms reproduced 40, 56,
57 and five early. This sensitivity check cannot confirm the selected
48-case reversal.

### Reproduce the follow-up

Use the S01 file above and Gubnitsky, Mevorach, Gero, Gruber and Diamant's
[S04 sheets and audio](../../SOURCES.md#s04-may-recordings) from the linked
folders. Place the 14 originals listed in [the hash manifest](../../experiments/sensor-shape.sha256)
directly in D/S04. No redistribution or manual relabeling. In a Python
3.14 virtual environment run

```sh
python3 -m pip install numpy==2.5.5 xlrd==2.0.2 soundfile==0.14.0
python3 -I experiments/opening_end.py "$D/S01/sperm-whale-dialogues.csv" "$D/S04"
python3 -I experiments/opening_end_check.py "$D/S01/sperm-whale-dialogues.csv" "$D/S04"
python3 -I experiments/opening_end_replay.py "$D/S01/sperm-whale-dialogues.csv"
```

The check shares input parsing, works backward from returns and compares
successive offset changes directly. It recovers both listed cases and
their opposite-tag credits. The last command prints each retained cue line,
tag, two errors and premature flag before the timer summaries.
