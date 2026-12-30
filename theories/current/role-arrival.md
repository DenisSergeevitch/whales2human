# T-395 · Do different role labels reach two tags with different arrival differences?

[@gulldan](https://github.com/gulldan) · [PR #395](https://github.com/DenisSergeevitch/whales2human/pull/395) · builds on [PR #81](https://github.com/DenisSergeevitch/whales2human/pull/81) and its [two-tag check](two-tag-order.md) · related [#14](https://github.com/DenisSergeevitch/whales2human/pull/14), [#21](https://github.com/DenisSergeevitch/whales2human/pull/21), [#35](https://github.com/DenisSergeevitch/whales2human/pull/35), [#66](https://github.com/DenisSergeevitch/whales2human/pull/66), [#71](https://github.com/DenisSergeevitch/whales2human/pull/71), [#158](https://github.com/DenisSergeevitch/whales2human/pull/158), [#297](https://github.com/DenisSergeevitch/whales2human/pull/297) · [Reproduce](../../experiments/README.md#roles-and-arrival-difference)

**In one recording the arrival difference went with the role label in all 45 pairs of calls. Every call there is role 1 on exactly one tag. If role 1 marks a tag's own wearer, this is the opposite-wearer check of [#14](https://github.com/DenisSergeevitch/whales2human/pull/14) on a fourth date. It does not test how whales without a tag were told apart.** Only one of those pairs clears a worst-case allowance for tag motion, and it is the pair [#81](https://github.com/DenisSergeevitch/whales2human/pull/81) already reported. In 37 of 41 recordings no two calls differed by more than 2 ms, which says nothing about the labels. The planned rule returns "roles track arrival difference". It carried no allowance for tag motion, and without 1 April 2015 its gap falls from 0.40 to 0.03. Exploratory, on recordings already examined.

## What an arrival difference can say

Nearly every test here trusts the `Whale` column of the [dialogue table](../../SOURCES.md#s01-dominica-dialogues) to say that two calls came from two animals. On five dates two tags recorded the same calls. One call reaches the two tags at slightly different times, and that **arrival difference** depends on where the sound came from and where the tags were. It owes nothing to the annotators' role numbers.

- **It does not mark a direction and does not name a whale.** With two receivers at unknown positions it only limits the source to a surface.
- **Equal arrival differences show neither one place, one bearing, close tags nor one animal.** Sources at different places can share one path difference.
- **Unequal differences beyond mark error show different source positions only if both paths are direct and the tags did not move between the two calls.**

The plan said an arrival difference marks a direction. That was wrong and is corrected here.

## What we counted

Two calls of one recording qualify as a pair when they start within 10 s on the first tag. A pair is **separated** when its two arrival differences are more than 2 ms apart, about 3 m of path. Roles are **different** when they differ on both tags and **same** when they agree on both.

| Date | Tags | Calls on both | Recordings | No pair above 2 ms | Qualifying pairs |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | sw119a/b | 69 | 8 | 7 | 98 |
| 2015-03-19 | sw078a/c | 10 | 4 | 4 | 6 |
| 2015-03-31 | sw090a/b | 174 | 20 | 18 | 280 |
| 2015-04-01 | sw091a/b | 57 | 7 | 6 | 132 |
| 2016-05-12 | sw133a/b | 9 | 2 | 2 | 10 |
| **Total** | | **319** | **41** | **37** | **526** |

The 526 pairs are 162 different, 344 same and 20 mixed. No pair was set aside as a possible second path. The score uses the four recordings that had any pair above 2 ms.

| Recording on A · on B | Date | Calls | Different roles, separated | Same role, separated | Mixed |
| --- | --- | ---: | ---: | ---: | ---: |
| sw119a001_3559 · sw119b001_1690 | 2014-04-29 | 14 | 0 of 2 | 1 of 11 | 0 of 0 |
| sw090a002_12388 · sw090b002_10922 | 2015-03-31 | 23 | 1 of 5 | 3 of 27 | 0 of 1 |
| sw090a004_29065 · sw090b004_27614 | 2015-03-31 | 28 | 3 of 31 | 1 of 31 | 1 of 8 |
| sw091a003_15145 · sw091b002_13142 | 2015-04-01 | 15 | **25 of 25** | **0 of 20** | 0 of 0 |
| **Pooled** | | 80 | **29 of 63 (46.0%)** | **5 of 89 (5.6%)** | 1 of 9 |

With role labels shuffled inside each recording, 25.2% of different-role pairs and 28.4% of same-role pairs were separated on average. The observed gap between the two shares is **+0.404**. Shuffles put it between −0.175 and +0.153 in 95% of 10,000 draws, p = 0.0002.

**Planned rule: roles track arrival difference.** All four conditions hold. The gap is at least 0.20, p is below 0.01, and the gap is positive on both dates with ten pairs of each kind. Two of 319 calls (0.6%) had click-by-click arrival differences spanning over 1 ms, with a median span of 0.14 ms, so the marks are fine enough for a 2 ms rule.

## The rule had no allowance for tag motion

A pair more than 2 ms apart shows two source positions only if the tags stayed put between the two calls. The plan used a flat 2 ms and relied on same-role pairs to show how much one source drifts. [#81](https://github.com/DenisSergeevitch/whales2human/pull/81) used a stricter allowance: 2 ms plus 6 ms for each second between the calls.

**Applied here after counting, one pair of 526 remains.** It is rows 2720/2790 and 2721/2791 on 1 April 2015, different roles, 0.06 s apart, 1.9 ms beyond the allowance. #81 had already reported it. No same-role pair remains. The seconds between calls are taken on the first tag here. #81 took the larger of the two tags' lags, which differs by a few milliseconds at most.

So pair by pair this audit adds nothing to #81 under that allowance. What it adds is the pattern in one recording of 15 calls. The arrival difference went with the label in every pair, 25 of 25 against 0 of 20. Motion would have to move the tags back and forth in step with the labels to produce that. This is an argument about one recording. It is not a demonstration for any single pair.

## The decisive recording: two steady clusters, two wearers' labels

Added after the maintainer's [review of this PR](https://github.com/DenisSergeevitch/whales2human/pull/395). It is a post hoc description of one recording and not part of the rule.

| Role on A / on B | Calls | Median arrival difference | Range | Calls in pairs | Range in pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 / 2 | 8 | −196.2 ms | 0.6 ms | 8 | 0.6 ms |
| 2 / 1 | 7 | −201.0 ms | 2.8 ms | 6 | 0.6 ms |

- **Two clusters 4.8 ms apart, each within 0.6 ms.** The 14 calls that enter pairs span 31.3 s and take turns, with one repeat. Only the difference between the two values matters. The values themselves include the offset between the two recordings.
- **That steadiness argues against tag motion more than the per-pair allowance does.** Drift of 6 ms per second would have smeared both clusters within a second.
- **One call sits between the clusters.** The first call of the recording, rows 2716/2786 and role 2/1, lies at −198.4 ms. It comes 12.7 s before the next call and enters no pair.
- **If role 1 marks a tag's own wearer, this is the two-wearer case.** Every call here is role 1 on exactly one tag. The two sources would then be the two tagged whales. That makes it the opposite-wearer check of [#14](https://github.com/DenisSergeevitch/whales2human/pull/14) on a fourth date. [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) found calls that both tags number 1, so the reading is conditional.
- **It is not a test of how non-wearers were split.** Without calls carrying role 1 the planned check has 2 of 8 against 5 of 53, too few to say.

## Why the claim stays with one recording

- **One recording supplies 25 of the 29 separated different-role pairs.** There the two label groups never mix: 25 of 25 against 0 of 20.
- **Leave out 1 April 2015 and the gap is +0.033**, 4 of 38 against 5 of 69, p = 0.29. Those are exactly the three development dates. 1 April is one of the six [already spent](../../experiments/README.md#which-recordings-count) later dates.
- **The date condition passed narrowly.** On 31 March 2015 the shares were 4 of 36 and 4 of 58, a gap of +0.042. The rule asked only for a positive sign.
- **31 March has the most calls and shows no clear relation.** It holds 174 of the 319 shared calls.

So the labels agree with arrival differences for one tag pair in one recording, if the tags did not move in step with them. If role 1 marks the wearer, these are the two wearers' labels. Labels for whales without a tag are neither confirmed nor contradicted.

## Equal arrival differences show nothing

**In 37 of 41 recordings no two calls were more than 2 ms apart.** Four of these had no qualifying pair at all. Fifteen held different-role pairs, 99 in total, none more than 1.5 ms apart.

This does not show that the tags were close, that the calls came from one place or that one animal carried two labels. Any of these would give it, and so would separate sources that happen to share one path difference. These 37 recordings neither support nor contradict the labels.

## One role, two arrival differences

A same-role pair more than 2 ms apart within 10 s counts against the idea that a role is one place. There were five.

| Date | [S01](../../SOURCES.md#s01-dominica-dialogues) rows on A/B, earlier call | Later call | Role on A/B | Contrast | Apart |
| --- | --- | --- | --- | ---: | ---: |
| 2014-04-29 | 3463/3557 | 3464/3558 | 5/5 | 3.8 ms | 7.18 s |
| 2015-03-31 | 2131/2416 | 2135/2420 | 3/4 | 3.6 ms | 8.35 s |
| 2015-03-31 | 2133/2418 | 2135/2420 | 3/4 | 3.6 ms | 4.22 s |
| 2015-03-31 | 2135/2420 | 2136/2421 | 3/4 | 3.7 ms | 6.94 s |
| 2015-03-31 | 2201/2489 | 2205/2493 | 3/3 | 2.4 ms | 7.54 s |

Three involve one call, rows 2135/2420. The counts are the same when the arrival difference is the median over clicks, so a single misplaced first mark does not explain them. That leaves two animals under one label, a mark on a reflected path on one tag, or movement of the caller or a tag by a few metres between calls. None of the five clears the motion allowance. For scale, in the same four recordings 81 same-role pairs and 33 different-role pairs lay within 1.0 ms.

## Planned checks

Each line changes one rule. The recordings with contrast are redrawn for that rule. p of 0.0001 is the floor for 10,000 shuffles.

| Check | Different roles, separated | Same role, separated | Gap | p |
| --- | ---: | ---: | ---: | ---: |
| Contrast above 1 ms | 34 of 94 | 14 of 139 | +0.261 | 0.0002 |
| Contrast above 5 ms | 3 of 25 | 0 of 20 | +0.120 | 0.095 |
| Window 1.5 s | 7 of 14 | 0 of 0 | undefined | |
| Window 5 s | 14 of 32 | 1 of 40 | +0.412 | 0.0011 |
| Window 30 s | 80 of 198 | 21 of 251 | +0.320 | 0.0001 |
| Under 2 s apart | 7 of 14 | 0 of 0 | undefined | |
| 2 to 5 s apart | 7 of 10 | 1 of 24 | +0.658 | 0.0003 |
| 5 to 10 s apart | 15 of 31 | 4 of 45 | +0.395 | 0.0004 |
| Adjacent calls only | 13 of 31 | 3 of 32 | +0.326 | 0.0033 |
| Median over clicks | 29 of 63 | 5 of 89 | +0.404 | 0.0003 |
| Looser copy rule, 333 calls | 36 of 71 | 7 of 99 | +0.436 | 0.0001 |
| Rotation instead of shuffle | 29 of 63 | 5 of 89 | +0.404 | **0.015** |
| Neither call has role 1 | 2 of 8 | 5 of 53 | +0.156 | 0.078 |
| Without 2014-04-29 | 29 of 61 | 4 of 78 | +0.424 | 0.0002 |
| Without 2015-03-31 | 25 of 27 | 1 of 31 | +0.894 | 0.0001 |
| **Without 2015-04-01** | 4 of 38 | 5 of 69 | **+0.033** | **0.287** |
| All 41 recordings | 29 of 162 | 5 of 344 | +0.164 | not run |

- **No same-role pair starts within 2 s.** One voice does not overlap itself. The close pairs studied in [W03](../../discoveries/paired-starts.md) and [#81](https://github.com/DenisSergeevitch/whales2human/pull/81) therefore have no same-role comparison at all.
- **Time apart does not explain the gap.** It is positive in both bands that hold both kinds of pair.
- **Rotation is the harder null and the result is weaker under it.** Moving labels along the calls keeps runs of one voice together and gives gaps of +0.063 to +0.387, p = 0.015 by 10,000 draws. Counting every joint rotation of the four recordings exactly, **2,024 of 135,240** reach the observed gap, p = 0.0150. The exact count was added after the planned count. On 1 April the two labels alternate, so every rotation there still leaves a positive gap, +0.14 to +0.73.
- **Corrected after an automated review of this PR.** The script first drew only non-zero rotation steps and reported p = 0.0006. That left out every alignment in which a recording stays as observed. The plan said "a random step". Zero steps are now drawn too.
- **Without role 1 too few pairs remain.** The separating recording carries role 1 on one tag for every call, as a wearer's own calls would.

## Added after counting

Four additions came after the planned count and are not part of the rule. The first is the motion allowance above, added at the track owner's request. The second is the exact count of rotations in the planned checks. The third is the listing by label above, added after the maintainer's review. The fourth is a finer contrast of 0.5 ms, which gives 20 of 41 recordings a pair above the threshold. Pooled, 57 of 134 different-role pairs against 36 of 219 same-role pairs are separated, a gap of +0.261, p = 0.0001.

| Date | Recordings with contrast | Different roles, separated | Same role, separated | Gap |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 1 | 2 of 2 | 4 of 11 | +0.636 |
| 2015-03-19 | 2 | 1 of 1 | 1 of 3 | +0.667 |
| 2015-03-31 | 10 | 15 of 73 | 21 of 131 | +0.045 |
| 2015-04-01 | 5 | 39 of 58 | 7 of 64 | +0.563 |
| 2016-05-12 | 2 | 0 of 0 | 3 of 10 | undefined |

Without 1 April the gap is +0.050, p = 0.10. The finer rule repeats the planned picture. 1 April carries the relation across five recordings, and 31 March shows none across ten.

## How this differs from earlier checks

- **[#14](https://github.com/DenisSergeevitch/whales2human/pull/14), merged.** For nearby calls credited to opposite wearers, the [paired descent page](paired-descent.md) found the expected sign of the arrival offset in 10 of 11 comparisons on 29 April 2014, 3 of 3 on 19 March 2015 and 3 of 3 on 31 March 2015, the last with margins of 0.2 to 0.5 ms. That is a sign for wearer credits on three dates, with no same-role comparison and no null. This audit takes every role contrast, compares it with same-role pairs and shuffled labels, and adds 1 April 2015, the date that carries the result. If role 1 marks the wearer, the decisive recording is the same opposite-wearer comparison on a fourth date.
- **[#21](https://github.com/DenisSergeevitch/whales2human/pull/21), [#66](https://github.com/DenisSergeevitch/whales2human/pull/66) and [#158](https://github.com/DenisSergeevitch/whales2human/pull/158)** compare role numbers with each other across tags or over time. #158 left 1 conflict in 76 strict checks. They ask whether labels agree with labels.
- **[#71](https://github.com/DenisSergeevitch/whales2human/pull/71), [#176](https://github.com/DenisSergeevitch/whales2human/pull/176) and [#192](https://github.com/DenisSergeevitch/whales2human/pull/192)** compare roles with pulse spacing inside clicks, which belongs to the animal. Arrival difference belongs to the positions.
- **[#297](https://github.com/DenisSergeevitch/whales2human/pull/297)** noted after scoring that calls credited to opposite wearers reached the tags with almost the same delay. The 99 different-role pairs without contrast are that observation under a fixed rule.
- **[#389](https://github.com/DenisSergeevitch/whales2human/pull/389)** compared relative loudness with the arrival delay between two tags and found that design untestable on these recordings. It does not use role labels.
- **[#81](https://github.com/DenisSergeevitch/whales2human/pull/81)** found one pair clearing the motion allowance among 37 close pairs. Under the same allowance this audit finds that pair and no other among 526.

## How the plan's wording was read

The second implementation worked from the plan alone and reported three places where the text allowed two readings. None of those readings was changed after counting. The rotation step and tag motion are listed with them.

- **"Ten pairs of each kind"** was read as different-role and same-role pairs, the two kinds in the score. If mixed pairs were a third kind, no date would have ten of each and the rule would return inconclusive.
- **"No separated pair of any kind"** was read over qualifying pairs within 10 s. By the second implementation's count, taking any two calls of a recording would add five recordings and give 29 of 70 against 5 of 120, a gap of +0.373.
- **"A random step"** in the rotation check was first coded as a non-zero step. It now includes zero, which moved p from 0.0006 to 0.015.
- **Tag motion** was left to the comparison with same-role pairs. The plan named drift as a rival but wrote no allowance for it. The stricter allowance of #81 is applied above, after counting.
- **The planned checks** redraw the recordings with contrast for each rule. The second implementation also kept the original four, and every defined gap stayed positive.

## Verification and next test

Claude Code wrote the plan, the script and this report. A second implementation, written from the [plan as committed](https://github.com/gulldan/whales2human/blob/693e62a/theories/current/role-arrival.md) without reading the script, used exact decimal arithmetic and its own matching code. It recovered all 319 shared calls with arrival differences equal to within rounding error, all 41 recordings and **all 526 pairs with the same contrast and label**. It also matched the thresholds, windows, bands, adjacent calls, median over clicks, left-out dates and role 1 check, the five same-role pairs and each condition of the rule. It did not run the looser copy rule or the rotation, which the plan described too loosely to rebuild. The motion allowance came later. Applied to the second implementation's pair list with start times read from the source table, it leaves the same single pair. Its own 10,000 shuffles gave p = 0.0001 against 0.0002 here. It is not in the tree. The script's `--pairs` option regenerates the list for anyone repeating the comparison. Both check arithmetic on the same annotations. Neither is a replication.

The strongest limitation is that the result rests on one recording and, if role 1 marks the wearer, on the two tag wearers. The planned rule also assumed the tags stayed put between two calls: with the allowance of #81 for tag motion, one pair of 526 remains, though the two clusters held within 0.6 ms for 31 s. Beyond that, an arrival difference limits a source to a surface and cannot say which whale called, and equal differences show nothing.

The next decisive evidence is independent localization of the same calls on an array or a towed pair with known spacing, with caller assignments made blind to it. On these tags, pulse spacing as in [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) could be compared with arrival difference on the 99 different-role pairs that showed no contrast.

[Counts per recording](../../experiments/role-arrival-recordings.csv) · [Log](../../LOG.md) · [Credits](../../SOURCES.md)

## What had been seen before the plan

**Exploratory.** A retrospective audit of labels, with no recipient, behavior, forecast or horizon. It uses recordings this track has already examined and adds no independent encounter.

Already seen before this plan:

- The 37 close pairs of [PR #81](https://github.com/DenisSergeevitch/whales2human/pull/81). Both tags gave different roles in all 37. The two lags agreed within 1 ms in 30.
- An earlier working session for the same owner printed the arrival difference of **every shared call**, per recording, with its role on each tag. No share, threshold or null below was computed from that listing, but the rule was written knowing the 30 of 37.
- The exploratory note in [#297](https://github.com/DenisSergeevitch/whales2human/pull/297) that calls credited to opposite wearers reached the tags with almost the same delay.
- For this plan only column names, recording identifiers, role value counts and the number of decimals in the start times were read.
- Added to this list after scoring: the pulse-spacing check on the same 37 pairs in [#81](https://github.com/DenisSergeevitch/whales2human/pull/81), where 21 pass its two-view rule, and the `audit()` output of `two_tag_order.py` had also been read before the plan. The sign diagnostic of [#14](https://github.com/DenisSergeevitch/whales2human/pull/14) and the label check of [#158](https://github.com/DenisSergeevitch/whales2human/pull/158) were read only afterwards.

Thresholds come from earlier pages and were not tuned: 2 ms is the source screen of #81, 10 s the reply window of [#35](https://github.com/DenisSergeevitch/whales2human/pull/35).

## Rules fixed before counting

Unchanged from the [plan committed at 693e62a](https://github.com/gulldan/whales2human/blob/693e62a/theories/current/role-arrival.md), before the script existed. Its line on recordings with no contrast offers close tags or one path difference as the reasons. The sections above correct that: such recordings show nothing.

**Input.** [S01](../../SOURCES.md#s01-dominica-dialogues) at SHA-256 `1856c8bf…5da2`. Row numbers count the header as row one. Tag is the first six characters of `REC`. Role is `Whale`, start is `TsTo`, gaps are `ICI1` to `ICI(nClicks−1)`.

**Shared calls**, exactly as `load()` and `copies()` in [two_tag_order.py](../../experiments/two_tag_order.py). For two tags with the same three-digit day code, A first in alphabetical order:

1. A candidate is a row on A and a row on B with the same number of clicks, at least four, and every gap differing by less than 1 ms.
2. Round start B minus start A to the nearest second for every candidate. The offset is the most frequent value. Require five candidates there.
3. Keep candidates within 1.5 s of the offset. Drop any whose A row or B row occurs in more than one kept candidate.
4. Each remaining candidate is one shared call. Its arrival difference is `d` = start B − start A − offset. The two views count once.

**Recording.** The pair of full `REC` values of a shared call, one per tag. The absolute `d` jumps between files, so calls are compared only inside one recording.

**Qualifying pair.** Two shared calls of one recording whose starts on A are at most **10 s** apart. Excluded as a possible second path: equal click counts, every gap on A within 2 ms and starts on A within 1.5 s.

**Arrival contrast.** |d₁ − d₂| rounded to 0.1 ms, the resolution of the tabulated starts. A pair is **separated** above **2.0 ms**, about 3 m of path difference.

**Role contrast.** Role numbers are local to a tag, so compare them tag by tag. **Different**: the roles differ on A and on B. **Same**: equal on both. **Mixed**: the tags disagree. Mixed pairs are counted and shown but enter neither share.

**No contrast.** A recording with no separated pair of any kind cannot tell anything. Its tags are too close together, or its sources lie at one path difference. These recordings are counted and reported. The primary score uses the others, called informative.

**Score.** Over informative recordings pooled, **D** = separated ÷ all different-role pairs, **S** = the same for same-role pairs, **G = D − S**. Also by date, by recording, and for the three development dates (2014-04-29, 2015-03-19, 2015-03-31) and the two [already spent](../../experiments/README.md#which-recordings-count) later dates (2015-04-01, 2016-05-12) separately. Nothing is fitted.

**Null.** Inside each recording, shuffle which shared call carries which pair of labels (role on A, role on B), keeping every start and every `d`. This keeps each recording's rhythm, its label counts and the agreement between tags. The set of informative recordings does not depend on labels and stays fixed. 10,000 shuffles, `random.Random(20261221)`. p = (1 + shuffles with G at least the observed) ÷ 10,001. A shuffle that empties a group counts as at least the observed. Report the null mean of D beside D.

### Decision

| Verdict | Requires |
| --- | --- |
| **Roles track arrival difference** | G ≥ 0.20, p < 0.01, and G > 0 on every date with at least 10 pairs of each kind, with at least two such dates |
| **Roles do not track arrival difference** | G < 0.10 and p > 0.05, at least 10% of all qualifying pairs in informative recordings separated, G < 0.10 after leaving out each date in turn, and informative recordings on at least two dates |
| **Inconclusive** | Anything else. Always when fewer than 20 different-role or 20 same-role pairs sit in informative recordings |

Neither conclusive verdict is allowed if more than 10% of shared calls have click-by-click arrival differences spanning over 1 ms. For each click take its time on B minus its time on A, with click times built from the start and the gaps. The span is the largest minus the smallest of these in one call. Above that share the marks are too coarse for a 2 ms rule.

**What counts against the idea that a role is one place:** a same-role pair separated by more than 2 ms inside 10 s. Every such pair will be listed with its source rows. **What cannot count:** a different-role pair with equal arrival differences, for the reason above. Only the shares against the shuffle speak to that.

**Strongest rival for a null result:** geometry. With tags a few metres apart no label could separate. The no-contrast count and the 10% rule address it. **Second rival:** one animal's own calls are further apart in time than two animals' calls, so slow drift of `d` would raise S. The time bands below address it. Drift pushes against a positive result, so it cannot create one.

### Planned checks, reported whatever they show

1. Thresholds 1 ms and 5 ms. Windows 1.5 s, 5 s and 30 s.
2. Bands of separation on A: under 2 s, 2 to 5 s, 5 to 10 s.
3. Adjacent calls only, with no other shared call of that recording starting between them on A.
4. `d` from the median over clicks of click time B minus click time A, minus the offset.
5. The looser copy rule of #81: 2 ms, ambiguous rows resolved best match first.
6. Rotation instead of shuffle: move each recording's label sequence along its calls by a random step.
7. Each date left out. All recordings, including those with no contrast.
8. Pairs where neither call has role 1 on either tag, since a wearer's own call is the easiest to separate.

These checks cannot change the verdict. A changed rule after counting will be labelled as such and the planned count kept.

[Pulse timing in #1293](../../experiments/braided-retiming.md) checks alternative marks in this recording. A 1.14 ms advance fits the April 1 delays while retaining 24/25 separations above 2 ms (23/25 rounded). A 2.75 ms advance removes all 25 but breaks the preceding recording. The original marks are unchanged.
