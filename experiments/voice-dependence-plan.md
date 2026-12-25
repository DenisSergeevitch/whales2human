# Plan · How much dependence between voices do the S01 annotations hold at all?

**Frozen before any statistic below was computed on S01.** Input: [S01](../SOURCES.md#s01-dominica-dialogues), SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. The instrument was built and calibrated on synthetic streams only; its failed versions are listed at the end.

## The question

This repository tests one feature at a time: does this timing, this click count, this pulse shape of one voice predict the next thing another voice does. Each test spends its own false-alarm budget, and [T-955](https://github.com/DenisSergeevitch/whales2human/pull/955) could not say how many alarms to expect across them. Nobody has asked the prior question: **taken all at once, how much dependence between voices is in these annotations beyond what is already on record?**

What is on record is that codas from different voices start within half a second of each other about twice as often as rhythm explains ([#902](https://github.com/DenisSergeevitch/whales2human/pull/902) on S19A, [T-1002](https://github.com/DenisSergeevitch/whales2human/pull/1002) on S01). The primary test here sets that count aside and asks about everything else.

## Design

- **Exchange:** one `REC` of S01 on the seven development dates, keeping the local roles that have at least five codas. Eligible if at least two roles remain and their onsets span at least 30 s. Roles are never matched across `REC`s. The thresholds were chosen from eligibility counts alone (47 exchanges on 7 dates); a 60 s span would have left 37 on 6 dates.
- **Twin:** a copy of the exchange in which the roles are displaced against each other and wrapped. Offsets accumulate over a random role order with one random sign, so every pair of roles is displaced by at least the lower bound. Each role keeps its own rhythm, click counts, durations and activity; only alignment between roles changes. The wrap period is the span plus one median own-role gap. **99 twins** per exchange and family, fixed seed.
- **Two twin families:** *conventional*, displaced by 2–10 s (the null #902 and T-1002 used), and *tight*, displaced by 0.5–2 s.
- **Features of an exchange (18):**
  - the co-onset count: cross-role start pairs less than 0.5 s apart;
  - seven counts of cross-role start pairs by lag: 0.5–1, 1–1.5, 1.5–2, 2–3, 3–4, 4–6, 6–10 s;
  - four counts of one role's start following another role's coda end by 0–0.5, 0.5–1, 1–2, 2–4 s, among pairs whose starts are at least 0.5 s apart;
  - six mark summaries: share with equal click count, mean absolute log duration ratio, mean absolute log tempo ratio, each for co-onset pairs and for cross-role pairs starting 0.5–4 s apart.
- **Score:** each feature of the real exchange is z-scored against its own twins. Leaving one recording date out, each feature's weight is its mean z over its standard deviation across the other dates' exchanges. The held-out exchange's score is the weighted sum of its z-scores. A positive score means the exchange departs from its twins in the direction the other dates did.
- **Test:** one-sided sign-flip of the held-out scores across exchanges, 10,000 flips.
- **Positive control:** the co-onset count alone, weight one, no learning.
- **Primary:** the other seventeen features together, conventional twins.

## Readings, fixed here

| Reading | Requires |
| --- | --- |
| **Instrument fails** | the positive control has p ≥ 0.05 under conventional twins. Nothing else is read. |
| **Structure beyond the co-onset count** | primary p < 0.05; a positive mean score on at least 5 dates (all of them if fewer than 6 are eligible); and a positive mean score without 2015-03-02 |
| — *fine* | the primary also has p < 0.05 under tight twins |
| — *coarse* | it does not. Conventional twins flag shared 30 s bouts with no fine alignment in 60 of 60 synthetic worlds, so a coarse result is not separable from shared short bouts |
| **No detectable structure beyond the co-onset count** | primary p ≥ 0.05 |
| **Mixed** | anything else |

Separately, the **scale of the co-onset excess**: *fine* if the control has p < 0.05 under tight twins **and** the pooled real-over-twin ratio is at least 1.25; otherwise *not separable from shared short bouts*. Shared 30 s bouts alone gave a ratio of 1.05 under tight twins and 1.20 under conventional twins on synthetic streams, so 1.25 under tight twins is beyond what they produce.

**Abstain** if fewer than 20 exchanges or fewer than 4 dates are eligible.

Reported whatever the reading: scores by date, the result leaving each date out, timing and mark features separately, the pooled real-over-twin ratio in every count bin, and the mean z of every feature. The feature table is descriptive and names no finding by itself.

## Sensitivity of a null

With `--power`, known dependences are planted in copies of the data whose roles were first displaced by 20–60 s: a **reply** (with probability q the second-busiest role's next coda is moved to 0.5–1.5 s after a coda of the busiest role ends) and a **copy** (with probability q that coda takes the other's click count and duration), q ∈ {0.1, 0.2, 0.4}, ten worlds each, plus twenty worlds with nothing planted. The share of worlds detected is reported for both families. A "no detectable structure" reading is bounded by that table and by nothing wider.

## Guard

- **Self-test before scoring.** Synthetic independent voices must stay quiet under both families, a planted reply and a planted copy must be detected, and shared bouts must be flagged by conventional twins and not by tight ones. Otherwise nothing is scored. Calibration over 60 synthetic worlds per cell (`--calibrate`): independent voices alarmed 4/60 (tight) and 3/60 (conventional) on the primary; shared bouts alarmed 5/60 and 60/60.
- **Exchanges within a date are not independent.** The sign-flip treats them as exchangeable. The by-date table and the leave-one-date-out lines stand beside the primary for that reason. With seven dates a date-level sign test needs seven of seven ([T-978](https://github.com/DenisSergeevitch/whales2human/pull/978)).
- **This bounds the annotations, not the animals.** Features use role labels, onsets, durations and click counts as annotated on one recorder. A recorder is not a listener. Behaviour, depth, movement, pulse structure and anything unannotated are outside the test. Missing annotation is not silence.
- **An omnibus test is weaker than a targeted one** for a narrow effect. The planted table says what size it can see.
- **Not independent of earlier results.** S01 annotates recordings that #902 and [#929](https://github.com/DenisSergeevitch/whales2human/pull/929) scored through S19A. #929 reports fewer starts 0.25–2 s after another voice's coda ends and more at 2–4 s. If a detection here rests on the end-to-start features it reproduces that on another annotation of overlapping recordings; it does not replicate it.
- **No hypothesis about meaning is tested**, and no progress-bar check moves on a timing or mark correlation.

## Verify

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/voice_dependence.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --power
```

## Already seen (exploratory disclosure)

All seven dates are reused, so this is exploratory by the repository's rule. On S01 I had seen: opportunity counts and response shares by date (T-978); co-onset counts within 0.5 s by half-exchange, 232 against 120.5 and 180 against 108.2 under 2–10 s shifts, and their split into three lag bands inside 0.5 s (T-1002); and the eligibility counts quoted above. I had read the summaries of #902 and #929. I had **not** computed on S01 any cross-role count beyond 0.5 s, any end-to-start count, any mark comparison between roles, or anything under 0.5–2 s displacements.

## Failed versions of the instrument

All found on synthetic independent voices, before any S01 statistic.

1. **Wrap without a pad.** Wrapping on the bare span put the first and last codas on the same point of the circle; twins held about 2% more pairs in every bin, and independent voices alarmed in 18 of 30 worlds under 10–30 s shifts. Fixed by padding the wrap period with one median own-role gap.
2. **Ranking the real exchange among its twins.** Twins displaced by similar amounts resemble each other more than they resemble the real exchange, so its rank is over-dispersed: the mean rank was unbiased but alarms ran 8–9 in 60. Replaced by z-scores against the twins and a sign-flip across exchanges.
3. **Independent shifts per role.** Two roles shifted the same way by similar amounts stayed aligned in a share of twins. Replaced by accumulated offsets.
4. **A 10–30 s family** was dropped: still 8 alarms in 40 on independent voices after the pad.
