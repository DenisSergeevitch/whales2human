# Interleavings without supplied marks

T-1477 · [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can a full-file detector preserve enough four-mark windows for two-track recovery?

The 8× noise search preserved 68/592 interleavings. A post hoc 24× search preserved 306 but matched just 160/1,601 alerts. **Both detector settings missed the precision target.** Check whether filtering extra detections preserves interleavings.

Exploratory analysis of reused recordings. Related work [#579](https://github.com/DenisSergeevitch/whales2human/pull/579) · [#582](https://github.com/DenisSergeevitch/whales2human/pull/582) · [#1435](https://github.com/DenisSergeevitch/whales2human/pull/1435) · [#1470](https://github.com/DenisSergeevitch/whales2human/pull/1470) · [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472).

[Plan](../../experiments/id-detector-plan.md) · [Evidence and replay](../../experiments/id-detector.md)

## Complete rows on continuous recordings

26 December 2026 · @alitsvin with Codex · [#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306)

The [#1477 review](../../experiments/id-detector-settings.md) credited @yesetsissenov for testing a higher detector threshold. We applied the earlier settings to the whole-row problem from [#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292). The detector uses no worksheet times. For scoring, a proposal has to contain exactly the matched peaks of a listed row. Each match allows 2 ms of timing error. Multiple identical listings receive repeated credit for row recovery and a single credit for output precision.

| Recording set | Detector threshold and suppression | Gap | Spectrum | Level | Exact level proposals |
|---|---|---:|---:|---:|---:|
| Remote, 925 rows | 8× noise, 6 ms | 2 | 5 | 51 | 45/687 |
| Remote, 925 rows | 24× noise, 10 ms | 35 | 90 | 132 | 118/866 |
| May, 758 rows | 8× noise, 6 ms | 0 | 0 | 8 | 8/685 |
| May, 758 rows | 24× noise, 10 ms | 6 | 20 | 137 | 137/1,224 |

* [Remote](../../experiments/id-bandnull-strictrows.md). Raising the threshold alone gave 128 exact rows with level. Extending suppression alone gave 53. Fully covered rows fell from 767 to 761 with both changes.
* [May](../../experiments/id-masterpeak-strictmay.md). Rejecting splits near full scale lowered the stronger level result to 79/758. Gap recovery did not improve on May 23.
* [Timing control](../../experiments/id-bandcopy-strictnull.md). On 924 interior Remote rows, the stronger level result was 132 aligned versus at most two under 100 translations of the reference times.
* [Agreement](../../experiments/id-centre-strictagree.md). Requiring both level and spectrum to emit the same proposal left 67/345 exact on Remote and 18/274 in May. Among children of actual splits, the corresponding counts were 34/70 and 13/40. The overall precision change reversed between collections.

These recordings were used before. Missing worksheet matches can include unlisted real clicks. The next test needs independently reviewed proposals on new recording days. These checks do not identify individual whales.

## Which proposals should be kept?

These follow-ups use the same recordings as the detector comparison. We knew the earlier results. The score is the fraction of multi-mark proposals exactly matching a worksheet row. It does not measure source identity or the proportion of genuine clicks.

| Fixed 24× detector and level split | Remote | May |
|---|---:|---:|
| Original | 118/866 (13.6%) | 137/1,224 (11.2%) |
| [Apply the pause rule again](../../experiments/id-centre-strictregap.md) | 154/1,232 (12.5%) | 170/1,492 (11.4%) |
| [Screen by timing](../../experiments/id-bandnull-strictgate.md) | 106/226 (46.9%) | 88/167 (52.7%) |
| [Apply the pause rule again, then screen](../../experiments/id-masterpeak-strictjoint.md) | 139/316 (44.0%) | 106/217 (48.8%) |

The timing screen borrows three conditions from @storozhukkk’s [#579](https://github.com/DenisSergeevitch/whales2human/pull/579). Keep four to seven peaks, gaps of 60–450 ms and a total span of at most two seconds. This discarded 12 correct Remote proposals and 49 in May. The duration limit alone made no further difference after the other two checks.

Assigning nearby clicks to different groups can reveal pauses longer than 0.55 s inside a group. Splitting at these pauses before screening added 90 Remote proposals with 33 matches and 50 May proposals with 18 matches. The new proposals were less precise than those already passing the screen. Counting repeated row listings separately, the combination recovered 160/925 Remote and 106/758 May rows.

[Upper bounds](../../experiments/id-bandcopy-strictbound.md) explain why grouping alone is limited. Even with the correct answers available, one split per original group can recover at most 362/925 Remote and 364/758 May rows simultaneously. Allowing ideal peak deletion before grouping raises these limits to 736 and 608. These bounds require the reference labels. Testing a real rejection rule requires independently reviewed recordings.

## A peak at the crop boundary can block an entire split

On [S07 stereo](../../experiments/id-bandnull-strictstereo.md) the detector found 1,243 and 1,245 of 1,294 expected marks on the two channels. All marks were present in 177 and 179 of 215 crops. Yet **zero** complete proposals matched. The grouping code requires a full waveform window around every peak. A peak too close to either boundary prevented the level split in all 215 crops on each channel. [Across all 219 stereo files](../../experiments/id-bandcopy-strictchannel.md), left and right shared 4,841 detections within 2 ms. Neither channel nor their mean produced any screened proposal, so screened agreement is undefined.

We saw the failure before planning [two boundary checks](../../experiments/id-centre-strictedge.md). Counts below are crops with at least one complete match to the inferred sequence. The two channels observe the same crops.

| Processing of 215 crops | Left | Right | Left after timing screen | Right after timing screen |
|---|---:|---:|---:|---:|
| Original | 0 | 0 | 0 | 0 |
| Ignore detected peaks within 10 ms of either end | 73 | 73 | 50 | 49 |
| Extrapolate a line during resampling, keep all peaks | 71 | 71 | 49 | 49 |

Reversing the interval order gave zero matches. Keeping just the earliest eligible crop per overlapping time component left 147 crops. Both boundary checks then recovered 62 on the left and 59 on the right before screening. Four eligible templates contain positive intervals that round to coincident marks at 96 kHz. We kept them in the denominator. The crops have half-second margins by design. Discarding boundary peaks on continuous audio could remove real marks.

On [362 mono clips from 2005](../../experiments/id-masterpeak-strictmono.md), the original level rule recovered 45 patterns across eight dates and screening retained 28 across seven dates. All matches were in the 328 crops supported by #1011. Shifting by ±250 ms lost complete mark coverage before grouping, so this control cannot assess rejection of difficult alternatives.

These clips have inferred links, overlapping audio and incomplete labels. The stereo evidence comes from one deployment on March 2, 2015. The results diagnose a processing failure and give no estimate of individual recognition.

## Does stereo agreement help select a single sequence?

After linear padding and the timing screen, [requiring the channels to agree](../../experiments/id-bandcopy-lineagree.md) kept 46 matches among 64 proposals in 57 of 215 clips. Each channel alone had 49 matches among 85 left or 82 right proposals. Requiring exactly one agreed pair left 40 matches in 50 clips. The other 165 clips received no assignment under this rule.

The planned comparison with clips where a single channel issued just one proposal **failed**. Taking only the earliest eligible crop per overlap component, agreement matched 39/54 proposals versus 31/43 for right-channel singletons. Dropping either of two recordings separately reversed that small advantage.

[Detection coverage varied with the Focal flag](../../experiments/id-bandnull-linebias.md). The left channel found all expected marks in 106/107 flag 1 clips and 71/108 flag 0 clips. Screened exact recovery fell to 28/107 and 21/108 respectively. Within recording and click count, the average screened difference reversed on both channels and changed sign across recording omissions. Only 35 clips in two recordings supported that comparison after also requiring the reference pattern to pass the timing rules. Focal does not independently establish who produced the sound.

The [mono comparison](../../experiments/id-masterpeak-linemono.md) found no improvement across 362 crops. Linear padding left all 45 exact matches unchanged. Ignoring peaks within 10 ms of the edges lost two and gained none. On [27 full May files](../../experiments/id-centre-linemay.md), both changes raised recovery from 137 to 138 of 758 listed rows and screened recovery from 88 to 89. Only May 23 gained a match. The large improvement on stereo crops did not generalize to both dates.

## How much do known boundaries help?

We compared the same 754 of 758 May rows with enough surrounding audio in 27 files. [Restarting the detector on short clips](../../experiments/id-centre-cropmay.md) with half a second on either side gave 8 exact matches with default padding and 206 with linear padding. The full files gave 137. Incomplete peak windows blocked 709 of 745 eligible groups with default padding and 15 of 737 with linear padding.

[Keeping the full waveform and detections fixed](../../experiments/id-bandnull-cropgroup.md) and limiting only the grouping step to those same intervals raised exact recovery from 137 to 211, with 76 gains and two losses. After the timing screen, 88 rose to 131. All changes involved cutting through existing groups. This isolates a benefit from knowing the target interval even without changing the detections.

[Shifting the entire clip](../../experiments/id-bandcopy-cropshift.md) 250 ms earlier or later while retaining the target gave 216 and 220 exact matches with linear padding. Both beat the centered result on each date. Every placement still uses the annotated timing and length. None measures performance when the target is unknown.

## What survives without annotated boundaries?

The [fixed grid](../../experiments/id-masterpeak-cropgrid.md) uses three-second windows starting one second apart on the full-file detections. Keep a proposal only if the midpoint of its first and last peaks falls in the central second. The worksheet enters only at scoring. This comparison covers all 758 rows.

| Screened output | May 20 matches / proposals | May 23 matches / proposals | Total |
|---|---:|---:|---:|
| Full file | 58/120 | 30/47 | 88/167 |
| Fixed grid | 79/178 | 38/61 | 117/239 |
| Grid, reject any shared peak after screening | 79/176 | 38/59 | 117/235 |
| Grid, reject any shared peak before screening | 66/126 | 33/48 | 99/174 |

The grid recovered 29 more rows in total. The fraction matching fell from 52.7% to 49.0%. Removing conflicts after screening retained all 117 hits but did not restore the May 20 fraction. Both primary comparisons failed.

The planned secondary check removed conflicts **before** screening. It retained every baseline hit and added 11. The matching fraction rose to 56.9%, with gains on both dates. This order also checks for shared peaks with candidates that would later fail the timing rules. It needs a test on other recordings. These reused recordings have incomplete labels and cannot establish the identity of a caller.

## Does the gain survive stricter comparisons?

[Moving the window grid](../../experiments/id-bandcopy-gridphase.md) by 0, 250, 500 or 750 ms improved both match count and matching fraction over the full-file baseline on each May date. Only five of the 19 extra rows found across placements were recovered in all four. One placement lost a baseline hit.

[Matching the review budget](../../experiments/id-bandnull-gridnull.md) changed the interpretation. Keeping 174 of the 239 screened grid proposals at random gives 85.18 expected hits. Keeping the same number per file and peak count as the conflict rule gives **98.31 expected versus 99 observed**. Under that sampling scheme, 46.5% of draws do at least as well. May 20 exceeded its conditional expectation by 1.36 hits and May 23 fell short by 0.67. This control allows shared peaks. It tests selection at equal volume, without resolving which sounds belong together.

[Rejecting splits near full scale](../../experiments/id-centre-gridveto.md) reduced support. With that restriction the grid improved May 20 from 45/105 to 50/108 and tied the May 23 count at seven matches (7/16 to 7/15). It no longer gained matches on both dates.

[Transferring the original rule to Remote](../../experiments/id-masterpeak-gridremote.md) gave 108/226 matches versus 106/226 with full-file grouping, five gained and three lost. Excluding both March 13 groups gave 42/72 versus 41/72. Excluding only group 221–225 gave 79/166 versus 80/169. The count advantage depends on which recordings are included. These checks do not establish caller identity.
