# A causal level split found more May openings but lost on Remote

**Reject the [frozen prediction](plan.md).** Level locked 76 of 172
openings in time on May 23 versus one for the pause rule, but emitted
19 more unmatched pairs. On Remote it locked 13 of 217 versus 26.
Neither result supports a reliable advantage at the same false-alarm
budget. Gap itself exceeded the budget on Remote, so these data also
do not establish that Gap wins at a matched operating point.

27 December 2026, @antonakulov with OpenAI Codex. Plan commit
`17cf48c89bc5e3f43faae2a3732329ed8534e4b6`. No changes to the scoring
rules or retuning. This is a method test on previously examined recordings.
It leaves HEAR at 3/4. No inference about source identity, animal hearing
or communication. The [post-hoc clipping check](#post-hoc-sensitivity-to-known-faults)
removes half the timely Level hits on May 23.

## What was available at the decision

Both methods saw identical 20 ms PCM frames, selected at most one peak
per frame and committed once at the second peak of each track. Gap kept
one track across gaps up to 550 ms. Level allowed simultaneous tracks
based on the ratio of successive peak heights. Neither knew where to
listen. A hit requires both peaks within 2 ms of marks one and two of a
single unused row, with delivery strictly before mark three. This tests
the [start guide's](../../theories/current/start-detection-guide.md)
assignment and timing questions together. See the [plan](plan.md) for
differences from #1602, #2640, #3292 and #3306.

Only May 20 set the budget, 164 unmatched pairs in 2,641.657633 seconds
or **223.496 per hour** before display rounding. The [full calibration
grid](grid.csv) selected strength 16 for Gap, ratio 4 and strength 128
for Level. These gates restrict announcements, not which peaks enter
the tracks. The cap was common, actual rates were free to differ.
The separate no-increase requirement compares Level with Gap directly.
This high cap is an empirical benchmark, not a deployment target.

| Panel | Files | Seconds | Rows | Rule | Emitted | Timely | Unmatched | Per hour | Abstained |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| May 20, fit | 18 | 2641.658 | 586 | Gap | 175 | 11 | 164 | 223.50 | 575 |
| May 20, fit | 18 | 2641.658 | 586 | Level | 389 | 231 | 158 | 215.32 | 355 |
| May 23 | 9 | 1084.166 | 172 | Gap | 32 | 1 | 31 | 102.94 | 171 |
| May 23 | 9 | 1084.166 | 172 | Level | 126 | 76 | 50 | 166.03 | 96 |
| Remote | 9 | 700.000 | 217 | Gap | 74 | 26 | 48 | 246.86 | 191 |
| Remote | 9 | 700.000 | 217 | Level | 21 | 13 | 8 | 41.14 | 204 |

Zero numeric rows failed eligibility on scored files. Zero matched pairs
were late at the chosen settings. Timely hits shared by both / Gap only /
Level only were 6/5/225 in development, 1/0/75 on May 23 and 4/22/9 on
Remote. The gain was +43.60 percentage points on May 23 and −5.99 on
Remote. Even ignoring the direct false-alarm comparison, Remote fails
the required gain. Rates use whole clips, including their unmarked and
partial-frame tails. An unmatched emission means no eligible worksheet
match. Incomplete annotation can inflate that count.

## Related tests on starts and grouping

These recordings have already informed detector design.
[#3276](https://github.com/DenisSergeevitch/whales2human/pull/3276)
compared a rhythm tracker with a gap rule and examined separation by level.
[#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292)
split long groups by spectrum, initially with supplied marks.
[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306)
detected whole rows from continuous audio. Its [May veto](../id-masterpeak-strictmay.md)
already cut exact Level rows on May 23 from 54 to 14 under a different
clipping rule. [#3479](https://github.com/DenisSergeevitch/whales2human/pull/3479)
checked overlap with a second tag. Here an irreversible two-peak decision
must arrive before click three, without any supplied marks or row boundaries.

[#3708](https://github.com/DenisSergeevitch/whales2human/pull/3708)
and [#3755](https://github.com/DenisSergeevitch/whales2human/pull/3755)
compare recognition or warnings with another start.
[#3723](https://github.com/DenisSergeevitch/whales2human/pull/3723)
perturbs timing in a phase forecast.
[#3704](https://github.com/DenisSergeevitch/whales2human/pull/3704)
examines losses under perfect grouping, and
[#3832](https://github.com/DenisSergeevitch/whales2human/pull/3832)
searches for weak continuations on Remote. Our endpoint is a detector
decision against a worksheet deadline, with no behavioral forecast.

## Where openings were lost

Quiet and dense describe **other worksheet marks** near the target,
not ambient noise. In each column with two counts the order is Gap / Level.
Abstentions include rows where the stream proposed a different opening.

| Panel | Quiet rows | Quiet hits | Quiet abstentions | Dense rows | Dense hits | Dense abstentions |
|---|---:|---:|---:|---:|---:|---:|
| May 20 | 330 | 10 / 177 | 320 / 153 | 256 | 1 / 54 | 255 / 202 |
| May 23 | 120 | 1 / 59 | 119 / 61 | 52 | 0 / 17 | 52 / 35 |
| Remote | 90 | 20 / 7 | 70 / 83 | 127 | 6 / 6 | 121 / 121 |

| Panel | Peaks | Missing one or both, each arm | Both present but no match | Hindsight changes, all emitted | Hindsight changes, timely hits |
|---|---:|---:|---:|---:|---:|
| May 20 | 24844 | 117 | 458 / 238 | 92 / 105 | 6 / 51 |
| May 23 | 10824 | 29 | 142 / 67 | 16 / 32 | 0 / 17 |
| Remote | 3202 | 37 | 154 / 167 | 33 / 4 | 6 / 0 |

The hindsight calculation allows a later, closer level match up to 550 ms
after peak one. It would replace 17 correct May 23 Level assignments.
Actual emissions never changed. Both-present misses include grouping,
minimum spacing and strength rejections. The very different gates and
the sensitivity of a single pause track to intervening peaks mean the
contrast cannot isolate a biological level cue. For example, on
sw143a_Coda_1 sheet row 4 only Level hit, row 9 lacked a necessary peak.
On CETI23-239 row 5 both peaks existed and only Gap hit. Worksheet
numbers are one-based.

## Concentration of the Remote result

Both complete March 13-linked groups were excluded before scoring,
nine files out of the 18 in the prior odd groups. No outcomes were used
from the other 15 Remote files. Omission gain is Level minus Gap timely
recall in percentage points **on the remainder**, with no refitting.

| CETI23 suffix | Documented March day | Rows | Hits Gap / Level | Unmatched Gap / Level | Omission gain |
|---|---|---:|---:|---:|---:|
| 037, 038 | unknown | 124 | 13 / 13 | 30 / 7 | −13.98 |
| 086 | 2 | 7 | 0 / 0 | 3 / 0 | −6.19 |
| 104 | 3 | 8 | 1 / 0 | 1 / 0 | −5.74 |
| 116 | 4 | 8 | 0 / 0 | 0 / 1 | −6.22 |
| 157 | 7 | 18 | 2 / 0 | 1 / 0 | −5.53 |
| 181, 184 | unknown, 10 | 20 | 2 / 0 | 8 / 0 | −5.58 |
| 239 | unknown | 32 | 8 / 0 | 5 / 0 | −2.70 |

All 13 Level hits came from 037 and 038. Without those two files the
score was 0/93 against 13/93. This range is an influence diagnostic.
The seven groups may share days, and May 23 is one date. A row-level
confidence interval would overstate independence. Next test a new frozen
rule on untouched continuous dates with independent onset, overlap and
background coverage labels, including an independently verified caller
before making any source claim.

## Post-hoc diagnostics

These checks followed review. The frozen scores above retain all listed
rows and the original gates.

**Duplicate rows.** CETI23-037.xls has 42 distinct rows among 80.
Four occur once and 38 occur twice. Of the 127 Remote rows marked dense,
46 (23 pairs) qualified solely because their exact copy counted as another
row. Keeping the first occurrence of each complete numeric sequence within
each file, then recomputing density and matching, gives 66 dense rows among
179. Dense hits change from six each to two for Level and four for Gap.
Overall hits remain **13/179 for Level versus 26/179 for Gap**, with eight
and 48 unmatched emissions respectively. The verdict holds.

**Why Gap found one May 23 opening.** After the strength floor of 12 and
10 ms suppression, May 23 had 9.98 accepted peaks/s versus 4.57 on Remote.
Of 172 May 23 rows, 29 lacked an opening peak. In 130 of the remaining
143, a preceding peak within 550 ms kept Gap's single track active at
click one. In 12 more, an intervening peak took the second slot. Only
one correct opening survived grouping, even before the strength gate.

**Why Level lost Remote hits.** For each of marks one and two with an
accepted peak within 2 ms, count its frame-normalized strength once per
listed mark. The median was 408.8 on May 20 (1,040 matches), 474.2 on
May 23 (310) and 60.5 on Remote (388). Both peaks must clear 128.
With the same ratio of four and spacing rule, score timely proposals
before that gate (Q = 12). Median weaker-peak strength was 237.4, 216.6
and 75.0 respectively. The frozen gate retained 231/310, 76/110 and
only 13/52 of those correct proposals. It also reduced unmatched Remote
pairs from 177 to eight. This measures transfer of the gate across these
recordings. It cannot identify the physical cause of the strength shift.

## Post-hoc sensitivity to known faults

**Half the May 23 Level hits involved saturation.** Removing those
announcements cuts recall from 76/172 (44.2%) to 38/172 (22.1%).
Level still has more unmatched announcements than Gap, 41 versus 29.
On Remote the loss persists after deduplication, 13/179 (7.3%) versus
26/179 (14.5%). Removing **all** of sw143a leaves no May test rows.
The Remote result alone violates the planned requirement to improve on
both panels. There is then no estimate for an independent May date.

This exploratory check follows the [fault register](../../tools/known-faults.csv)
at `1333fcd668`. It leaves the plan, original scores, May 20 calibration
and cap unchanged. Every comparison below uses Gap 16 and Level 4, 128.
We apply the [#748 peak screen](../caller_audio.py) to our detected
difference peaks, regardless of role. Flag a peak if at least two raw
samples have absolute amplitude ≥0.999 within ±0.5 ms (30 samples on
either side, inclusive, bounded by the file). Either peak flags a pair.
We found 255/24,844 flagged peaks on May 20 and 224/10,824 on May 23.
This is a local saturation indicator. An affected pair may still be real.

Each row starts from the original replay. **Veto** discards flagged
announcements after tracking. **Regroup** instead removes flagged
accepted peaks before rebuilding each arm from scratch, keeping the
original frame winners and 10 ms suppression decisions. Both rescore
against all rows over the same duration. They cannot restore a weaker
peak displaced by clipping. These offline checks make no timing claim.

| Date and check | Gap timely | Level timely | Unmatched Gap / Level | Unmatched per hour Gap / Level |
|---|---:|---:|---:|---:|
| May 20 original | 11/586 | 231/586 | 164 / 158 | 223.50 / 215.32 |
| May 20 veto | 11/586 | 194/586 | 161 / 144 | 219.41 / 196.24 |
| May 20 regroup | 11/586 | 194/586 | 163 / 165 | 222.13 / 224.86 |
| May 23 original | 1/172 | 76/172 | 31 / 50 | 102.94 / 166.03 |
| May 23 veto | 1/172 | 38/172 | 29 / 41 | 96.30 / 136.14 |
| May 23 regroup | 1/172 | 38/172 | 35 / 62 | 116.22 / 205.87 |

On May 20 the veto removed 37 Level hits and 14 unmatched pairs.
On May 23 it removed 38 hits and nine unmatched pairs. Gap kept all its hits and lost
three unmatched pairs on May 20 and two on May 23. Neither check
produced late matches. Regrouping raises the May 20 Level count from
158 to **165**, one above the original cap of 164. The chosen setting
would miss that cap under this intervention. We did not select another
setting. Neither check estimates what the microphone would have captured
without overload.

**Which opportunities remain?** To exclude rows equally for both arms,
even for misses, inspect each of the first two worksheet marks. Drop a
row if either has at least two such samples within ±2.5 ms (the 2 ms
matching tolerance plus 0.5 ms, inclusive with 1e-12 s slack). This
conservative screen can also exclude unrelated nearby peaks. Count the
original hits on retained rows, with no reassignment. It leaves 507/586
rows on May 20 and 108/172 on May 23. Level versus Gap gives **194/507
(38.3%) versus 11/507 (2.2%)** and **38/108 (35.2%) versus 1/108
(0.9%)**. There is no row denominator for unmatched emissions.

**Whole files.** Separately discard any clip containing two such samples
at most 1 ms apart anywhere, even away from a listed opening. Only
sw140b clips 13, 14 and 33 remain on May 20 (204.254 s, Level 21/52
versus Gap 1/52, six versus 12 unmatched). Eight of nine sw143a clips
drop out. Only `sw143a_Coda_9` remains (162.431 s, **2/5 versus 0/5**,
five versus three unmatched, 110.82 versus 66.49 per hour). Five rows
on the same tag give little evidence about a new recording. The 38
flagged hits span seven files.

**Other register entries.** The [duplicate check](#post-hoc-diagnostics)
rematches first occurrences within each Remote sheet. CETI23-225 was
already outside the scored groups and no clocks are joined. The May
reader skips the IPI and Focal columns, including the eight sheets with
empty roles. [Missing codas](../../theories/current/missing-codas.md)
can turn genuine emissions into unmatched ones. Estimated omissions
of 13% and 2% on the two dates concern a different, four-to-ten-click
sample. They cannot identify which alerts here were real. We make no
silence, source or equal-coverage assumption.

## Timing and independent verification

The delivery clock includes a full 20 ms computation slot after frame
closure. Peak detector CPU time for both arms together was at most
0.536083 ms per frame in the original run. This measures processing of decoded
PCM on a dedicated-thread clock. Device buffering, decoding and OS
scheduling were outside the test.

All 975 suffix replacements passed for both arms (586, 172, 217).
At 965 deadlines at least one stream already held an emission. At the
other ten both prefixes were empty. The audit replaces the full suffix
starting at the first sample at or after click three, replays from zero
through the boundary and checks byte equality of all earlier scheduled
events. It tests this implementation and these deadlines only.

[Independent recount](recount.py) reads the original files itself, uses
blockwise differences, predecessor links and separate row matching.
It reproduced all 60 grid lines, both settings, every file count and
all 975 pairs of row outcomes byte for byte. It does not benchmark CPU
or implement the mutation test. Those belong to the [live replay](stream.py).
The recount checks reproducibility on the same observations.

## Reproduce

Use Python 3.13.15, NumPy 2.5.5, SoundFile 0.14.0 (libsndfile 1.2.2)
and xlrd 2.0.2. From the repository root, set MAY to the directory
containing 27 FLAC/XLS pairs and REMOTE to the directory with all 33
WAV/XLS pairs. OUT must be an existing private directory outside git.
Both programs check all 120 SHA-256 digests in the three manifests
linked in the plan. Keep the optional case lists private.

```sh
set -e
D=experiments/s04-s62r-causal-first-click
python3 -I -B tools/known_faults.py "$D/"
python3 -I -B "$D/stream.py" "$MAY" "$REMOTE" --workers 5 --cases "$OUT/live.csv" --faults "$OUT/live.json" > "$OUT/live.txt"
python3 -I -B "$D/recount.py" "$MAY" "$REMOTE" --cases "$OUT/check.csv" --faults "$OUT/check.json" > "$OUT/check.txt"
cmp "$OUT/live.txt" "$OUT/check.txt"
cmp "$OUT/live.csv" "$OUT/check.csv"
cmp "$OUT/live.json" "$OUT/check.json"
python3 -I -B "$D/summary.py" --faults "$OUT/live.json" < "$OUT/live.txt"
```

Expect seven fault warnings, silent comparisons, mutation counts 975 and 965 on standard
error, Level rejected twice, Gap over budget on Remote only. CPU timing
varies by host. The programs make no manual case selections.
The optional `--faults` reports agree byte for byte on all 36 files,
including Remote rematching. Recount uses raw sample slices and separate
predecessor links. Omit this flag on all three commands and skip the JSON
comparison to reproduce just the original output.

[S04](../../SOURCES.md#s04-may-recordings) is the May 2018 release by
Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee
Diamant (2025), with DSWP and Project CETI. [S62R](../../SOURCES.md#s62r-remote-codas)
credits Project CETI, DSWP and the University of Haifa annotation team,
shared through Gubnitsky and Diamant. Article terms do not establish a
separate data license. Only derived aggregate counts are included.
