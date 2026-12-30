# T-269 · Give each marked reply equal weight

2026-12-29 · @SeiOkami with OpenAI Codex · [#4642](https://github.com/DenisSergeevitch/whales2human/pull/4642) · Reused S01 annotations.

**Equal reply weights did not halve the original tempo gain.** The same forecasts gained +0.01114 instead of +0.01282 on seven development dates and +0.00530 instead of +0.00670 on six later dates. Both gains are differences in mean squared log-gap error. Adding recent common tempo to both models gave a much smaller development gain and a small later loss under either set of weights. This is a descriptive audit of [T-269](../../theories/current/tempo-following.md), whose conclusion about tempo following remains open.

## One target after several cues

T-269 forecasts the tempo of the first marked different role starting within ten seconds of a cue's end, conditional on that start. The baseline uses the putative recipient's previous tempo, recent counts, the elapsed time since another role started and the gap to the marked next onset. The cue model adds the caller's tempo. We fit both models on other development dates for each development fold, and on all development dates for the later panel.

We score the same two predictions under two weightings. With one weight per cue, a reply targeted by four cues contributes four times. With one weight per reply, each of those four cue errors contributes a quarter of that reply's total. We average recording dates equally in both cases. Weighting is an evaluation operation. The number of later pairings does not enter the fitted models or predictions. [Frozen plan](https://github.com/SeiOkami/whales2human/blob/43ac4636e17ccfda0e56434ecdad1974919a3e29/experiments/recheck-reply-target-weighting/plan.md).

## Counts and errors

Of 2,491 development cues, 7 failed gap validity, 1,222 had another role overlapping, 569 had no qualifying start and 134 lacked a valid selected reply or its history. Of 592 later cues, those counts were 1, 228, 168 and 32. The eligible opportunities were 559 cues for 467 marked replies and 163 cues for 148 marked replies, respectively. A total of 174/559 development cues and 28/163 later cues pointed to replies targeted by multiple cues. The maximum multiplicities were four and three. Both evaluation weights were exactly equal on 7 April 2015 and 13 May 2016. There were 238/559 and 65/163 primary cue forecasts with zero gain or a loss.

| Date | Cues | Replies | Cues to shared replies | Max. cues per reply | Gain per cue | Gain per reply |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 26 | 22 | 8 | 2 | +0.025943 | +0.037877 |
| 2014-04-24 | 9 | 8 | 2 | 2 | +0.012754 | +0.012903 |
| 2014-04-29 | 8 | 7 | 2 | 2 | +0.040753 | +0.019761 |
| 2015-03-02 | 336 | 281 | 102 | 4 | +0.005425 | +0.001901 |
| 2015-03-19 | 46 | 39 | 14 | 2 | +0.001012 | +0.000616 |
| 2015-03-26 | 88 | 72 | 30 | 3 | +0.000949 | +0.002273 |
| 2015-03-31 | 46 | 38 | 16 | 2 | +0.002914 | +0.002676 |
| 2015-04-01 | 41 | 38 | 6 | 2 | +0.029497 | +0.028766 |
| 2015-04-07 | 10 | 10 | 0 | 1 | +0.020458 | +0.020458 |
| 2015-04-10 | 53 | 47 | 11 | 3 | +0.016943 | +0.015621 |
| 2016-04-24 | 15 | 14 | 2 | 2 | +0.026933 | +0.018644 |
| 2016-05-12 | 32 | 27 | 9 | 3 | −0.025639 | −0.023682 |
| 2016-05-13 | 12 | 12 | 0 | 1 | −0.027981 | −0.027981 |

| Comparison | Panel | Cue-weighted baseline → cue model | Reply-weighted baseline → cue model | Gain per cue | Gain per reply |
| --- | --- | ---: | ---: | ---: | ---: |
| Primary | Development | 0.190005 → 0.177184 | 0.150348 → 0.139204 | +0.012822 | +0.011144 |
| Primary | Later | 0.148587 → 0.141886 | 0.129816 → 0.124512 | +0.006702 | +0.005304 |
| Shared history | Development | 0.172506 → 0.172094 | 0.134700 → 0.134271 | +0.000412 | +0.000430 |
| Shared history | Later | 0.132617 → 0.132947 | 0.118419 → 0.118692 | −0.000330 | −0.000274 |
| Omit 2 March from fitting and scoring | Development | 0.207005 → 0.193084 | 0.158803 → 0.148064 | +0.013921 | +0.010739 |
| Omit 2 March from fitting | Later | 0.141044 → 0.142565 | 0.123545 → 0.126356 | −0.001522 | −0.002811 |

Under reply weighting the primary gain retained 87% of the cue-weighted gain on development dates and 79% on later dates. Both panels retained more than the planned half-gain cutoff. At the individual-date level, retention was below half on 29 April 2014 (48.5%, +0.01976 per reply versus +0.04075 per cue) and 2 March 2015 (35.0%, +0.00190 versus +0.00543). Removing 2 March from the development fits led to a loss on later dates with either evaluation unit. Omitting one scored date at a time without refitting, the primary gain per cue ranged from +0.00817 to +0.01480 in development and +0.00214 to +0.01364 later. Corresponding reply-weighted ranges were +0.00669 to +0.01290 and +0.00061 to +0.01196. These are influence checks on reused data.

**Correction, 2026-12-29.** [@DenisSergeevitch's review](https://github.com/DenisSergeevitch/whales2human/pull/4642#pullrequestreview-6541534604) identified 29 April 2014 as a second date below half. The independent replay confirmed both dates. The panel-level retention estimates are 87% and 79%, both above the planned cutoff.

This audit shares the S01 dates of [#3026](https://github.com/DenisSergeevitch/whales2human/pull/3026), which checked timing feasibility after moving cue tempos. We retain the original times and cue values. T-269's forecasts condition on the existence of a marked reply and use its local role at onset. A row ID cannot establish an animal's identity or whether it heard the cue. A decisive later comparison would use newly recorded exchanges with localized callers, continuous annotation and a prospectively fixed evaluation unit and shared-pace baseline.

## Post hoc check for tag release on 16 April 2014

29 December 2026. Following [@egbred’s audit in #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389), we ended sw106a at 30,625 s for all roles. We kept the prefix of each REC and the original pairs and predictors, without joining sequences. Both ends of 12 of this date's 26 original pairs fell after the cutoff. The remaining 14 cues target 11 distinct replies, down from 22. We refitted the same models on the reduced development rows.

| Comparison | Panel | Cues / replies after cutoff | Original gain per cue / reply | Gain per cue / reply after cutoff |
| --- | --- | ---: | ---: | ---: |
| Primary | Development | 547 / 456 | +0.012822 / +0.011144 | +0.010995 / +0.010125 |
| Primary | Later | 163 / 148 | +0.006702 / +0.005304 | +0.009362 / +0.007854 |
| Shared history | Development | 547 / 456 | +0.000412 / +0.000430 | +0.000635 / +0.000624 |
| Shared history | Later | 163 / 148 | −0.000330 / −0.000274 | −0.000156 / −0.000107 |

Reply weighting retained 92.1% and 83.9% of the primary gains after the cutoff, both above half. The later shared-history comparison still favored the baseline under both weights. Replay with the pinned CSV from the repository root.

```sh
python -I -B experiments/recheck-reply-target-weighting/tagoff.py S01.csv
```

Expect `sw106a: 59 marks removed; 26/22 -> 14/11 cues/replies` and `Independent cutoff roster and loss checks passed`.

## Replay

Use Python 3.10+ and the standard library. Substitute the path of the [ledger-pinned S01 CSV](../../SOURCES.md#s01-dominica-dialogues) for S01.csv. There are no manual decisions. Sharma et al., Project CETI, Gero and the Dominica Sperm Whale Project supplied the observations and annotations. The plan lists the exact version and terms.

```sh
python -I experiments/recheck-reply-target-weighting/score.py S01.csv
python -I experiments/recheck-reply-target-weighting/check.py S01.csv
```

Expect `Independent roster and per-date loss checks passed` and `Checked 3083 cue rows`. The checker independently picks the target and history by source row, uses Cholesky factorization and applies inverse multiplicity per cue. Its per-date errors differed by at most 2.78e−16 on Python 3.11.9. The scorer also changes each eligible target's gaps without shifting its start and verifies that the predictors do not change. To write case pointers for exclusions and nonpositive gains, pass `--cases PRIVATE/cases.tsv` to the scorer and keep that output private.
