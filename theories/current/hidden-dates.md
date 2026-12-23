# Five location rules gain in May (160 calls) and lose in March (20 calls)

T-1022 · [#1022](https://github.com/DenisSergeevitch/whales2human/pull/1022) · @weals-theater with OpenAI Codex

[Plan](https://github.com/weals-theater/whales2human/commit/fed7ad36562091c6157e0fe1513223fd70e0e09c)
· [Replay](../../experiments/README.md#missing-marks-on-seven-dates)
· [Check](../../experiments/hidden_dates_check.py)

**The same five rules beat the longest pause on two May dates and
lost on five March dates when averaged within each panel.** Four
still won overall, but each lost that advantage when one date was
removed. The fifth lost outright. Given the correct gap, three of
five timing predictions also failed the mixed transfer. The other
six questions stay open. Both tasks assume one known omission.

## Finding the gap

Use [#1005](https://github.com/DenisSergeevitch/whales2human/pull/1005)'s
five open location rules. Take the first seven marked clicks, hide
each interior one in turn and insert a midpoint in each candidate gap.
Minimize the sum of absolute, sum of squared or maximum absolute
second differences in gap shares or their natural logs. Split credit
equally among ties. Average positions within each call, calls within
dates and dates equally. All five previously gained on three panels
but lost at mark six in two. No retuning.

Accuracy in percent, gains over longest in percentage points. Longest
scored 52.01% in May, 61.80% in March and 59.00% overall. Omit gives
the smallest mixed gain after deleting one date. Strict drops potential
competing marks. A nonpositive mixed mean fails. Both individual
panels are below the 30 calls on five dates required for a decision.

| Rule | Mixed | Gain | Omit | Lower | May gain | March gain | Strict gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| share abs | 64.24 | +5.23 | -1.15 | -13.71 | +31.25 | -5.17 | +5.24 |
| share max | 59.35 | +0.35 | -4.72 | -16.00 | +20.65 | -7.77 | +0.34 |
| log abs | 62.15 | +3.14 | -3.87 | -21.14 | +31.57 | -8.23 | +3.13 |
| log squared | 60.77 | +1.77 | -5.74 | -17.14 | +27.61 | -8.57 | +1.75 |
| log max | 55.24 | -3.77 | -12.27 | -24.00 | +26.25 | -15.77 | -3.78 |

A hidden second mark is particularly difficult. On sw140b_Coda_25
worksheet row 14 the longest gap finds it and both share rules miss.
An edge provides only one adjacent interval for comparison. The same
failure appeared in [#994](https://github.com/DenisSergeevitch/whales2human/pull/994)
on S05 and additional remote sheets. Mixed gains by hidden position
in points follow. Five edits to a call are dependent.

| Rule | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|
| share abs | -34.25 | +8.58 | +10.88 | +32.10 | +8.86 |
| share max | -25.81 | +1.79 | +8.53 | +22.56 | -5.33 |
| log abs | -38.94 | +3.68 | +18.84 | +34.34 | -2.21 |
| log squared | -46.27 | +1.03 | +15.98 | +31.79 | +6.31 |
| log max | -45.29 | -1.31 | +8.89 | +26.29 | -7.41 |

## Estimating the time when the correct gap is supplied

Keep the five open rules from
[#1008](https://github.com/DenisSergeevitch/whales2human/pull/1008)
and its two libraries. Remove all shared dates (2 and 4 February
2010), exact same-day six-gap copies and singleton dates. Use
[Dominica S01](../../SOURCES.md#s01-dominica-dialogues) with 931 calls
on 61 dates, [Pacific S02](../../SOURCES.md#s02-pacific-codas) with
6,485 on 206, and separately 2,214 on 93 S02 dates without GAL or
unknown locations. No exact training gap vector recurs in a test panel.

For each training date choose the nearest opening with the same mark
hidden by Euclidean distance on log duration of the merged interval
(gap), log durations of all five visible gaps (all) or log shares of
the five (shares). Break ties in file order. Predict the median fraction
of the merged interval elapsed before the hidden click. Compare with
half, the median of date medians at the same slot, and selecting the
previous answer within the training date with wraparound.

Mean absolute fractional error on seven dates. Compare separately with
each control, omitting one test date at a time with training fixed.
Last two columns are the worst omission gain and the smallest lower
gain across controls. Any mean loss fails the timing rule across
libraries. Both rules for mark five and the one for six fail. None
of the 15 transfers has positive lower gains against all controls.
On CETI23-086 row 7 mark two fell at fraction .677. S01 predicted .465
and the midpoint was closer.

| Mark and input | Train | Donor | Half | Prior | Rotate | Omit | Lower |
|---|---|---:|---:|---:|---:|---:|---:|
| 2 gap | S01 | 0.13139 | 0.13434 | 0.13720 | 0.13685 | +0.00175 | -0.00820 |
| 2 gap | S02 | 0.13181 | 0.13434 | 0.13472 | 0.13415 | +0.00113 | -0.00191 |
| 2 gap | noGAL | 0.13028 | 0.13434 | 0.13718 | 0.13720 | +0.00331 | -0.00099 |
| 4 shares | S01 | 0.16854 | 0.17101 | 0.17103 | 0.17058 | +0.00073 | -0.00319 |
| 4 shares | S02 | 0.16836 | 0.17101 | 0.17144 | 0.17102 | +0.00028 | -0.00273 |
| 4 shares | noGAL | 0.16811 | 0.17101 | 0.17255 | 0.17131 | -0.00009 | -0.00620 |
| 5 all | S01 | 0.14357 | 0.14178 | 0.14176 | 0.14183 | -0.00267 | -0.00901 |
| 5 all | S02 | 0.14188 | 0.14178 | 0.14177 | 0.14216 | -0.00234 | -0.00582 |
| 5 all | noGAL | 0.14382 | 0.14178 | 0.14601 | 0.14545 | -0.00502 | -0.01106 |
| 5 shares | S01 | 0.14277 | 0.14178 | 0.14176 | 0.14204 | -0.00265 | -0.00678 |
| 5 shares | S02 | 0.14102 | 0.14178 | 0.14177 | 0.14211 | -0.00243 | -0.00668 |
| 5 shares | noGAL | 0.14299 | 0.14178 | 0.14601 | 0.14582 | -0.00396 | -0.01328 |
| 6 all | S01 | 0.15062 | 0.14965 | 0.15087 | 0.15119 | -0.00251 | -0.01518 |
| 6 all | S02 | 0.15288 | 0.14965 | 0.15155 | 0.15213 | -0.00519 | -0.01865 |
| 6 all | noGAL | 0.15714 | 0.14965 | 0.15599 | 0.15831 | -0.01033 | -0.03292 |

Smallest mean error reduction against the three controls, with
minimum file omission gains in the last two columns. The additional
CETI23 block is separate from the dated March sheets. Mark four
beats every rival in both extra blocks for all three libraries
but loses narrowly in March with noGAL.

| Mark and input | Train | May | March | Strict mixed | S05 | Extra | Omit S05 | Omit extra |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2 gap | S01 | +0.00879 | +0.00061 | +0.00294 | +0.00612 | +0.00293 | +0.00567 | +0.00095 |
| 2 gap | S02 | +0.00321 | +0.00168 | +0.00234 | +0.00333 | -0.00112 | +0.00287 | -0.00189 |
| 2 gap | noGAL | +0.00703 | +0.00287 | +0.00406 | +0.00551 | +0.00130 | +0.00484 | -0.00020 |
| 4 shares | S01 | +0.00051 | +0.00231 | +0.00203 | +0.00025 | +0.00249 | +0.00002 | +0.00215 |
| 4 shares | S02 | +0.00138 | +0.00194 | +0.00265 | +0.00088 | +0.00071 | +0.00064 | +0.00037 |
| 4 shares | noGAL | +0.00065 | -0.00005 | +0.00290 | +0.00034 | +0.00008 | +0.00009 | -0.00042 |
| 5 all | S01 | +0.00054 | -0.00329 | -0.00181 | -0.00048 | -0.00040 | -0.00061 | -0.00064 |
| 5 all | S02 | -0.00238 | -0.00152 | -0.00011 | -0.00131 | +0.00002 | -0.00170 | -0.00102 |
| 5 all | noGAL | -0.00664 | -0.00123 | -0.00205 | -0.00395 | -0.00132 | -0.00465 | -0.00287 |
| 5 shares | S01 | +0.00058 | -0.00223 | -0.00101 | +0.00006 | +0.00082 | -0.00010 | +0.00053 |
| 5 shares | S02 | -0.00008 | -0.00124 | +0.00075 | +0.00006 | +0.00069 | -0.00022 | -0.00062 |
| 5 shares | noGAL | -0.00208 | -0.00233 | -0.00121 | -0.00020 | -0.00081 | -0.00056 | -0.00248 |
| 6 all | S01 | +0.00153 | -0.00271 | -0.00095 | -0.00203 | -0.00012 | -0.00241 | -0.00031 |
| 6 all | S02 | +0.00012 | -0.00512 | -0.00322 | -0.00289 | +0.00010 | -0.00325 | -0.00004 |
| 6 all | noGAL | -0.00015 | -0.01042 | -0.00748 | -0.00656 | +0.00266 | -0.00713 | +0.00146 |

## What is independent

The seven dates are outside the earlier dated panels, as checked in
[#983](https://github.com/DenisSergeevitch/whales2human/pull/983).
These are additional dates for these tasks. Other questions used
them already. Animals may repeat and date does not identify a pod.

- [S04](../../SOURCES.md#s04-may-recordings), 20 and 23 May 2018.
  Of 758 rows on 27 sheets, 598 lack seven successive marks with
  positive gaps. Keep 160. Strictly excluding a call when any first
  seven marks are within 2 ms of another row in the file leaves 159.
- [S62R](../../SOURCES.md#s62r-remote-codas), twelve March 2023
  sheets on eight dates from trimmed names in the
  [S120](../../SOURCES.md#s120-dominica-pulse-intervals) first-click
  table. No clock alignment or IPI used. Of 174 rows remove 153
  short or invalid and one alone on its date, leaving 20 on five
  dates under both screens. No same-date cross-file copy with equal
  count and all gaps differing by less than 2 ms on either panel.
  Whole-ms marks here and different resolution in May could contribute.
- Timing only, [S05](../../SOURCES.md#s05-birth-encounter) on 8 July
  2023 and 21 remaining remote sheets under #994's rules. Check
  cross-file carryover against March first. Drop the lone CETI22
  opening. Within recording keep the first row per component sharing
  any of seven exact times. S05 goes from 386 to 379, CETI23 from
  146 to 136. Each spans 17 contributing files. Weight calls equally.
  Neither one birth encounter nor sheets of uncertain dates can
  establish further independent days.

Mixed lower bounds use 19,999 paired date draws, seed 4821, one-sided
.05/50 for five location and 45 timing comparisons. Seven dates give
coarse uncertainty. Combining the panels weights each March date the
same as a much larger May date. The two archives disagree on location.
No single archive clears the gate. No biological replication claimed.

Codex adapted the earlier scripts, then used separate worksheet reads,
clock reconstruction and distance calculations to verify 8,975 location
and 13,110 timing decisions including the strict repeat. No evidence
about actual omissions, callers, echoes, recipients or subsequent
behavior. Next compare blinded second annotations on continuous audio
with both intact and disputed calls, stratifying by hidden position.
