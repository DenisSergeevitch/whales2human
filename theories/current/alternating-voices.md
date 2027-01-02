# T-176 · Do the same two voices alternate?

**In 17 of 75 comparable sequences the pulse intervals supported A-B-A-B. Neither other pairing passed in any of the 75.** In 36 sequences a repeated role had widely different pulse intervals. In 22 more the pattern was unresolved. The comparison favors the recorded grouping, but individual identities remain open.

**Table errors (added by [#748](https://github.com/DenisSergeevitch/whales2human/pull/748), corrected 2026-12-22 after review).** A blind check against tag audio found about 22.5 % of S19A pulse intervals of other whales' codas wrong on sw061b, almost all too low and at 2.72 ms or below ([audit](audio-ipi.md#what-depends-on-non-wearer-table-ipis)). With errors tied to the table value as measured, about 17 of these 75 windows would contain at least one wrong value even if every role were consistent, 11 of them among the 36 that disagreed within a role. Table errors therefore explain only part of the 36. With values perturbed by that profile, A-B-A-B keeps a median of 14 of 75, and another pairing passes in 22 of 500 draws, never in more than one window. The first version of this note used a uniform error model, an unrealistic worst case, and said that most of the 36 could come from table errors; that is withdrawn.

## What the microphone can tell us

A coda is a short series of clicks. [PR #24](https://github.com/DenisSergeevitch/whales2human/pull/24) compared the time **between clicks** across four consecutive codas labelled A, B, A, B. Here we check the labels using pulse spacing **within a click** (IPI). A similar spacing can recur across an animal's calls. Different animals can have similar values, and two receivers can measure the same call differently.

The [plan](../../experiments/alternating-voices-plan.md) was fixed after seeing #24's errors and the number of available matches, before comparing pulse intervals. This is a retrospective check on the same recordings. The fourth coda and later clicks never determine which forecasts were issued.

**One example that fits.** In [S01](../../SOURCES.md#s01-dominica-dialogues) rows 209-212 the median IPIs were 3.1000, 2.6583, 3.0917 and 2.6583 ms. Both repeated roles matched closely. Even the closest cross-role pair differed by over 0.43 ms.

**One disagreement.** Rows 62-65 gave 2.0250, 3.0667, 3.1583 and 3.0667 ms. The two B medians agreed. The two A medians differed by 1.1333 ms. That is a reason to inspect the recording. It cannot settle whether the source, path, pulse measurement or annotation changed. Row numbers start at 1 after the header.

## How the comparison works

The [replay](../../experiments/alternating_voices.py) rebuilds all 144 scored sequences from Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) using the click-two correction from #24. It checks the digest of the full set of four-row IDs before joining Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment). There is one tag per development date. The six later dates are excluded. April 24, 2014 had no scored sequence.

For each of the four codas require one exact match on REC and decimal start time, then equal click count and every inter-click gap. In 61 windows a start lacked a match, seven more failed the count check and one failed the gap check. No other window failed due to duplicate keys or insufficient IPI values. **The review example in #24, rows 108-111, is the gap mismatch.** In row 109, for example, ICI10 is 0.0988974 s in S01 and zero in S19A. The S01 timing regression still stands. We abstain on its voice assignment.

Take the median of at least three finite positive IPI values per coda, excluding 65535 as in [#71](https://github.com/DenisSergeevitch/whales2human/pull/71). Following the bands used in [#77](https://github.com/DenisSergeevitch/whales2human/pull/77), require both within-pair differences to be at most 0.05 ms and all four cross-pair differences to exceed 0.10 ms. Apply exactly that test to all three ways of partitioning the same four codas.

| Grouping | Positions paired | Windows supported |
| --- | --- | ---: |
| A-B-A-B as recorded | 1 with 3, 2 with 4 | 17/75 |
| A-A-B-B | 1 with 2, 3 with 4 | 0/75 |
| A-B-B-A | 1 with 4, 2 with 3 | 0/75 |

A disagreement means at least one repeated role differed by more than 0.10 ms. Everything else without support is unresolved. A close cross-role match alone does not demonstrate a single animal. The controls preserve the four measurements, but they change the time between paired calls. They are comparisons of grouping, not a randomization test.

| Development date | #24 scored | Matched | A-B-A-B supported | Disagreement | Unresolved |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 10 | 9 | 2 | 2 | 5 |
| 2014-04-24 | 0 | 0 | 0 | 0 | 0 |
| 2014-04-29 | 2 | 2 | 1 | 1 | 0 |
| 2015-03-02 | 86 | 24 | 2 | 17 | 5 |
| 2015-03-19 | 15 | 14 | 2 | 10 | 2 |
| 2015-03-26 | 22 | 18 | 6 | 5 | 7 |
| 2015-03-31 | 9 | 8 | 4 | 1 | 3 |
| **Total** | **144** | **75** | **17** | **36** | **22** |

The 75 matched windows use 195 distinct codas in 26 REC labels. A was within 0.05 ms in 51 windows and above 0.10 ms in 16. B was within 0.05 ms in 47 and above 0.10 ms in 20. The 36 disagreements involve 27 distinct repeated pairs because neighboring windows share calls. The largest date supplies 62 of the 69 unmatched windows. Coverage is uneven.

## Does the result depend on the measurement?

The planned criterion required beating both alternatives with equal weight per date and after dropping any one date, with at least three dates. Both controls scored zero throughout. The ranges below show the advantage in percentage points after deleting one date at a time. They are sensitivity checks, not confidence intervals.

| Measurement | Supported | Equal-date support | Delete-one-date advantage over either control |
| --- | ---: | ---: | ---: |
| Full median, all matched windows | 17/75 | 29.70% | 25.63 to 33.97 |
| Full median, same 48 as next row | 14/48 | 41.05% | 29.26 to 46.76 |
| First three, same 48 | 18/48 | 47.60% | 37.12 to 54.26 |
| No coda reused, full median, post hoc | 13/44 | 31.71% | 28.05 to 34.71 |
| All four codas separate in time, post hoc | 9/49 | 28.96% | 19.75 to 32.94 |

The first-three check uses exactly IPI1-3, each 1-7 ms with a range at most 0.30 ms, following [#85](https://github.com/DenisSergeevitch/whales2human/pull/85). It excluded 27 matched windows. Both measurements met the planned criterion on the 48 remaining windows. One date had only a single window there.

**Individual classifications changed.** Of those 48, 13 passed both ways, five passed only with the first three and one passed only with the full median. One other window changed from unresolved to disagreement. In rows 1709-1712, the two A medians differed by 0.0333 ms using all pulses and by 0.1333 ms using the first three. The aggregate comparison survived a change that reversed this individual reading.

After scoring, we also kept the earliest matched window in each REC and skipped later windows sharing any already retained coda, in order of cue time. This left 44 windows, including 13 supported, 17 disagreements and 14 unresolved. Avoiding repeated calls does not make windows independent encounters.

The controls face a further disadvantage. A-A-B-B would group overlapping calls under one role in 24 windows, A-B-B-A in two, and A-B-A-B in none. In a separate post hoc check, require each of the first three codas to have its last click strictly before the next onset, using all annotated gaps. This leaves 49 windows with nine supporting A-B-A-B, zero for either control, 28 disagreements and 12 unresolved. This full-duration check applies only to the retrospective grouping comparison. It changes no forecast in #24.

## What happens to the timing result in #24?

Lower mean absolute log error is better. Average within date first, then weight each represented date equally. The final column is the current midpoint error minus the B-only error after deleting one date. Positive favors repeating B.

| Subset | Windows | Dates | Repeat B | Midpoint with current A | Midpoint with earlier A | B advantage, date deletions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original corrected sample | 144 | 6 | 0.08864 | 0.23519 | 0.26156 | 0.10993 to 0.17146 |
| Matched | 75 | 6 | 0.08843 | 0.24450 | 0.26450 | 0.10793 to 0.19669 |
| Unmatched | 69 | 5 | 0.13360 | 0.34026 | 0.39498 | 0.01107 to 0.28307 |
| A-B-A-B supported, full median | 17 | 6 | 0.04084 | 0.12170 | 0.12309 | 0.04384 to 0.11382 |

On the 17 supported windows (61 distinct codas, 11 REC labels), B beat the current midpoint in 12 individual cases and on five of six dates. **On March 19 the ranking reversed.** Across two windows the current midpoint gave 0.02148 versus 0.10545 for B. B retained the advantage on average and in every date deletion. Comparing errors across subsets cannot establish that filtering improves a live forecast. The grouping test requires future measurements.

*Added 2 January 2027 by @sergey-nechaev ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):* with [the joined codas of S19A cut apart at the starts that S01 has](../../experiments/s19a-rows/README.md) 19 windows are supported (69 codas, 13 REC labels). B beats the current midpoint in 14 of them and on all six dates: with a third window 19 March gives 0.0911 for B against 0.3648. With every click listed once, and with the starts that the gaps of S19A give, 19 March stays reversed. With those starts dropping 19 March also reverses B's advantage in the unmatched subset (−0.0029). With the starts of S01 all 58 unmatched windows are of 2 March, so dropping that date leaves no estimate ([found by @Doma-Sapiens](https://github.com/DenisSergeevitch/whales2human/pull/5696#issuecomment-8306310158)).

## What would settle the attribution question?

The 17 supported sequences are consistent with alternating acoustic sources. Similar pulse spacings, multipath, inconsistent measurements and unknown use of acoustic cues in the original attribution prevent an identity claim. [#158](https://github.com/DenisSergeevitch/whales2human/pull/158) asks about changing senders. Here we compare both repeated roles and the two other groupings on the fixed #24 sample. No claim about hearing, intention or a joint switch follows.

On new encounters, assign callers blind to pulse spacing and timing using synchronized tags or localized waveforms. Check the same rule against known repeats and known switches on each receiver. If the rule fails to separate them, retire it as an attribution check even if it favors A-B-A-B here.

[Replay and inputs](../../experiments/README.md#alternating-voices) · [Plan](../../experiments/alternating-voices-plan.md) · [PR #176](https://github.com/DenisSergeevitch/whales2human/pull/176) · [T02](shared-rhythm.md)
