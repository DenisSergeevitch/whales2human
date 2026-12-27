# T-1326 and T-474 · Which records support the follow-up?

2026-12-25 · @gulldan with Codex · Exploratory correction to published checks. All outcomes have been seen.
The closest result is [T-2403](../off-whale-audit/README.md), on exactly the [T-1326 dates](plan.md)
and [T-474 bouts](../chorus-dive-plan.md) reused here. If the whole-record discrepancy follows
the inclusion of sw15_061c on 2015-03-02 while the loss of follow-up occurs within a fixed set of tags,
those are two distinct changes. Count all views of a date together, including the shared Dominica
dates 2014-04-29, 2015-03-02, 03-19, 03-31 and 04-01. No split, new evidence of identity or test of hearing.

## Checks fixed before this replay

1. Reproduce the [comment on #1326](https://github.com/DenisSergeevitch/whales2human/pull/1326#issuecomment-8013037339).
   Keep S429C and the post-score rules of [after_score.py at b0a770703](https://github.com/DenisSergeevitch/whales2human/blob/b0a770703/experiments/companion-wait/after_score.py)
   fixed. Compare the 23 [pinned files](pressure.sha256) of S06 with all 27 in [the manifest](../inputs.sha256),
   crossing both with whole records and the exact [T-2403 sample limits](../off-whale-audit/inside.py).
   Only 10 and 11 tags respectively have click lists here. Trim pressure only. The clicks remain as listed,
   including any after release. This is a sensitivity check, not a guarantee of attachment.
   Start each run at seed 4 and retain the order of the 20,000 turns and shifts. Compare filled stays
   with no companion classified as clicking, nearest surfacing strictly under three minutes away versus the rest.
   Report stays, clear cues, pairs and both two-sided tails before rounding. Both must be at most .05.
   The published .050/.034, the audit's .038/.032 before and .069/.034 after trimming are known.
2. Apply the [reviewed rule](https://github.com/DenisSergeevitch/whales2human/pull/1326#discussion_r5019804332)
   to timing alike only. Pair two stays of one whale if the signed gaps to the nearest companion
   surfacing differ by less than five minutes and both are negative or both nonnegative (zero means
   simultaneous). Enforce this on actual stays, both nulls, date subsets and the minutes grid.
   Keep the planned hunt-duration match unchanged. Check 28 observed click-list pairs and the maintainer's
   roughly .86/.81 against the archived .859/.793. Report any difference in other rows.
3. Run the [T-474 script](../chorus_dive.py) on S19A and the same full S06 folder with and without those
   limits. Check the two lost observations against the last coda end plus 900 seconds and the within-tag
   tail against [T-2646](../all-repairs/studies.csv). Expect 6/15 versus 19/70 to become 6/14 versus 19/69.
   Retain the planned minimum of 20 all-1+1+3 bouts. The recorder need not be the caller.

The original tests of longer stays and more frequent dives, clocks, scoring and alternatives are in the
linked plans. Shared dive schedules and incomplete records remain rivals. No discovery or progress change
is proposed. A disagreement will be reported alongside the original numbers.

## Inherited rules in full

Added 2026-12-25 after the replay in response to [review](https://github.com/DenisSergeevitch/whales2human/pull/2894#discussion_r5053951501).
This spells out the inherited selections. No rule, observation or score changed.

### Depth records and release limits

Use pressure `p` as depth in m and file time from zero, sample i at i/fs seconds. The 27 S06
records and hashes are in [inputs.sha256](../inputs.sha256). The smaller set omits 061a,
061c, 090c and 115a. In the whole-record run use all samples, subject to the earlier T-474
limits below. In the trimmed run take indices 0 through N−1. These are the N values from
[T-2403](../off-whale-audit/inside.py), grouped by the year in the file name. All have 10 Hz
except 133b and 134a at 12.5 Hz. No resampling. Leave 061a and 078b whole.

| Year | Tag suffix and samples retained |
| --- | --- |
| 2014 | 106a 305980, 106b 321170, 114a 279880, 114b 233390, 119a 333630, 119b 315720 |
| 2015 | 061b 267380, 061c 217430, 078a 355380, 078c 361430, 085a 341530, 090a 368510, 090b 324230, 090c 301240, 091a 315040, 091b 295000, 097a 230600, 100a 205100, 100b 339170 |
| 2016 | 103a 221180, 115a 167760, 115b 32200, 133a 222220, 133b 203250, 134a 168875 |

### Which stays and cues enter T-1326?

Read the [original definitions](plan.md#exact-definitions) in this order. Add the following
seconds to local tag time. The order shown is also the draw order. No 2003 date in these scores.

| Date key | Tags and offsets in seconds |
| --- | --- |
| sw02_254 | a 40164, b 37731, c 38055 |
| pm10_222 | a 44400, b 45360 |
| pm10_228 | a 36960, b 43560 |
| sw14_119 | a 0, b 1870.17 |
| sw15_061 | b 0, c 3833.84 |
| sw15_078 | a 0, b 1224.22, c 2466.84, d 3053.39 |
| sw15_090 | a 0, b 1449.72 |
| sw15_091 | a 0, b 2011.47 |
| sw18_140 | a 0, b 2093.46 |
| sw21_215 | a 0, b 13570.05 |

1. In S429C keep listed clicks at depth ≥20 m, last retained row per tag and time, sorted by time.
   For hunting runs use only clicks with both neighbouring gaps >0.2 s (missing neighbour counts as 9 s).
   Keep trains of ≥10 such clicks with gaps ≤5 s. Join successive retained trains when the gap from
   last to first is <300 s. Require ≥600 s from first to last and median depth ≥200 m over usual
   clicks between those endpoints. Estimate each surfacing by the last click plus depth/1.4,
   and departure by the first click minus depth/1.4, in seconds. Count a stay between consecutive hunts
   when the click gap is <3600 s. In 2002 require the ending hunt's last click at or after 15:20 local.
2. For the filled run **replace** the whole stay list and surfacing times on 119a,b, 061b,
   078a,b,c, 090a,b and 091a,b, plus 061c only in the large set. Other tags keep the click estimates.
   In [recorded](after_score.py) a deep dive is a maximal consecutive run of p >200 m for ≥600 × fs
   samples. Between the end (exclusive) of one and the start of the next, take every sample <5 m.
   If any, the first is surfacing, the last departure. Duration is their index difference divided
   by 60 × fs minutes. Require both deep dives to count the stay. No one-hour limit here. Also use
   the first such sample after the last deep dive as a companion surfacing even without another dive.
   Before the first deep dive only departure is available.
3. At each surfacing w, read every other tag on its date at t = w + wearer offset − companion
   offset + shift, in seconds. Start with all retained clicks in twelve consecutive 10 s bins
   in [t−120,t), including each left edge. At least nine occupied bins gives 1. Zero occupied
   bins gives 0 only if the previous click and first click at or after t exist and are <3600 s apart.
   Otherwise the state is unclear. Only for unclear states on a pressure tag, require t ≥60
   and t × fs strictly below the last index with p >200. At k = floor(t × fs) assign 1 if p[k] >200
   and p[k−60 × fs] − p[k] <30, or 0 if p[k] <20. Otherwise abstain for that companion. This
   [pressure rule](after_score.py) is a proxy for activity. It does not verify a sound.
4. The cue is the mean of the known states, missing if none. In the pressure-only column use
   empty click lists, tags with a pressure companion and the same pressure fallback. For the gap,
   use the nearest surfacing among **all** companions on that date, regardless of state. Subtract t
   from its local time and divide by 60. Resolve ties by tag order above, then earlier time.
   For the three-minute row keep only cue zero. Compare absolute gaps <3 with gaps ≥3. Do not
   impose the same-side restriction on this row. The timing-alike row instead compares unequal
   cues with the signed restriction in check 2. Each pair is within one tag.
5. Count a longer stay for the higher cue (or nearer category) as 1 and a tie as ½. Divide
   both wins and pairs by that tag's number of eligible stays. Sum to W and N across tags.
   Report W/N and compare z = (W−N/2)√(12/N) with each null separately. Raw pair counts
   precede weighting. Omit draws with no pairs. Count absolute distances from the null median
   ≥ the observed distance minus 1e−9. Add one to count and number of finite draws before division.
   The [minutes grid](plan.md#exact-definitions) uses the same pair filter throughout.

For the random stream use NumPy default_rng(4) from the beginning of each invocation.
For a turn draw 20,000 integer offsets in [0,m) per nonempty tag with m stays before cue
selection, rotating durations forward and moving each surfacing by the cumulative duration
change of earlier stays. For shifts draw 20,000 signs from (−1,+1) then 20,000 uniform
magnitudes from 600 to 7200 s per tag, including empty tags in the preliminary checks only. Use one shift for both cue
and gap. The [preliminary checks](after_score.py) consume turns for waiting, then turns
and shifts for each of four click-list checks, in order. Use all stays, then stays <50 min, and the two
clock checks moving 078c clicks after 16346 s and 078d's offset by −20 then +20 s.
For these four checks turn only positive-duration stays and shift all tags. Next come the click-list, filled
and pressure-only reports, each drawing turns then shifts once for nonempty tags and reusing them for all rows.

### Which bouts enter the T-474 count?

Follow the [original plan](../chorus-dive-plan.md) and [scorer](../chorus_dive.py).
Use 106a, 114b, 119b, 061b, 078a, 085a, 090b, then the tag with most S19A rows per
remaining date (alphabetically first for ties), giving 091b, 097a, 100b, 103a, 115b,
133b, 134a. Order by start time TsTo within tag. Join successive starts ≤60 s apart,
keep ≥3 codas, label positive only if every stripped guy_coda_type is 1+1+3. Use the latest
TsTo + Duration as t. This retrospective endpoint does not require observable bout closure.

Also cap depth at 30 s before the original flags in file seconds, taking the earlier limit.
Flags are 061b 26830, 078a 35600, 085a 34260, 090b 32485, 106a 30655, 106b 32175,
114b 23390, 119a 33470 and 119b 31620. Set the first depth to the second and take the
median of the five samples ending at each index. Discard indices <4. Require finite depth at
floor(fs × t + 1e−9). Count a dive if a crossing from finite depth <20 to ≥20 m in (t,t+900]
reaches ≥300 m before returning above 20 m. A seen dive counts even if follow-up ends early.
Otherwise exclude if t+900 exceeds record length/fs or a crossing in the window is still
open at the end without reaching 300 m. Remaining bouts count as no dive.
Subtract the other bouts' dive fraction from the target fraction. Permute labels within tag
in the order above 9,999 times with NumPy default_rng(113). Add one to the number of differences
at least the observed value minus 1e−12, divide by 10,000.

## Replay and result

Use the [T-1326 setup](../README.md#waiting-for-a-companion), including its 23-file folder,
and the [S19A table](../../SOURCES.md#s19a-retagged-deployment) under its original name.
Keep just the specified files in each folder. Both scripts check the table digest.

```bash
set -euo pipefail
D="$HOME/whales2human-inputs"
P=(uv run --no-project --with numpy==2.5.5 --with scipy==1.18.1 python -B)
A=experiments/companion-wait
"${P[@]}" "$A/test_timing.py"
grep ' S06/' experiments/inputs.sha256 | (cd "$D" && shasum -a 256 -c -)
(cd "$D/S06-23" && shasum -a 256 -c -) < "$A/pressure.sha256"
for mode in whole trimmed; do
  prefix=()
  if [[ $mode = trimmed ]]; then prefix=(experiments/off-whale-audit/inside.py); fi
  for tags in S06-23 S06; do
    "${P[@]}" "${prefix[@]}" "$A/after_score.py" "$D/S429C/clall.txt" "$D/$tags"
  done
  "${P[@]}" "${prefix[@]}" experiments/chorus_dive.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06" --details
done
```

At three minutes the same **count** of 40 pairs from 11 tag deployments gives a weighted share
of .71 throughout. The middle share under turns moves from .53 to .56 after trimming.
The two p values below compare turns of each whale's own stays and shifts of its clock.

| Usable pressure tags | Record | Stays | Clear cue | Turns | Shifts |
| ---: | --- | ---: | ---: | ---: | ---: |
| 10 | whole | 175 | 132 | .04954752 | .03357518 |
| 11 | whole | 175 | 132 | .03784811 | .03202242 |
| 10 | trimmed | 174 | 131 | .08469577 | .03447586 |
| 11 | trimmed | 174 | 131 | .06889656 | .03407385 |

The ten-tag selection printed .050 after rounding. Adding pressure for sw15_061c reproduces
the other whole-record number in T-2403. Both trimmed selections fail the two-tail criterion.
The filled-in five-minute comparison also fails (.366 and .164 on 11 trimmed tags).
The T-2403 limits are estimates. No inference about silence follows from a gap in S429C.

The [archived output](https://github.com/DenisSergeevitch/whales2human/blob/b0a770703/experiments/companion-wait/after_score.txt)
allowed opposite sides. The [corrected output](after_score.txt) on the original files changes
only timing-alike rows, apart from extra precision for three minutes. Click lists retain
28 pairs, 21 on 2015-03-19. The two tails change from .859/.793 to .871/.789, close to the
maintainer's .86/.81. With ten pressure records filling gaps, 30 pairs give −0.4 minutes
(.888/.799) instead of 0.0 (.954/.826). With depth for both whales, the eight pairs are from
one tag. The 95% grid still reaches both limits, −15 to +15 minutes.

For [T-474](../../theories/current/chorus-dive.md) the original script lists nine release limits.
Seven apply to the 14 tags selected for the main count. Tags 106b and 119a enter only the
separate check using all tags. Applying T-2403 as well loses one bout outside the record and one with insufficient
follow-up. Of 89 bouts on 14 dates, 83 remain instead of 85. The difference rises from
+.1286 to +.1532, within-tag shuffle tail .1834 to .1757, matching T-2646. Only 14 bouts
have the target label, below the planned 20. Neither verdict changes.
