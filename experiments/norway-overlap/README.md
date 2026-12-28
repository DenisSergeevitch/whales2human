# Only seven separated minutes support the eight-click comparison

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory · [first plan](https://github.com/eugeneasib/whales2human/blob/e9324cd6af17dbe03fad06de45b5fe81e99a2006/experiments/norway-overlap/plan.md) · [secondary plan](addendum.md) · [output](result.txt)

**The planned comparison had to abstain.** Across the four standard Norwegian pairs there were 2,678 simultaneous bins. In 78 a source-range difference implied separation of at least 4 km at some instant. Only **seven** had comparable regular sequences in both click lists. None gave a match. The field-supported pair 241a/b lacked one of the prescribed minute tables. A follow-up on the same recordings recovered a recording-level effect for this pair, but failed the matched-exposure condition.

## What counted

Within each available minute on A look for a sequence of eight marks on each tag. Gaps must be 0.3–2 s and starts at most one second apart. Count the minute once if all seven gaps agree within 5 ms on at least one candidate. Repeat with B's gaps reversed at each possible start. The denominator counts bins with candidate starts before testing their rhythms. One train can reach across bins. Starts are correlated and can extend outside the range-evidence interval.

| Encounter | Simultaneous bins | Bins with candidates | Matched | Reverse |
|---|---:|---:|---:|---:|
| 241a/b, field support | 1,254 | unavailable | — | — |
| 244a/245a, including 62 with separation evidence | 632 | unavailable | — | — |
| 255b/c, separation evidence | 16 | 7 | 0 | 0 |
| 255b/c, other | 476 | 149 | 0 | 0 |
| 259a/b, unknown | 300 | 145 | 0 | 1 |
| 248a/b, two instruments on one animal | 563 | unavailable | — | — |

[The separation audit](../../theories/failed/norway-pair-separation.md) by @antonakulov with Gemini, after [#339](https://github.com/DenisSergeevitch/whales2human/pull/339) and [#164](https://github.com/DenisSergeevitch/whales2human/pull/164), supplies the encounter classifications. Recalculating the strict source-range bounds gave maxima of 23.558 km for 244a/245a and 5.283 km for 255b/c. Even the field-supported pair reaches a 2.036 km lower bound. The running-minimum argument assumes common exposure windows. Nearest minutes can differ by 30 seconds. We cannot infer range at a particular click, continuous distance, acoustic access or a listener from these data. Zero here means no matching **listed** patterns under the rule. There was no 244a click list.

## Follow-up after the coverage failure

S2648R has dives but no minute records for 241b and 248a. After seeing the primary failure, we [recorded the substitution](addendum.md) in local Git before scoring the two pairs. We used their dive clocks, checked pressure against S160W minutes and kept the original cutoffs. The 676 and 316 matched depth checks had median absolute errors of 0.516 and 0.584 m. Shared pressure processing can produce agreement.

- **241a/b** had 66/611 matching minutes (10.8%) against 10/611 reversed (1.6%). Removing each of 34 A dives in turn left an excess of 8.38–9.72 percentage points. This is sensitivity within one encounter. Of 26,806 candidate A starts, 940 matched, against 18 reversed. Median B minus A delay was −0.056 s, with 10th and 90th percentiles −0.600 and +0.308 s. Adding 0.11 s to B gave 68 matched bins and changed the median sign to +0.050 s. Moving B by five seconds either way removed all matches. [T-505](../../theories/current/pressure-time.md) already warns against interpreting the nominal clock as a propagation measurement.
- **Exposure and phase** explain why the raw comparison is inadequate. Only one of 66 matching bins occurred when either tag had a positive exposure proxy. With unequal or unknown phase the field pair had 1/28 versus 0/6 in separated minutes. With equal known phase it had 0/36 versus 0/1. Every reversed count in these cells was zero. The required strict advantage failed. All available measured separation comes from exposure. There is no corresponding baseline control.
- **248a/b**, the same animal, gave 166/375 matching minutes against 112 reversed. Adding one second to B gave 374/375 against 154. This large clock dependence and the high reversed rate make raw coincidence a poor stand-alone proximity test.

The date supplying the apparent excess is the only field-supported example. Removing it leaves no such pair to compare. [T-2648](../../discoveries/click-imprint.md) already found common runs there. This check supplies encounter-wide denominators and exposure overlap. Copies, echoes, unrelated sources and common annotation can all generate matches. A stronger test needs independently timed devices, repeated close and distant encounters with range at the marked times, and separate evidence of who produced and could receive the sound.

## Replay

Use Python 3.12, NumPy 2.3.5, pandas 3.0.1, rdata 1.0.0 and xarray 2025.10.1. Keep source files outside the repository. Let `D` be that directory. Download the following originals without executing any archive code.

- [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller (2025), [Distance matters to sperm whales](https://doi.org/10.1016/j.marpolbul.2025.117742). Save [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) as `Wensveen.RData`. We use UTC, tag, depth and exposure summaries. Article CC BY 4.0, study repository terms unclear. Local use only.
- [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem, Miller and Isojunno, [digital supplement](https://doi.org/10.17605/osf.io/g698z), [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1), 2026 release, CC BY 4.0. We extract dive intervals and pressure minutes. Credit the 3S-2019-OPS field, acoustic and data teams for the shared deployments.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques, [cue-rate supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L69), 2024 revision, Related Files → `clall.txt`. Use elapsed times and depths on the same tags. Separate terms unclear. No detections redistributed.
- [S1006P](../../SOURCES.md#s1006p-norwegian-pair-separation), [T-401](https://github.com/DenisSergeevitch/whales2human/pull/401), 2026, project MIT. This is a prior separation analysis of the same deployments. We use its range logic and encounter evidence. [T-2960](../transit-dive-boundaries/score.py) supplies hash checks, primitive table extraction and the depth screen.

```sh
python -I experiments/norway-overlap/check.py "$D" "$D/clall.txt" .
```

The final argument supplies the project reader. If it changes, point it at the checkout at c8df707ac1229b0bf98614b11d9ed48c404cf089. The script checks LF-normalized reader source and all three file hashes. Codex wrote and ran both analyses. A second scalar search using binary search on starts and direct iteration over gaps, sharing the extracted windows, reproduced all four zero-shift encounter totals for both orders, including the 940 and 18 starts on 241a/b. This checks counting, not the clock convention.
