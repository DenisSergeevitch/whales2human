# Does an overlapping change of voice forecast the next one?

T-3483 · @aklto with Claude Code (Opus 5.5, corrections Opus 5.6) · 26 December 2026 · planned test on reused recordings, a re-check of [T-569](reciprocal.md)
· [Plan](../../experiments/exchange-overlap-carry/plan.md) (commit `500ec3f4f`, before the scorer and its first result)
· [Program](../../experiments/exchange-overlap-carry/score.py) · [Result](../../experiments/exchange-overlap-carry/result.json)
· [Recount](../../experiments/exchange-overlap-carry/check.py) · Post hoc: [timing split](../../experiments/exchange-overlap-carry/timing_split.py), [fragility](../../experiments/exchange-overlap-carry/fragility.py), [disputed credits](../../experiments/exchange-overlap-carry/disputed_credits.py), [entry classes](../../experiments/exchange-overlap-carry/diag.py)

**Failed by the planned rule, but narrowly, and the test had a timing fault.** In an exchange
whale A calls, then whale B comes in, sometimes while A's coda is still going
(an **overlap**). Whether the previous change of voice overlapped did not improve
the forecast of whether this one overlaps. On the reused May 2018 tags the gain
was **−0.0021 nats per change** (147 changes, 62 overlaps; clip bootstrap −0.041
to +0.051). The plan needed a gain above zero with the whole interval above zero.
The data neither show nor exclude an effect as large as the one fitted on the
development dates.

**Nine caller credits are disputed, and the plan did not exclude them.** Nine
codas in two of the May clips (sw140a 15 and 16) are credited to two tag wearers
at once. Without the one change that uses such a coda the gain is −0.0004, still
"failed". Without both clips it is +0.0043 (−0.034 to +0.065) on 141 changes, and
the same rule would read **"undecided"** ([below](#nine-disputed-caller-credits)).

**The cue was often not yet known.** The plan sets the forecast at the first
click of A's coda. In 34 of the 147 May cases and 264 of the 1,020 development
cases the cue counts as an overlap only because of a click that comes later
([below](#the-cue-was-not-always-known-in-time)). So this is not a clean
forecast, and the direction of the pooled numbers comes from those cases. With a
rule that looks only at the past, May gives −0.0006 (−0.0016 to +0.0004) on 103
changes.

[T-569](reciprocal.md) (@Oyshoboy, [#569](https://github.com/DenisSergeevitch/whales2human/pull/569))
asked nearly the same thing first. On all 13 dates of S01, one tag per date, it
asked whether a previous overlap forecasts B starting inside A's next coda beyond
both whales' histories. In 851 windows B did so in 67 of 163 after an overlap and
236 of 688 otherwise, and the forecast got worse (Brier 0.202864 to 0.204051).
Its cue was settled in time: it skipped every start with a click of either whale
in the 600 ms before. Our fit uses seven of the same dates and our secondary set
the other six. What is added here is the restriction to actual changes of voice,
a two-clocks rival and a score on the May 2018 tags, which T-569 did not use.

## The test

- **Unit.** A change of voice: two consecutive codas (by start) of different
  voices in one exchange, the second starting at most 3.0 s after the first ends.
  An exchange breaks at a start more than 10 s after the latest end. Outcome: did
  B start before A's last click? Cue: the outcome of the previous change of
  voice in the same exchange. Prediction time: the start of A's coda.
- **Rival (each whale alone plus the situation):** a two-clocks margin (B's last
  start plus its last own interval, against A's start plus A's last coda
  duration) and its sign, both last durations, codas in the last 30 s, and the
  running overlap rate of the recording with its count.
- **Models.** Penalised logistic regression (λ = 1), fitted once on the seven
  [S01](../../SOURCES.md#s01-dominica-dialogues) development dates, scored
  frozen on 17 [S04](../../SOURCES.md#s04-may-recordings) clips of 20 and 23 May
  2018 (primary) and on the six spent S01 later dates (secondary).

## Planned results

| Set | Changes scored | Overlaps | Overlap after overlap | after none | Gain beyond rival, nats (95%) | Within-clip shuffle p |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| S01 development (fit) | 1,020 | 456 | 33% | 55% | +0.0172 (+0.0050 to +0.0268), in-sample | — |
| **S04 May 2018 (planned test)** | **147** | **62** | **35%** | **48%** | **−0.0021 (−0.041 to +0.051)** | 0.038 (not a valid null, see below) |
| 20 May 2018 | 107 | 49 | | | −0.0093 | |
| 23 May 2018 | 40 | 13 | | | +0.0170 | |
| S01 later dates (spent) | 207 | 86 | 47% | 38% | −0.0268 (−0.060 to +0.001) | 0.105 |

The fitted cue weight is −0.86, against the expected direction.

**Declared sensitivities** (they do not decide). Without the shared-click screen:
May −0.0105. With a 1.5 s entry window instead of 3.0 s the cue weight is
positive, and May gives +0.0148 (clip interval +0.0010 to +0.0408; −0.0001 to
+0.0393 with other random draws) but −0.0043 on 23 May, so it would have failed
the per-date condition. B the tag wearer: +0.0035 (73 changes); B another whale:
−0.0076 (74).

## The cue was not always known in time

*Post hoc, after the result and a review. [Output](../../experiments/exchange-overlap-carry/timing_split.json).*

The plan calls all inputs "known at `a0`", the start of A's coda, and points to a
timing note that it does not contain. Often the previous change ends with the
very coda that opens this one. Then `a0` is also the moment of the previous
entry, and it counts as an overlap only if the coda before it clicks again.

| | Development | May 2018 | Later S01 |
| --- | ---: | ---: | ---: |
| Changes scored | 1,020 | 147 | 207 |
| Cue on A's own coda | 663 | 88 | 81 |
| Cue rests on a click after `a0` | 264 | 34 | 21 |
| … of these, B itself still in its coda at `a0` | 206 | 34 | 21 |
| B's last duration rests on a click after `a0` | 248 | 34 | 35 |
| Any input does (A's duration and the running rate add few) | 307 | 34 | 35 |

In the other cases on A's own coda the cue is "no overlap". No later click
contradicts that, but at `a0` nobody could be sure of it. In 10 of them in May (71
in development, 7 later) the coda before A's had clicked less than 0.6 s earlier.
By a 0.6 s rule the cue was open in 44 of the 147 May cases and 334 of the 1,020
development cases (one late overlap there came after a longer silence).

The raw table falls into two opposite halves:

| Overlaps, after an overlap / after none | Cue on A's own coda | Cue on another coda | Difference in the second column, points (95%, whole dates or clips) |
| --- | --- | --- | --- |
| Development | 27/264 (10%) / 241/399 (60%) | 123/195 (63%) / 65/162 (40%) | +23 (+13 to +37) |
| May 2018 | 3/34 (9%) / 27/54 (50%) | 20/31 (65%) / 12/28 (43%) | +22 (+5 to +40) |
| Later S01 | 0/21 (0%) / 26/60 (43%) | 40/64 (63%) / 20/62 (32%) | +30 (+8 to +44) |

After an overlap in the left half, B is mostly still clicking when A starts (206
of 264, 34 of 34 and 21 of 21; never after none). To overlap, it must finish and
start again before A ends. That is B's own state, which the rival did
not contain. In the right half the raw direction is the expected one, as in
T-569. It is a raw difference, before any rival.

Refitting both models on the development dates and scoring May:

| Refit | Changes, development / May | Cue weight | Development gain (in-sample) | May gain (95%, clips) |
| --- | ---: | ---: | ---: | --- |
| As planned | 1,020 / 147 | −0.86 | +0.0172 | −0.0021 (−0.042 to +0.052) |
| Rival also has B's silence since its last click by `a0` | 1,020 / 147 | −0.37 | +0.0020 | −0.0093 (−0.023 to +0.004) |
| Rival also has B's silence, with later clicks | 1,020 / 147 | −0.12 | +0.0002 | −0.0035 (−0.008 to +0.001) |
| **Past-only rule:** cue on another coda, or the coda before A's quiet for 0.6 s at `a0` | 686 / 103 | −0.02 | +0.0000 | **−0.0006 (−0.0016 to +0.0004)** |
| Past-only, the guard of T-569: no click of A or B in the 0.6 s before `a0` | 710 / 99 | −0.15 | +0.0005 | −0.0059 (−0.012 to +0.002) |
| Late overlaps dropped, *selection uses later clicks* | 756 / 113 | +0.12 | +0.0002 | +0.0034 (−0.002 to +0.008) |
| The same, rival with B's silence by `a0`, *selection uses later clicks* | 756 / 113 | −0.07 | +0.0001 | −0.0017 (−0.005 to +0.001) |
| No input rests on a later click, *selection uses later clicks* | 713 / 113 | +0.17 | +0.0005 | +0.0048 (−0.003 to +0.011) |
| Only cues on another coda | 357 / 59 | +0.78 | +0.0167 | +0.0074 (−0.029 to +0.062), 23 May −0.041 |
| Only cues on another coda, rival with B's silence by `a0` | 357 / 59 | +0.59 | +0.0079 | +0.0091 (−0.018 to +0.041), 23 May −0.021 |

The first interval differs from the planned one only by its random draws. Nothing
here rescues the idea: no May interval in this table lies above zero. The three
marked rows are no forecasts. On A's own coda they drop every late "overlap" and
keep every "no overlap", which nobody could do at `a0`. Under the past-only rule
the cue has almost no weight and gains nothing. The 1.5 s window keeps far fewer cues on A's own coda (180 of 674 development changes, 21 of
102 in May). Fitted apart, the weight there is −0.27, and +0.74 on another coda.

## Nine disputed caller credits

*Post hoc, after a second review. [Output](../../experiments/exchange-overlap-carry/disputed_credits.json).*

Two May clips of sw140a (15 and 16) overlap with sw140b 19 and 21, which are not
in the launch list. Nine codas are credited to the wearer on **both** tags
([audio check](../../experiments/reply-gap-audio-checks.md#tag-pair-inventory---pair-recorded-after-review),
[T-493](../current/may-join.md)). The [repository rule](../../experiments/README.md#which-recordings-count)
asks studies of callers to leave out such credits. Our plan missed this, and so
did the first versions of this page.

[T-1806](../current/after-overlap.md) lists the nine rows
([output](../../experiments/after-overlap/check-notes-output.txt)): 3 to 5 of clip
15 and 13 to 18 of clip 16. We take the list from there and did not compare the
two views ourselves.

| May set, fit unchanged | Changes | Gain (95%, clips) | The planned rule reads |
| --- | ---: | --- | --- |
| As scored | 147 | −0.0021 (−0.041 to +0.051) | **failed** |
| Without changes that use a disputed coda | 146 | −0.0004 (−0.040 to +0.055) | failed |
| Without clip 16 | 144 | −0.0015 (−0.044 to +0.052) | failed |
| Without clip 15 | 144 | +0.0036 (−0.034 to +0.061) | undecided |
| Without both clips | 141 | +0.0043 (−0.034 to +0.065) | undecided |

The disputed rows themselves hardly enter. In clip 15 they end 87 s before the
first scored change. In clip 16 one change uses one of them, for B's last
interval. Handing any subset of the nine to the other voice (512 ways) keeps the
gain between −0.0028 and −0.0004. What turns the sign is leaving out clip 15,
whose three changes use no disputed coda. A reader who distrusts the other
credits of these two clips as well should read "undecided".

In S01, dropping the three development changes that use a coda credited to Whale 1
on two tags of one date leaves May at −0.0022.

## How firm is the zero?

*Post hoc. [Output](../../experiments/exchange-overlap-carry/fragility.json).*

- **Few clips.** One clip (sw140b 25) gives 48 of the 147 changes and two give 82.
  Leaving out one clip at a time moves the May gain between −0.0147 and +0.0173,
  and above zero in 3 of 13 cases (sw140a 15, sw140b 12 and sw140b 25). The rule
  would then read "undecided".
- **The fit decides too.** With one tag per development date the May gain is
  −0.0028, and without changes that touch a coda seen on two tags −0.0008. Leaving
  out one development date at a time gives −0.0169 (without 2 March 2015, the
  largest) to +0.0021 (without 31 March 2015, the only one above zero). A 5 ms
  shared-click screen gives −0.0006 on the development rows alone, and +0.0042 if
  May is screened too (145 changes).
- **Little power.** We drew May outcomes 1,000 times from the fitted full model,
  so with an effect of the development size, keeping cues and features as
  observed. The rule said "held" in at most 22% (its shuffle condition was left
  out), "undecided" in 64% and "failed" in 14%. With no cue effect: 0.5%, 13% and
  87%.

## Checks on the data

- **Two tags of one date.** Codas with an equal click count and every gap within
  2 ms on another tag of the same date (computed in the scoring run, not before
  it): development 75 on 2014-04-29, 14 on 2015-03-19, 183 on 2015-03-31, 0 on
  the two 2014 April dates with two tags; later 61 on 2015-04-01, 2 on
  2015-04-10, 9 on 2016-05-12. They enter the fit, which decides the May score
  (see the refits above), and the secondary score. The 17 May clips have no view
  in common ([#749](https://github.com/DenisSergeevitch/whales2human/pull/749)
  found overlap only with sw140b 19 and 21, which are not used).
- **Joins and clocks.** None: each recording unit is used alone.
- **Enough outcome.** May has 62 overlaps and 85 non-overlaps, above the gate of
  10 each and 40 changes. 13 of the 17 clips have scored changes.
- **Exclusions.** May: 177 changes, 0 with a shared click, 17 without an earlier
  change in the exchange, 13 without two earlier codas of B, 147 scored.
  Development: 1,466 changes, 158 shared-click, 116 no cue, 172 no clock, 1,020.
  Later: 321, 51, 38, 25, 207.
- **Rerun (post hoc fix).** The first run iterated clips in Python's hash order
  inside the shuffle, so the random stream, and with it every interval drawn
  after the May shuffle and both shuffle p values, changed between runs. The
  clips are now taken in sorted order. Gains, counts and the May interval did not
  change; the May shuffle p moved from 0.033 to 0.038, the later one from 0.096 to
  0.105. The first output is kept in commit `662609256`.
- **Recount.** `check.py` parses the files again, rebuilds every change, refits
  both models by another optimiser and rescores. For the development, May and
  later sets it compares the number of changes, overlaps and cue-positive
  changes, the gain and the gain of every date, plus the cue weight and the
  verdict. All agree, gains and weight within 4 × 10⁻⁹. It does not recount the
  intervals, the shuffle, the sensitivities, the focal split or the exclusions.
  The same agent wrote it from the same plan, so it checks the arithmetic, not
  the design. A reviewing agent's own program gave the same timing split table.

## Limits

- **Chained events.** Consecutive changes share a coda, and each cue is the
  outcome of the event before it. The fits treat these rows as independent. The
  May clip bootstrap resamples whole clips and so respects the chain. The
  within-clip shuffle breaks it, so **its p (0.038) is not a valid null**.
- **The development row is in-sample** and counts codas seen on two tags. The
  later-S01 interval also counts both views.
- Callers are annotation roles. S04's non-focal class can pool several whales,
  so some changes between two other whales are invisible and B's own clock can
  mix whales. Nine sw140a credits are disputed. S01 labels are local to a recording.
- A missed coda changes which pair counts as consecutive. Empty time in a table
  is not silence.
- All recordings were used before (S04 by T-3008 for overlaps, with another
  outcome). One population, in 2014, 2015, 2016 and 2018.

## Corrections

**26 December 2026.** The planned score and
the verdict are unchanged. Changed after two reviews, before publication:

| Earlier version | Now |
| --- | --- |
| "Overlaps and late entries alternate", given as the reason for the reversed direction, and "the rival of each whale's own rhythm already carries it" | Not shown. In the development set 197 of the 230 overlap-then-late cases and 198 of the 231 late-then-overlap cases have the cue on A's own coda. Where it is on another coda, overlap follows overlap in 123 cases and a late entry in 33. That the rival contains the pattern was never tested. |
| Next test: "alternation at 3 s, carry-over at 1.5 s" | Withdrawn. It would have fixed the timing fault as a prediction. |
| None of the listed studies "scored" the overlap of the next entry | T-569 asked almost the same and was missed. |
| Twin codas "affect only the fit and the secondary score" | The fit decides the May score. Refits are given above. |
| The recount "matches" all development counts and gains | It did not compare them then. It does now. |
| No word on the nine disputed credits of sw140a | Stated at the top, with the scores without them. |
| Late overlaps dropped, given as the fair version of the test (+0.0034) | That selection uses later clicks. The past-only rule gives −0.0006. |
| On A's own coda "B is mostly still clicking when A starts" | Only after an overlap. Over all such cases it is 206 of 663, 34 of 88 and 21 of 81. |

The [entry-class output](../../experiments/exchange-overlap-carry/diag.json) behind
the first row stays as it was. In May the cue alone gains +0.0030 nats over a
constant and the rival alone +0.0431, which does not show that one contains the
other.

## Closest work

- [T-569](reciprocal.md), the same question on S01, see the top.
- [T-2996](four-second-return.md) and [T-3008](restart-clock.md): a previous
  overlap does not forecast B's return four seconds after its coda, or within
  four seconds of its end. Both also use May 2018.
- [T-1806](../current/after-overlap.md): after a companion joins, it is less often
  the next to call (37% against 59%), and each whale's own clock explains about
  two fifths of that. [T-3022](../current/within-wearer.md): no switch shown within
  one wearer.
- The [guide to joining](../current/joining-summary.md) lists the studies on
  starting together. Its answer does not change.
- Open: [#3320](https://github.com/DenisSergeevitch/whales2human/pull/3320) (an
  overlap gave no reliable forecast of a third voice),
  [#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324) (a new coda
  during a pending wait), [#3319](https://github.com/DenisSergeevitch/whales2human/pull/3319)
  (where clicks fall in overlapping pairs),
  [#3282](https://github.com/DenisSergeevitch/whales2human/pull/3282) (quick second
  voice and exchange length, the "sister claim" of the plan),
  [#1534](https://github.com/DenisSergeevitch/whales2human/pull/1534) and
  [#1281](https://github.com/DenisSergeevitch/whales2human/pull/1281).

**What a fair test needs.** New tag recordings with callers assigned
independently. A forecast issued only once the previous overlap is settled, as
T-569 did. B's own silence in the rival. And more than 147 changes from more than
two dates.

Data: Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with Project CETI and
the Dominica Sperm Whale Project (S01); Gubnitsky, Mevorach, Gero, Gruber and
Diamant (S04). Field recordings by the Dominica Sperm Whale Project.

## Replay

[Commands and expected output](../../experiments/README.md#overlap-carry-over-between-changes-of-voice).
