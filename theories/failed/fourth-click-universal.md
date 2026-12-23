# A faster fourth click can go with a shorter call

**The broader version of [W04](../../discoveries/fourth-click.md) failed.** During the [2023 birth encounter](../../SOURCES.md#s05-birth-encounter), the sharper acceleration belonged to the longer call in **78.54%** of comparisons inside W04’s opening limits. Across all comparable openings it earned **25.25%**. The direction also reversed on **39 of 50** dates in the Pacific group labeled REG.

Take two calls with similar first and second gaps. Divide each third gap by the mean of its first two. A smaller ratio, R, means the whale sped up more or slowed down less. In recording CETI23-277 the five-click call at data row 1 has R = 0.546. The eight-click call at row 109 has R = 0.685. Picking the smaller ratio picks the shorter call.

## Three different questions

1. **Original W04.** Require the first two gaps to be at least 220 ms each and the third to be at least 15 ms but below 160 ms. Compare sharp calls (R below one third) with up to three similar mild calls. At the birth, 10 of 21 matched sharp calls reached seven clicks against 1.67 expected. This comparison still reproduces.
2. **Continuous ranking inside those limits.** Pair one annotation of at least seven clicks with one of four to six. Both must pass the timing limits. At the birth the lower R earned 1,610 credits in 2,050 pairs.
3. **The failed extension.** Remove the timing limits and keep the same ranking rule. Of 93,980 birth pairs, 23,727 favored the longer call, 70,251 favored the shorter and two tied. The 91,930 pairs outside the restricted comparison scored 24.06%. Only one REG pair had both openings inside the limits. REG therefore tells us very little about original W04.

R uses only the first four clicks. We use the eventual lengths to form opposing pairs, so these are **retrospective rankings**. They do not estimate the chance that any one new call will reach seven clicks. One half is the reference for an even split.

## Where the rule worked and failed

Match within source and date, and within the same clan label where supplied. For each of the first two gaps, the larger value may be at most 1.15 times the smaller. Use all qualifying pairs. Give a tie half credit and average first within date, then equally over dates with pairs. The last column applies the same scoring to the shorter third gap alone.

| Sample | Eligible calls | Matched long + short | Unmatched | Pairs | Dates with pairs / eligible dates | R (95% interval) | Gap three |
|---|---:|---:|---:|---:|---:|---:|---:|
| [S01 development](../../SOURCES.md#s01-dominica-dialogues) | 2,437 | 103 + 1,332 | 1,002 | 5,734 | 5/7 | .844 (.701–.948) | .836 |
| S01 2005–2012 | 4,884 | 357 + 1,298 | 3,229 | 5,103 | 28/83 | .660 (.542–.774) | .642 |
| S01 April 12, 2016 | 126 | 2 + 77 | 47 | 77 | 1/1 | .727 | .494 |
| [S02 Pacific](../../SOURCES.md#s02-pacific-codas) | 20,099 | 4,817 + 8,331 | 6,951 | 70,445 | 188/244 | .577 (.542–.612) | .589 |
| S02 REG | 8,224 | 2,656 + 4,398 | 1,170 | 51,791 | 50/50 | .422 (.388–.457) | .485 |
| S02 six other named clans | 11,343 | 2,063 + 3,849 | 5,431 | 18,408 | 120/144 | .638 (.592–.680) | .636 |
| [S03 Galápagos](../../SOURCES.md#s03-galapagos-codas) | 563 | 33 + 39 | 491 | 50 | 13/23 | .728 (.516–.901) | .766 |
| [S05 birth](../../SOURCES.md#s05-birth-encounter) | 5,695 | 284 + 5,098 | 313 | 93,980 | 1/1 | .252 | .224 |

The Pacific total includes unknown clan labels grouped together. REG and the other named clans are subsets. S02 also includes Galápagos recordings. We make no claim that these archives are independent. The 95% intervals resample informative dates with replacement 10,000 times (seed 404). They describe variation across these dates. Animals and encounters can recur. A single date has no between-date interval. April 12 contributes only 56 wins in 77 pairs from two long calls. Three other 2016 dates overlap [F04](dive-state.md) and are excluded. See the [plan and corrections](../../experiments/fourth-extension-plan.md).

### Two ways the ranking breaks

**Birth.** Five-click annotations supply 86,788 of the 93,980 pairs. Removing those peers after scoring raises the result to .571. The 17 recording segments cover **one encounter**. Comparing only within segments gives .204 over 7,862 pairs. Removing each segment in turn gives .230–.285. Keeping one copy of each exact gap sequence gives .253. Equal weight for each participating long call gives .397, and for each short call .391. Pair reuse amplifies the reversal.

**REG.** On January 23, 1987 the seven-click call at Pacific data row 21 has R = .993 against .987 for the five-click call at row 38. Across dates, normalizing gap three lowers the score by 6.33 percentage points relative to the raw gap (paired date interval −9.69 to −3.35). Removing each date in turn gives .413–.426. Equal weight per long or short call gives .438 and .426.

Five-click type `51` supplies 20,449 REG pairs. Its comparisons account for 6.80 of the 7.82 percentage points below half. To calculate that contribution, sum half minus each pair’s credit for this type, divide by **all** pairs that date and average over dates. Long types `71`, `81` and `92` against `51` contribute 3.54, 1.93 and 0.79 points respectively. Recomputing the score without `51` gives .506 on 50 dates. These labels describe the mix of calls after scoring. They use later clicks and cannot guide a forecast at click four.

## What the annotations leave open

- **Assignment.** S01 uses only 13 development tags on seven dates. Remove both sides of same-day, different-tag, equal-length matches with every gap differing by less than 2 ms (538 rows). This conservative check can remove similar calls from different whales. On these inputs, the sharp/mild replay gives **24/57 vs 7 expected** in development. Published W04 gives **30/63 vs 7.67** with its own disputed-credit handling and a [WhAM reconstruction](../../SOURCES.md#s07-wham-clips) for row 110. The original assignments and pair list are unavailable here. Resolve the competing waveform readings and row matches before revising W04.
- **Boundaries.** Strip trailing padding and exclude internal nonpositive intervals. Three birth rows have extra values beyond gap 39. All already reach seven. Omitting them and calls with any gap below 15 ms gives .252 at the birth and .422 in REG. This sensitivity check cannot detect a missing continuation, an echo or merged voices. We did not inspect waveforms or verify recording coverage beyond each marked end.
- **Scope.** These are previously inspected collections. The scores describe how annotations end. They do not establish a difference caused by clan membership, a role for a listener, or a meaning for the sound.

**Next test.** On new encounters, freeze the opening restrictions first. Have independent annotators mark continuous audio blind to R and prior endpoints, verify enough follow-up to detect further clicks, and flag competing source assignments. Compare R with the raw third gap on identical pairs by encounter. Do not rotate Pacific rows as though file order were a clock.

[Replay and daily counts](../../experiments/README.md#fourth-click-extension) · [Boundary question](../current/endings.md) · [Failed theories](README.md)
