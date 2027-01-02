# T02 · Re-check on May 2018: a whale's last change of tempo did not improve the forecast of its next coda

@aklto with Claude Code (Claude Opus 5.5 for the study, Claude Opus 5.6 for the corrections) · 26 December 2026 · [#3484](https://github.com/DenisSergeevitch/whales2human/pull/3484) · Stage 2 PATTERN, next-call view · [Plan](../../experiments/tempo-momentum/plan.md) committed before scoring · **Failed by the frozen rule, in a test that could hardly have passed**

**The forecast failed.** On 109 wearer codas of May 2018, adding the change between a whale's last two codas lost 0.0030 nats per coda against a rival without it. Repeating the last coda was the best forecast tested.

**This says little about whales.** In simulated data with a real momentum built in, the first three planned criteria passed in at most 14% of cases at the noise of the May recordings, and in at most 49% at the lower noise of the fitting dates ([below](#how-likely-was-a-pass)). Two codas make 76% of the loss. The fitted coefficient has no settled sign: it is +0.009 as planned, −0.002 without seven triples in which the whale changed rhythm type, and −0.087 when all three codas are of one type.

## Already asked

[T02 · Does a pause reset the previous pace?](../current/pace-reset.md) by @Nafarion ([#1748](https://github.com/DenisSergeevitch/whales2human/pull/1748), merged 23 December) asked the same question, after its main score. It added a multiple of the last change to the last pace (−0.5, −0.25, 0, 0.25 or 0.5, chosen on other dates) and compared that with repeating the last pace, inside one rhythm type and click count. The error was **.03612 against .03515** on 222 S19A wearer codas of 12 dates: 16, 24 and 29 April 2014; 2, 19, 26 and 31 March and 1 and 10 April 2015; 24 April, 12 and 13 May 2016. Its program, which we reran unchanged, prints the multiple chosen for each date: 0 on eight dates, −0.25 on four, never a positive one.

All seven of our fitting dates and five of our seven later S19A dates are among those twelve. **New here:** the test dates (20 and 23 May 2018, S04), a plan committed before the score, and a rival that also knows the whale's usual tempo, the time since its last coda and the position in the record. The first version of this page said that no merged study had tested the sign of a whale's own change. That was wrong.

## The question

A sperm whale often gives several codas with the same number of clicks in a
row. Their durations drift a little from one to the next (*rubato*, in
[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)). If that drift is
smooth, a whale that just got slower should get slower again: **momentum**.
We asked whether the change between a whale's last two same-count codas
forecasts the duration of its next one, beyond four simpler explanations:
it repeats the last coda, it returns to its usual tempo for that click count,
the time since its last coda, and how far into the record it is.

The forecast was fitted on tag-wearer codas of the seven Dominica development
dates in the [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table
and scored once on the tag-wearer codas of the May 2018
[S04](../../SOURCES.md#s04-may-recordings) worksheets, a different year and a
different annotation team.

## Result

| Held-out set | Targets | Repeat last (R0) | Usual tempo (R1) | Full rival (R) | R + momentum | Gain over R |
| --- | --- | --- | --- | --- | --- | --- |
| S04 May 2018, 3 tags, 16 clips | 109 | +0.718 | −0.822 | +0.639 | +0.636 | **−0.0030** nats (clip bootstrap −0.0070 to −0.0003) |
| S19A later dates (spent, secondary) | 157 | +0.250 | −0.851 | +0.191 | +0.193 | +0.0019 nats (date bootstrap −0.0006 to +0.0038) |

Mean Gaussian log-likelihood per target coda, nats; higher is better. Numbers
from [results.txt](../../experiments/tempo-momentum/results.txt).

- **Planned criteria.** 1 (e > 0) passed as printed; 2 (S04 gain > 0, interval
  above 0), 3 (≥ 2 of 3 tags), 4 (permutation p < 0.05) and 5 (beats R0 and R1)
  failed; 6 (later S19A gain > 0) passed, on spent dates and with an interval
  that includes zero. **The momentum prediction fails.**
- **Criterion 1 carries no weight.** It asked only for e > 0. The value is
  e = +0.009 with a record bootstrap from −0.09 to +0.10. See the next section.
- **By tag:** sw140a +0.00013 (20 targets), sw140b −0.00300 (45), sw143a
  −0.00444 (44). Permuting the change among targets of one tag and click count
  gave p = 0.734 on S04 and 0.257 on the later dates.
- **Two codas make 76% of the S04 loss** (post hoc,
  [s04_checks.txt](../../experiments/tempo-momentum/s04_checks.txt)).
  sw140b clip 25, sheet row 13 (−0.137 nats) follows a coda whose last gap is
  0.53 s, where the other 19 six-click wearer codas of that clip end with a median gap of
  0.12 s. sw143a clip 1, sheet row 4 (−0.113 nats) jumps from 0.31 to 0.79 s, more
  than twice the largest log change inside one named type in our S19A triples. Without
  these two the gain is −0.0007 (−0.0016 to +0.00003) and two of three tags are
  positive. So read the score as **no gain**. The interval below zero does not
  show that the change misleads a forecast.

## The sign depends on mixing rhythm types

*Post hoc, after review. The plan pooled the rhythm types of one click count. S19A names them, so this could have been checked.* [type_mixing.py](../../experiments/tempo-momentum/type_mixing.py) → [output](../../experiments/tempo-momentum/type_mixing.txt). Five clicks can be a 5R1 (median 0.33 s) or a 1+1+3 (1.14 s). A switch between them looks like a huge change of tempo.

In 7 of the 574 development triples the type changes between the two past codas. **Those seven hold 47.7% of the summed squared change**, that is, of the cue. On the later dates four of 157 triples hold 88.7%.

| Triples | Development: n, e (record bootstrap 95%) | Later dates: n, e (record bootstrap 95%) |
| --- | --- | --- |
| A. As scored, types pooled | 574, **+0.009** (−0.092 to +0.097) | 157, +0.061 (−0.252 to +0.176) |
| B. The two past codas of one type | 567, **−0.002** (−0.127 to +0.162) | 153, −0.141 (−0.649 to +0.383) |
| C. All three codas of one type | 561, **−0.087** (−0.163 to +0.007) | 148, −0.254 (−0.355 to −0.135) |
| D. As C, usual tempo also inside the type | 561, −0.060 (−0.127 to +0.040) | 148, −0.231 (−0.339 to −0.073) |

- **The plus sign does not survive.** Only selection B can be made before the
  next coda starts, and it leaves nothing on either side of zero. Inside one
  type (C, D) the sign is negative on both sets. Criterion 1 would then fail too.
- **This is not evidence of reversal.** C and D use the type of the coda being
  forecast, and the types themselves depend on duration (5R1, 5R2 and 5R3 have medians of
  0.33, 0.50 and 1.17 s), so they drop some large changes by construction.
  Every development interval includes zero, and all these dates are spent.
  Error in the click marks would also give a minus sign.
- **As a forecast, the minus sign does not hold up either.** The one-type fit (C) gains +0.064
  nats on S04 (+0.003 to +0.157). Without the two codas named above it loses 0.004
  (−0.033 to +0.016).
- **S04 fitted on itself** gives e = −0.255 (clip bootstrap −1.00 to −0.05).
  Leaving out one coda of sw143a clip 1 moves it to −1.11, leaving out another to −0.14.
- **Direction of change.** The next change had the direction of the last in
  273 of 574, 81 of 157 and 51 of 109 targets (development, later, S04). A
  walk with independent steps would give one half; independent noise around a
  fixed level would give one third. The counts are near one half.

*Corrected 26 December.* Earlier versions said here that the coefficient was
"positive but tiny", that it "rested on one large date" (2015-03-02), and that
on the May 2018 tags a change "tends to be partly undone in the next". The first
came with no interval and mixed types. For the second: with all three codas of
one type the sign is negative whichever date is left out (−0.043 to −0.115).
The third hangs on single codas, as above: the change was undone in 58 of 109 cases.

## Disputed callers on S04

[An audio check](../../experiments/reply-gap-audio-checks.md#tag-pair-inventory---pair-recorded-after-review) found nine
sw140a codas that are credited to **both** wearers: three in clip 15 (also in sw140b
clip 19) and six in clip 16 (also in sw140b clip 21). [T-493](../current/may-join.md#corrections-after-review-493)
blocks these rows, and so does our own
[#3283](https://github.com/DenisSergeevitch/whales2human/pull/3283) on the same tags. This page first said "S04: 0 disputed". That was wrong:
sheets 19 and 21 are not among the launch worksheets, so our screen never saw them. A
study of wearers must [leave such rows out](../../experiments/README.md#which-recordings-count).

We do not have the two sheets and cannot say which nine rows they are. So we scored
**every possible placement** (144,144): 102 to 107 targets remain and the gain
is between −0.00323 and −0.00305, never above zero. Without both clips it is −0.00323
(−0.00735 to −0.00048) on 102 targets. The verdict does not change.

## How likely was a pass?

*Post hoc.* We made 1,000 data sets per row in which the next coda is the last
one plus e times the last change plus noise. The noise is the real changes
from last to next coda, shuffled and with random sign. Share that meets
criteria 1 to 3:

| Built-in e | S04 noise | S04 noise, squared error as the score | Development noise |
| ---: | ---: | ---: | ---: |
| 0 | 0.8% | 1.7% | 0.7% |
| 0.05 | 9.4% | 10.4% | 9.3% |
| 0.10 | 14.0% | 17.7% | 21.1% |
| 0.20 | 11.7% | 29.7% | 37.8% |
| 0.30 | 5.5% | 41.0% | 43.4% |
| 0.50 | 3.1% | 58.1% | 48.6% |

With S04 noise a stronger momentum passes *less* often. Part of the reason is the score:
the likelihood uses the error size of the development dates, and S04 changes
are larger (0.109 against 0.084, root mean square). With squared error as the score,
which has no such term, the share rises with e. **The S04 score excludes none of these
sizes.**

## Checks made after the score (exploratory)

From [sensitivity.txt](../../experiments/tempo-momentum/sensitivity.txt), types pooled:

- Momentum added to plain repeat-last (e = +0.028 on development): S04 −0.0142
  nats, later S19A −0.0036.
- Gap limit 10 s instead of 60 s: e = +0.069 on development, S04 −0.0515
  and later S19A −0.0066.
- Only records with earlier same-count codas: S04 −0.0007, later S19A +0.0014.
- **Repeat-last is the hardest rival to beat.** Error (RMSE of log duration)
  on S04: repeat-last 0.1090, full fitted rival 0.1127, momentum 0.1129; later
  S19A 0.1361, 0.1369, 0.1369. The fitted rival beats repeat-last only on the
  development dates it was fitted on (0.0816 vs 0.0842). On S04 the
  rival R itself loses 0.079 nats to repeat-last, so criterion 5 asked momentum to
  make up that much.
- The usual tempo (R1) is a poor forecast (RMSE 0.45 to 0.53) mostly because it
  pools rhythm types. On the 561 one-type development triples its error is 0.452
  pooled and 0.163 inside the type. Repeat-last has 0.057 there.

From [review_fix.txt](../../experiments/tempo-momentum/review_fix.txt), after a first review:

- **Clips that look alike do not overlap.** Some clips of one tag have wearer codas within
  5 ms of each other (sw140b clips 12 and 14; sw143a clips 3, 5 and 6), and we
  first treated them as possible second views. Two views of one event must
  share one time offset. No pair does: at most two codas line up, and no offset
  matches every wearer coda in the shared stretch (the real double views of 20
  May share 9 and 13 codas). These are look-alikes of a regular
  call. Dropping them (gain −0.0042 at 5 ms, −0.0063 at 10 ms, −0.0079 at 20 ms, on
  80, 51 and 20 targets) removes the most regular codas and is **not a robustness check**.
- Without 2015-03-02 (223 of 574 targets) e = +0.078 and the S04 gain is −0.040
  (−0.102 to +0.002), types pooled.
- The planted check there (`P3`) adds momentum to the real S04 outcomes. It is
  not a power estimate; use the table above.

## What this rules out, and what not

It rules out one forecast: the coefficient fitted on these development dates,
types pooled, does not help on these 109 codas. It does not show that
momentum is absent, nor that whales undo their last change.

Not tested: a drift shared by all whales in a bout (another whale's recent change as a
cue), momentum over runs longer than three codas, and momentum smaller than the
error of the click marks, which are often clipped for S04 wearers
([caller audio audit](../current/caller-audio.md)). Error in the more recent coda pushes e below zero, error in the
older one shrinks it toward zero. Both can hide momentum; neither can fake it.

**Reused data.** The S04 tags are fresh only for this cue. Before this plan we had
already scored the click counts of the same wearer codas for #3283. Two dates and three
whales are not independent biological evidence
([which recordings count](../../experiments/README.md#which-recordings-count)).

**What would reopen it:** new tags with callers located independently, named rhythm types
and click marks checked on the audio, and enough codas for the table above.

## Data checks

- **Rows two tags both list.** A wearer coda is disputed when a different tag
  on the same date has a wearer coda with the same click count and every
  interval within 2 ms. S19A: 109 disputed wearer codas; 54 development and
  17 later triples dropped. S04: none **among the launch worksheets**, nine
  known from outside them ([above](#disputed-callers-on-s04)).
- **Clock offsets.** No tables are joined on time. Sequences stay inside one
  record (S19A `REC`, one S04 worksheet), and the dispute screen compares
  click intervals only.
- **Abstain rule** (fewer than 40 targets or fewer than 2 tags with 10): did not
  fire. 109 S04 targets on 3 tags (20, 45, 44).
- **Shared codas.** Consecutive targets share codas, so intervals come from resampling
  clips, records or dates, not targets.
- **Counts.** S19A: 1,423 wearer codas (1 unusable, over 41 clicks); dev 1,116
  codas → 628 same-count triples → 574 targets in 72 records, 12 tags; later
  307 → 174 → 157 in 31 records, 9 tags. S04: 25 worksheets read (27 launch
  minus `sw140b_Coda_27` and `sw143a_Coda_8`), 228 wearer codas → 109 triples
  → 109 targets in 16 clips.
- **Timing.** The 60 s gap was fixed before the triple counts were examined, but the counts
  at that gap were seen before the plan was committed. The scorer was first committed
  together with its output, so the history cannot show how often it ran.

## Closest work

Merged, besides [#1748](../current/pace-reset.md) above:

- [T-2984](../current/cross-ocean-coda-tempo-lag1-autocorr.md), @kviz781. Neighbouring codas of
  one type have similar tempo: lag-1 correlation +0.518 for S19A wearers in time order,
  +0.479 after a linear trend is removed. It describes likeness and tests no forecast and no
  direction of change. Our finding that repeat-last is hard to beat agrees with it, on
  partly the same recordings. So does #1748, where the last pace beat the average of the last two to five.
- [T-2680](coda-bout-tempo-drift.md), @kviz781. On S19A wearers, tempo does not drift
  steadily through a bout (+0.012, p = .46), and the gap before a coda does not forecast the
  next step of tempo beyond the last tempo and the position. Its cue is time or
  position, ours the last change. Its log row asks for unseen tags with independently
  located callers for any new test of tempo inside a bout. **S04 does not meet that.**
- [T-284](count-order.md), @eugeneasib. Knowing the click-count class two codas back made the
  forecast of the next class worse (−0.0227 bits per target, 582 targets, seven S01 dates). The same
  idea for counts; ours is duration.
- [T-1111](coda-context.md), @crimeacs. The order of a caller's last two codas (type and
  duration bin) added +0.002 bits (−0.004 to +0.006), S19A, 14 dates.
- [T-34](rubato-consistency.md) (a listener's duration toward a heard coda), [T-435](overlap-tempo.md)
  (wearer against its own latest same-count coda), [T-1055](reply-shortening.md),
  [T-1866](../current/tempo-agreement-scale.md) and [T-2068](../current/tempo-agreement-windows.md)
  (tempo agreement by time scale) use the same S19A or S01 dates for other questions.

Open:

- [#1160](https://github.com/DenisSergeevitch/whales2human/pull/1160), @kolascoco. On 880 next openings (12 dates) a model
  that switches beat Gaussian drift by 1.408 bits and heavy-tailed drift by 0.216, while plain copying had a
  lower absolute log error than the switching model. Copying is hard to beat there too. We
  read its title and summary, not its code.
- [#3283](https://github.com/DenisSergeevitch/whales2human/pull/3283), same owner and same S04
  tags: the coda two back did not improve the forecast of the next click count.
- [#3192](https://github.com/DenisSergeevitch/whales2human/pull/3192) (earlier sequence and next coda form, S19A)
  and [#950](https://github.com/DenisSergeevitch/whales2human/pull/950) (another whale's rubato drift).

## Reproduce

D holds `S19A/dswp-2014-2016-retagged-maor-2025.csv` and the S04 worksheets
(checksums in [inputs.sha256](../../experiments/inputs.sha256)).

```sh
E=experiments/tempo-momentum
python3 -I $E/score.py "$D" --out $E/results.txt
python3 -I $E/sensitivity.py "$D" --out $E/sensitivity.txt
python3 -I $E/recount.py "$D" --out $E/recount.txt
python3 -I $E/review_fix.py "$D" --out $E/review_fix.txt            # post hoc
python3 -I $E/type_mixing.py "$D" --out $E/type_mixing.txt          # post hoc
python3 -I $E/s04_checks.py "$D" --out $E/s04_checks.txt            # post hoc
python3 -I $E/posthoc_recount.py "$D" --out $E/posthoc_recount.txt  # post hoc
```

**Recounts.** `recount.py` reproduces the target counts, e, the gains and criteria 1
and 3. It leaves out the bootstrap, the permutation and R1. `posthoc_recount.py`,
written later with its own readers, features, fit and random draws, decides all six
criteria the same way (S04 permutation p = 0.724). It also reproduces the type counts, every e
in the table except row D, the gains without the two codas or the two clips, and the
range over placements. It does not cover the simulated data sets, row D or the intervals of the post hoc rows. No manual decisions.

For the multiples chosen by #1748: `python3 -I experiments/pace-reset/run.py DIR | grep '^slope'`,
with its [inputs](../current/pace-reset.md#replay) in DIR.

## Credit

Field recordings: Dominica Sperm Whale Project and Project CETI. Retagged
annotations: Assayag, Gero, Paradise and Diamant (S19A). May 2018
worksheets: Gubnitsky, Mevorach, Gero, Gruber and Diamant (S04). Rubato
concept: Sharma et al. (S01). No data are included here.
