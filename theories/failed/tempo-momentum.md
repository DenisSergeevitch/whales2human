# [NEW] · A whale's own tempo trend does not carry into its next coda

@aklto with Claude Code (Claude Opus 5.5) · 26 December 2026 · Stage 2 PATTERN, next-call view · [Plan](../../experiments/tempo-momentum/plan.md) committed before scoring · **Failed**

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

Mean Gaussian log-likelihood per target coda, nats; higher is better. All
numbers from [results.txt](../../experiments/tempo-momentum/results.txt).

- The fitted momentum coefficient was positive but tiny: `e = +0.009` (a 10%
  slowdown between the last two codas predicts a 0.09% slower next coda).
  Leaving out one development date gave four positive and three negative signs.
- On S04 the momentum term made the forecast **worse**, with the clip
  bootstrap interval entirely below zero. By tag: sw140a +0.00013 (20
  targets), sw140b −0.00300 (45), sw143a −0.00444 (44).
- Permuting the change among targets of the same tag and click count gave
  gains at least as large in most permutations: p = 0.734 on S04, 0.257 on
  the later S19A dates.
- Planned criteria: 1 (e > 0) passed; 2 (S04 gain > 0, interval above 0),
  3 (≥ 2 of 3 tags), 4 (permutation p < 0.05) and 5 (beats R0 and R1) failed;
  6 (later S19A gain > 0) passed but is not significant and those dates are
  spent. **The momentum prediction fails.**

### Checks made after the score (exploratory)

From [sensitivity.txt](../../experiments/tempo-momentum/sensitivity.txt):

- Momentum added to plain repeat-last (`ŷ = last + e·change`, e = +0.028 on
  development): S04 −0.0142 nats, later S19A −0.0036. The direction of the
  last change matched the direction of the next change in 51 of 109 S04
  targets and 81 of 157 later S19A targets.
- Gap limit 10 s instead of 60 s: e = +0.069 on development, but S04 −0.0515
  and later S19A −0.0066.
- Only records with earlier same-count codas: S04 −0.0007, later S19A +0.0014.
- **Repeat-last is the hardest rival to beat.** Point-forecast error (RMSE of
  log duration) on S04: repeat-last 0.1090, full fitted rival 0.1127,
  momentum 0.1129; later S19A 0.1361, 0.1369, 0.1369. The fitted rival beats
  repeat-last only on the development dates it was fitted on (0.0816 vs
  0.0842).
- The "usual tempo" rival R1 is poor (RMSE 0.45–0.53). A likely reason, not
  computed here: one click count pools rhythm types of very different
  duration (for example 5R1 and 5R3), which S04 does not label.

## What this rules out, and what not

On these tags a whale's next same-count coda is best forecast by its last
one. A smooth trend that continues from coda to coda, large enough to add
likelihood on 109 held-out codas, is not there. The opposite pattern, partial
reversal of a change (noise around a wandering level), was not found either:
the fitted coefficient stayed near zero.

Not ruled out: momentum within one rhythm type (types not labelled on S04),
momentum smaller than the click-mark error (S04 wearer clicks are often
clipped, [caller audio audit](../current/caller-audio.md)), and momentum over
longer runs than three codas.

## Data checks (stated before reading the result, counted by the scorer)

- **Rows two tags both list.** A wearer coda is disputed when a different tag
  on the same date has a wearer coda with the same click count and every
  interval within 2 ms. S19A: 109 disputed wearer codas; 54 development and
  17 later triples dropped. S04: 0 (sw140a and sw140b share 20 May; the known
  overlapping views sw140b_Coda_19/21/26 are outside the launch list).
- **Clock offsets.** No tables are joined on time. Sequences stay inside one
  record (S19A `REC`, one S04 worksheet), and the dispute screen compares
  click intervals only, so no clock offset enters.
- **Enough outcome on the held-out set.** 109 S04 targets on 3 tags (20, 45,
  44); the abstain rule (fewer than 40 targets or fewer than 2 tags with 10)
  did not fire. Two dates and three whales only.
- **Counts.** S19A: 1,423 wearer codas (1 unusable, over 41 clicks); dev 1,116
  codas → 628 same-count triples → 574 targets in 72 records, 12 tags; later
  307 → 174 → 157 in 31 records, 9 tags. S04: 25 worksheets read (27 launch
  minus `sw140b_Coda_27` and `sw143a_Coda_8`), 228 wearer codas → 109 triples
  → 109 targets in 16 clips.
- **Sentences that explain a result.** All numbers on this page are printed by
  the scripts. One explanation is not computed and is marked as such (why R1
  is poor).

## Closest work

- Merged: [T-34](rubato-consistency.md) (a listener's duration toward a heard
  coda, S01 development dates), [T-435](overlap-tempo.md) (wearer vs its own
  latest same-count coda, S19A all dates), [T-1055](reply-shortening.md) (S01
  development), [T-1111](coda-context.md) (own last coda predicts the next,
  type × duration bins, S19A 14 dates), [T-1866](../current/tempo-agreement-scale.md)
  and [T-2068](../current/tempo-agreement-windows.md) (tempo agreement by time
  scale, S01 + S19A). They used the same S19A development dates; none tested
  the sign of the own change.
- Open: [#3283](https://github.com/DenisSergeevitch/whales2human/pull/3283)
  (own coda two back and next **type**, same S04 tags; also failed),
  [#3192](https://github.com/DenisSergeevitch/whales2human/pull/3192)
  (earlier sequence and next coda form, S19A),
  [#950](https://github.com/DenisSergeevitch/whales2human/pull/950)
  (another whale's rubato drift). This study uses the whale's own duration
  change and a duration outcome.

## Reproduce

D holds `S19A/dswp-2014-2016-retagged-maor-2025.csv` and the S04 worksheets
(checksums in [inputs.sha256](../../experiments/inputs.sha256)).

```sh
python3 -I experiments/tempo-momentum/score.py "$D" --out experiments/tempo-momentum/results.txt
python3 -I experiments/tempo-momentum/sensitivity.py "$D" --out experiments/tempo-momentum/sensitivity.txt
python3 -I experiments/tempo-momentum/recount.py "$D" --out experiments/tempo-momentum/recount.txt
```

The recount is written separately (pandas, its own parsing, screen, features
and fit) and reproduces the target counts, `e`, the S04 and later-date gains,
the per-tag gains and the verdict. It does not recount the bootstrap or the
permutation. No manual decisions.

## Credit

Field recordings: Dominica Sperm Whale Project and Project CETI. Retagged
annotations: Assayag, Gero, Paradise and Diamant (S19A). May 2018
worksheets: Gubnitsky, Mevorach, Gero, Gruber and Diamant (S04). Rubato
concept: Sharma et al. (S01). No data are included here.
