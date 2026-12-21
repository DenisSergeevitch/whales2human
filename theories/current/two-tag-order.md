# T02 · Could the second caller have waited for click two?

[@gulldan](https://github.com/gulldan) · [PR #81](https://github.com/DenisSergeevitch/whales2human/pull/81) · [W03](../../discoveries/paired-starts.md) · [Shared rhythm](shared-rhythm.md) · [Reproduce both tests](../../experiments/README.md#two-tags)

**One pair entered too early to have waited, if the marks are correct.** Only one of 37 close pairs passed the planned source check. That leaves too little evidence to distinguish shared timing from a reaction. In a separate exploratory forecast, anticipating the opening gap cut error by **0.19 ms** against a target of **5 ms**. Both questions remain open.

## What the two tags recorded

On 1 April 2015 two recorders captured the same two five-click calls. Call the earlier arrival X and the later one Y. On each recorder set X's first click to zero. The last column shows the effect of treating Y's first mark as a mistake.

| Tag and [S01](../../SOURCES.md#s01-dominica-dialogues) rows | Y starts | X click two | Y minus click two | If Y begins at its next mark |
| --- | ---: | ---: | ---: | ---: |
| sw091a · 2720, 2721 | 64.7 ms | 95.017 ms | **−30.317 ms** | +50.262 ms |
| sw091b · 2790, 2791 | 60.4 ms | 95.014 ms | **−34.614 ms** | +45.978 ms |

If Y waited for X's second click, sound travelling via Y could reach a recorder no earlier than the direct arrival of that click. Both margins are negative. Each uses just one clock. A response to **click one** remains possible, with at most 60.4 ms available under the same path assumptions. For scale, the fastest of three trained dolphins averaged 175–213 ms for tone responses [in a different task](../../SOURCES.md#s81d-dolphin-response-time). That supplies no reaction threshold for sperm whales.

The lags differ by 4.3 ms, above the screen's 2.39 ms allowance. Across all five clicks of each call the difference in arrival time between tags drifts by at most 0.035 ms from its initial value. This is internal consistency of the two annotations. Starts here are tabulated to 0.1 ms. The extra digits in the margins show the arithmetic, not known accuracy of the marks.

### Can a wrong click undo the example?

A click contains several pulses. Their spacing offers another check on the two sources. We used [Assayag et al.'s table](../../SOURCES.md#s19a-retagged-deployment) of the same recordings, following the idea in [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) and the 0.10 ms contrast in [#77](https://github.com/DenisSergeevitch/whales2human/pull/77). Here Y's median pulse spacing exceeded X's by **0.225 ms** on A and **0.208 ms** on B. The two views of each call agree within 0.01 ms. The opening gaps of X and Y also differ by over 14 ms on both tags, against the 2 ms screen for a simple echo.

There is a problem at the very mark that matters. Y's **first** pulse spacing on A and X's **last** on B differ by over 0.10 ms from their own call medians. This prompted the [last-column check](../../experiments/opening-wait-plan.md#challenge-to-the-first-mark-after-scoring). Discarding A's suspect start still leaves the negative margin on B. Discard the corresponding mark on B too and both margins turn positive. This alternative would also break the original five-click assignment. We have no waveforms tied to these four rows to settle the first arrivals. Neither tag establishes what a whale heard. The [audio search](#can-we-check-the-first-click-on-audio) and [May replay](#replay-on-20-may-2018) leave the April interpretation conditional.

## How many chances did we have?

[Schulz et al.](../../SOURCES.md#s81o-coda-overlap-study) reported overlapping calls. The [original plan at 2b76f43](https://github.com/gulldan/whales2human/blob/2b76f43/theories/current/two-tag-order.md) predicted more entries inside the first gap than in an equal window just after it, and at least one reversal of arrival order between tags. The latter would rule out either start being a reply to the other first click under direct paths. **No reversal occurred.**

| Date | Tags | Calls on both | Close pairs | Passed source check |
| --- | --- | ---: | ---: | ---: |
| 2014-04-29 | sw119a/b | 69 | 0 | 0 |
| 2015-03-19 | sw078a/c | 10 | 1 | 0 |
| 2015-03-31 | sw090a/b | 174 | 23 | 0 |
| 2015-04-01 | sw091a/b | 57 | 13 | 1 |
| 2016-05-12 | sw133a/b | 9 | 0 | 0 |
| **Total** | | **319** | **37** | **1** |

The [dialogue table](../../SOURCES.md#s01-dominica-dialogues) has 3,840 rows and 21,660 click marks on 13 dates. The first three dates above are development dates. [F04](../failed/dive-state.md) already used both later dates. We fitted nothing. The two views of each call count once, giving 1,683 clicks in 319 matched calls.

1. Match equal-length calls of at least four clicks, each gap differing by less than 1 ms. Take the most frequent whole-second start offset per tag pair and require five matches there. Keep unique matches within 1.5 s of that offset. No row had multiple matches in that window. Five of ten tag combinations fell short, including the planned 10 April pair with one match. Moving the five retained offsets by ±30 s yielded zero matches.
2. Count two such calls as close if either tag places them within 1.5 s. Subtract the two within-tag start lags. Abstain if the absolute difference is below 2 ms plus 6 ms per second of separation, using the larger absolute lag. This removed **36**. The test for equal length and all gaps within 2 ms on A removed none. Small lag differences cannot tell us the tag distance, bearing or number of whales. This corrects the claim about tag spacing at [8eb4e7b](https://github.com/gulldan/whales2human/commit/8eb4e7b).
3. For agreeing tags take the shorter lag and that tag's first X gap, g. Compare lags below g with those from g to 2g. Abstain within 1 ms of the boundaries. No boundaries were unresolved. We found **1 inside vs 0 just after**, with a descriptive two-sided binomial p of 1. The rule required 20 total, the same direction on at least two dates with 10 or more each and p below 0.01. The original formula used each call's mean opening gap across tags. Its unfiltered expectation of 0.06 inside or reversed is preserved only for comparison.

### Correcting the chance comparison

As [review pointed out](https://github.com/DenisSergeevitch/whales2human/pull/81#discussion_r4993456649), the source screen can itself favor early starts. A 4.3 ms contrast permits at most (4.3 − 2) / 6 = 0.383 s on the tag with the larger lag. The [correction](https://github.com/gulldan/whales2human/commit/6b03779) keeps both gap vectors and the signed lag difference fixed. It varies the lag on A uniformly, applies that difference to get B's lag and measures the length of each interval passing the identical window, source and timing rules. Unresolved intervals are excluded.

The screened expectation is **0.232 inside or reversed**, compared with 1 observed. Counting lags every microsecond independently gives 0.231744 against 0.231743 by interval lengths. Among inside and just-after outcomes the two windows are equally accessible here, giving **0.5 inside expected, p = 1**. They need not be equal in general. The replay adds the conditional tail and per-date direction checks to the original requirements. This reference corrects the selection effect but still ignores ordinary calling rhythm. The separate forecast below addresses that rival.

### Attempts to overturn the result

- **Planned.** All 37 pairs are adjacent on both tags. W03 rows 1990/1991 have no qualifying copies. Omit 1 April and zero pairs qualify. Omitting any other date leaves one. Relax matching to 2 ms with best total gap agreement first, using each row once. This gives 1 inside and 1 just after, still inconclusive.
- **After counting.** Dropping the per-second allowance gives 1 inside, 1 just after, 5 later. Removing the source check gives 9, 10 and 18, with 6.83 inside or reversed under uniform lags. Both tags assign different local roles in all 37 pairs and show overlap in 24. Lags agree within 1 ms in 30 pairs and within 5.2 ms in all. Four start within 120 ms on both tags versus 2.94 under uniform lags. This descriptive cutoff has no biological status.
- **Pulse check.** Of 37 pairs, 21 pass the [two-view pulse rule](../../experiments/opening-wait-plan.md). They split 6 inside, 6 just after and 9 later. Of these, 15 are from 31 March and 6 from 1 April. In 13 other pairs the two views of at least one call conflict, two have insufficient contrast and one lacks measurements. Even **14 of 73** comparisons of the *same call* exceed 0.10 ms. Pulse spacing alone cannot certify identity. These checks leave the original count unchanged.

## Could an earlier gap predict the next start?

The first gap of X is unavailable at its first click. In the [exploratory follow-up](../../experiments/opening-wait-plan.md), we used **X's previous opening gap** as a possible minimum wait. This asks a different question from [#23](https://github.com/DenisSergeevitch/whales2human/pull/23), which waits 400 ms. We knew the 37 lags before [freezing this comparison](https://github.com/gulldan/whales2human/commit/c884f19). It reuses three of those pairs and no later dates.

On one tag per development date, X now denotes local role 2 and Y role 1. At the first X start after Y, forecast the time to Y's next marked start in the same recording within 16 s. Use the mean of Y's last start interval and X's just completed start interval, subtract the time since Y began, and floor at zero. The waiting rule predicts the larger of this estimate and X's previous opening gap. The control rotates these gaps across issued forecasts within each recording, keeping both clocks and the outcomes fixed. It measures how much any such minimum wait helps.

| Date | Scored with rotations | Changed | Shared clock | With previous gap | Rotated gaps |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 0 | 2671.82 | 2671.82 | 2671.82 |
| 2014-04-24 | 4 | 0 | 953.18 | 953.18 | 953.18 |
| 2014-04-29 | 5 | 0 | 827.01 | 827.01 | 827.01 |
| 2015-03-02 | 90 | 17 | 1945.65 | 1921.92 | 1924.10 |
| 2015-03-19 | 11 | 1 | 2059.40 | 2045.59 | 2049.06 |
| 2015-03-26 | 18 | 2 | 1318.59 | 1309.19 | 1308.09 |
| 2015-03-31 | 16 | 8 | 2529.05 | 2574.68 | 2574.01 |
| **Mean absolute error in ms, equal weight per date** | **150** | **28** | **1757.812** | **1757.625** | **1758.180** |

**Inconclusive.** Of the 28 changed forecasts, 15 improved and 13 got worse. The gains from unrounded scores were 0.188 ms over the shared clock and 0.556 ms over rotating gaps. Both missed 5 ms. Only one date had ten changes. Removing one date at a time moves the gain over the shared clock from **−3.74 ms** without 2 March to **+7.82 ms** without 31 March. For example, on rows 71/72 the actual lag was 12 ms. Waiting raised a prediction of zero to 250.8 ms. On rows 120/121 it raised zero to 303.1 ms against 319.5 ms observed.

The seven tags supplied 2,491 calls (13,973 click marks) in 103 segments. Of 1,033 X marks, 201 lacked history, 383 repeated X, 5 had ties, 86 involved another role, 26 had stale history or no gap and 154 overlapped a prior call. Of 178 forecasts, 7 had no later Y mark and 6 had one only after 16 s. Neither establishes silence. **165** distinct returns in 43 recording segments remain. Across all 165 the errors were 2036.42 ms using Y alone, 1764.06 ms using both clocks and 1762.01 ms with the gap. Of 29 changes, 16 improved and 13 worsened. Fifteen returns lacked a rotation partner. On the 77 returns with a pulse contrast over 0.10 ms, error **rose** from 1782.11 to 1782.52 ms. Another 35 lacked contrast and 53 lacked usable measurements.

The forecasts assume the annotated role is available at onset. They do not use the current call's gaps or any future pulse measurement. The roles may pool animals, the clocks omit movement and environmental cues, and a marked return need not be the next actual call. The pulse subset uses later information only as a sensitivity check. No new encounter independently confirmed a forecast.

### Separate date outside the dialogue table

[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) also list sw103a on **12 April 2016**. We [reserved that date](https://github.com/gulldan/whales2human/commit/e910d73) after the development result and [froze the replay](https://github.com/gulldan/whales2human/commit/b7c16ad) before scoring it. [#85](https://github.com/DenisSergeevitch/whales2human/pull/85) had studied movement on it. The code checks field compatibility on 1,591 joined development rows. All role labels agree, all durations agree within 1 ms, and 1,590 opening gaps agree within 1 ms. This checks the joined rows only.

The 134 calls (659 clicks) in 14 segments supplied 70 X marks. We excluded 40 with insufficient history, 15 repeats and 13 overlapping earlier calls. Both remaining forecasts came from one segment. At S19A row 3201 Y next appeared beyond 16 s. At rows 3199/3200 the observed wait was **109.5 ms**. Y's own clock predicted 400.4 ms. Both clocks together predicted 327.6 ms, already above the previous gap of 297.0 ms. The gap rule and rotation both left the **218.1 ms** error unchanged. This pair passed the pulse check. Zero changed forecasts with follow-up against ten required leaves the transfer inconclusive. This date is now used. It contributes nothing to the seven-date estimates or the two-tag count.

## Can we check the first click on audio?

**April remains unverified.** [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) explain the [access restrictions on 2014–2016 tag audio](https://www.nature.com/articles/s41467-024-47221-8#data-availability). The public [tag folder](../../SOURCES.md#s81a-april-annotations) had one workbook. The two day-091 files in [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) are processed motion records. Their WAVs are from a different deployment in 2018.

We tried to find the exchange without relying on the disputed pulse. The [search plan](https://github.com/gulldan/whales2human/commit/24f88a4) required peaks at all five X times and at least three of Y's **last four** times. We scanned 1,501 [WhAM clips](../../SOURCES.md#s07-wham-clips), 2,634 channels, separately for each tag's pattern. The control moved Y by +30 ms.

| Tolerance | A pattern / shifted | B pattern / shifted |
| --- | ---: | ---: |
| ±1 ms, possible offsets | 21,981 / 22,017 | 22,088 / 22,189 |
| ±1 ms, distinct clips | 155 / 177 | 150 / 162 |
| ±0.15 ms, possible offsets | 0 / 0 | 0 / 0 |

The wide scan could not identify a recording. The [tighter follow-up](https://github.com/gulldan/whales2human/commit/6f23017) still recovered both known single-call controls near 0.5 s on both channels (S01 rows 56 and 58, clips 1258 and 1260). Several offsets fit each. The only 120 kHz clip within 1 ms of either call's duration plus a second was 1338. [Earlier placements](../../experiments/recipient/wham.csv) link it to 061b row 139. [Clip length](../failed/window-timing.md) can mislead. A quiet second series, cropping or different pulse choices could defeat the search.

### What survives without a waveform

The [earlier workbook](../../SOURCES.md#s81a-april-annotations) agrees with S01 on all four starts and intervals and with [S19A](../../SOURCES.md#s19a-retagged-deployment) on the pulse spacing. In X, Y order the workbook rows are 2693, 2705 on A and 2775, 2764 on B. Y1 on A already has the surprising **1.725 ms** spacing against **3.100 ms** on B. The first B−A offsets differ from their own median offsets over clicks 2–5 by −0.012 ms for X and −0.029 ms for Y. Swapping the two medians gives +4.271 and −4.312 ms. This is consistent timing within related annotations. [The longer run in #162](../failed/sustained-lead.md) starts with these same calls.

[Beguš et al.](../../SOURCES.md#s2b-click-spectra) provide spectra for X on A (7622) and Y on B (7693). Neither opposite view (7704, 7634) is covered. Using the [#215 frequency range](../failed/spectral-change.md), we measured the distance from click one's normalized log spectrum to the mean of clicks 2–5. For X, none of 47 other five-click series on the same tag had a tail as close (2.599 vs median 8.979). For Y, **2 of 50** did (7679 and 7700, own distance 3.187 vs median 5.612). Thus even the covered Y1 fits other series. A spectrum supplies no independent arrival time.

## Replay on 20 May 2018

**No pair passed the original rule.** The [S04 audio and sheets](../../SOURCES.md#s04-may-recordings) give a different date from the April example. These are the same two overlapping windows studied for other purposes in [#202](../failed/sensor-shape.md) and [#215](../failed/spectral-change.md). We used their seven clips, including three duplicate views excluded at launch. We align local times by matching calls. The recorders have no assumed common time zero.

| May 20, A/B clips | Linked calls, gaps within 1 ms | Within 2 ms | Starts within 1.5 s at either setting |
| --- | ---: | ---: | ---: |
| 15/19 | 7 | 9 | 0 |
| 16/21 | 13 | 13 | 1 |
| Other ten file pairs | 0 | 0 | 0 |

Of 177 worksheet series (987 marks), one had fewer than four clicks. The primary rule linked 20 calls (96 click positions, 40 worksheet rows), leaving 136 long enough but unmatched. With the wider tolerance 22 calls linked (111 positions). No ambiguous reuses or ±30 s decoy links. Only one adjacent pair was close. X has four clicks, Y five. Each sheet credits its own wearer for a different series.

| Tag and rows X → Y | Y1 − X1 | Y1 − X2 by marks | By nearby peaks | Use Y2 instead |
| --- | ---: | ---: | ---: | ---: |
| a16 · 22 → 21 | 845.300 ms | +592.933 ms | +592.883 ms | +718.867 ms |
| b21 · 18 → 17 | 845.900 ms | +593.567 ms | +593.600 ms | +719.600 ms |

Y began after all four X marks. The lags differ by **0.600 ms**, below the **7.075 ms** source threshold. The flags cannot override that failure. With zero eligible pairs there is no conditional comparison to score. Dropping this date leaves no replay. Nothing here shows Y waited or heard X.

The strongest and earliest qualifying peaks within ±2 ms give the same margins. All six marks passed the local energy check. **All six displaced by +30 ms passed too.** Each also had another peak 2–10 ms away. This detector alone cannot validate first arrivals.

### Predicting one recorder's first mark from the other

After this failure we [matched on later clicks](https://github.com/gulldan/whales2human/commit/9f3d0b1). For equally long series, withhold click one on both files. Use the remaining median inter-tag offset to project each first mark onto the other waveform. This is a retrospective annotation check. It uses future clicks. Of 22 equal-length links, 21 agreed within 1 ms. In 43 of 44 directions the filtered peak within ±0.25 ms of the projection beat all 20 nearby shifts. Both misses concern a15/b19 rows 18/14, with a +1.050 ms residual and a stronger shifted peak on B. The two directions share one event.

Allowing a missing leading mark gave one extra link, **a15 row 14 and b19 row 12**, with no extra close pair. All 23 links disappear with ±1 s clock shifts. Seven clicks agree to within one sample of a 71,443-sample offset. Removing any one leaves the median unchanged. A's additional mark at 141.483367 s projects to **142.674083 s** on B, 356.767 ms before B's first label. No other mark on B is closer.

That projected narrow window beats the 20 shifts, but [widening the search](https://github.com/gulldan/whales2human/commit/f3b2ea5) exposes a problem. Within ±2 ms both raw and filtered maxima on B are 0.417 ms later. Within ±50 ms, stronger filtered peaks occur **3.433 ms earlier on A and 2.867 ms earlier on B**. Some later pulses reach the recording limit, a concern also raised in [#389](https://github.com/DenisSergeevitch/whales2human/pull/389). Both sheets credit their own wearer for this series. A second pulse, a reflection or a separate sound remains possible. We leave the extra mark unassigned and preserve the original counts.

[Recorded decisions](../../experiments/two-tag-audio-plan.md) · [Replay the audio checks](../../experiments/README.md#first-mark-audit)

## Verification and next test

Claude Code prepared the original plan and timing analysis. Codex independently reconstructed the matches in integer time units from the plan, then checked all 37 row sets, classes and 36 abstentions. Using the shorter lag in the source allowance also gave the same decisions. Codex designed the follow-up and compared its Python replay with a separate SQL reconstruction of all 178 opportunities, including the 165 targets, predictions and control errors. The same check recovered both transfer opportunities and the one error. Hiding every mark after cue onset and masking the cue duration, length and gaps preserved the development predictions. These checks verify calculations on shared annotations.

Codex separately counted May matches from the original sheets in whole samples and recomputed the decisive peak locations with a direct-form filter on local audio cuts. A separate calculation of spectral distances with Python's math library recovered both alternative tails. The checks use the same observations.

Seek an independent exchange with synchronized waveforms, known receiver positions, measurable differences in travel times for the two sources and caller assignments made before scoring. Check direct paths blind to the order, measure the listener's prior activity, and repeat the frozen forecasts and displaced controls. See [related role conflicts](https://github.com/DenisSergeevitch/whales2human/pull/21) and a [four-buoy order test](https://github.com/DenisSergeevitch/whales2human/pull/68).

[All 37 pairs](../../experiments/two-tag-starts.csv) · [Log](../../LOG.md) · [Credits](../../SOURCES.md)
