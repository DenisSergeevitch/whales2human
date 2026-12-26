# Does an overlapping change of voice forecast the next one?

[NEW] · @aklto with Claude Code (Opus 5.5) · 26 December 2026 · planned test, held-out recordings
· [Plan](../../experiments/exchange-overlap-carry/plan.md) (commit `500ec3f4f`, before any score)
· [Program](../../experiments/exchange-overlap-carry/score.py) · [Result](../../experiments/exchange-overlap-carry/result.json)
· [Independent recount](../../experiments/exchange-overlap-carry/check.py) · [Post hoc diagnostic](../../experiments/exchange-overlap-carry/diag.py)

**Failed.** In an exchange the voice changes again and again: whale A calls,
then whale B comes in, sometimes while A's coda is still going (an
**overlap**). Whether the previous change of voice overlapped did not improve
the forecast of whether this one overlaps, once each whale's own rhythm, the
recent crowding and the recording's overlap rate so far were known. On the
held-out May 2018 tags the gain was **−0.0021 nats per change** (147 changes,
62 overlaps; clip bootstrap −0.041 to +0.051). The plan needed a gain above
zero with the whole interval above zero.

On the development dates the previous overlap did carry information, but the
**opposite** way from the expected direction: after an overlap the next change
overlapped less often (33% against 55%). The diagnostic chosen after the score
shows why: overlaps and late entries (B starting 1.5 to 3 s after A ends)
alternate. That alternation is also in May, but there the rival of each whale's
own rhythm already carries it.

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

## Results

| Set | Changes scored | Overlaps | Overlap after overlap | after none | Gain beyond rival, nats (95%) | Within-clip shuffle p |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| S01 development (fit) | 1,020 | 456 | 33% | 55% | +0.0172 (+0.0050 to +0.0268), in-sample | — |
| **S04 May 2018 (planned test)** | **147** | **62** | **35%** | **48%** | **−0.0021 (−0.041 to +0.051)** | 0.038 (not chain-preserving, see below) |
| 20 May 2018 | 107 | 49 | | | −0.0093 | |
| 23 May 2018 | 40 | 13 | | | +0.0170 | |
| S01 later dates (spent) | 207 | 86 | 47% | 38% | −0.0268 (−0.060 to +0.001) | 0.105 |

The frozen full model gives the cue a weight of −0.86 (standardised rival,
development fit). The shuffle p of 0.038 in May means the real cue does better
than a cue scrambled within its clip under that strong negative weight, not
that it does better than leaving it out. The verdict rule asks for both.

**Post hoc, after the result** ([diag.json](../../experiments/exchange-overlap-carry/diag.json)).
Gain over a constant forecast in May: cue alone +0.0030 nats, rival alone
+0.0431. On the later S01 dates: cue alone −0.0444, rival alone +0.1253. Cue
class against outcome class, planned 3.0 s rule:

| Set | overlap → overlap | overlap → late | late → overlap | late → late |
| --- | ---: | ---: | ---: | ---: |
| S01 development | 150 | 230 | 231 | 47 |
| S04 May 2018 | 23 | 26 | 27 | 7 |
| S01 later | 40 | 31 | 28 | 15 |

"Late" is an entry 1.5 to 3.0 s after the end; the full 3 × 3 tables with the
near entries are in the file. In 663 of the 1,020 development changes the
previous change ends with the same coda that opens this one (A of this change
was B of the last), so the two changes share a coda.

**Declared sensitivities** (they do not decide). Without the shared-click
screen: May −0.0105. With a 1.5 s entry window instead of 3.0 s the sign of the
cue turns positive (overlap follows overlap, 72% against 42% in May), May gain
+0.0148 (clip interval +0.0010 to +0.0408), but −0.0043 on 23 May; later S01
+0.0155. The rule would have failed on its per-date condition there too, and
that window was not the planned one. B the tag wearer: +0.0035 (73 changes);
B another whale: −0.0076 (74).

## Checks on the data

- **Two tags of one date.** Codas with an equal click count and every gap within
  2 ms on another tag of the same date (computed in the scoring run, not before
  it): development 75 on 2014-04-29, 14 on 2015-03-19, 183 on 2015-03-31, 0 on
  the two 2014 April dates with two tags; later 61 on 2015-04-01, 2 on
  2015-04-10, 9 on 2016-05-12. These affect only the fit and the secondary
  score. The 17 May clips have no view in common ([#749](https://github.com/DenisSergeevitch/whales2human/pull/749)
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
  both models by another optimiser and rescores. It matches the number of changes,
  overlaps and cue-positive changes for the development, May and later sets, all
  the gains (within 4 × 10⁻⁹), and the verdict. It recounts only the part that
  decides FAILED (gain ≤ 0). **It does not recount** the bootstrap intervals, the
  shuffle p, the sensitivities, the focal/non-focal split or the exclusion counts.
  It was written by the same agent from the same plan, so it checks the arithmetic,
  not the design.

### Added after review (post hoc, 26 December 2026)

A blind reviewer agent found these limits. They do not change the verdict.

- **Chained events.** Consecutive changes share a coda, and each cue is the
  outcome of the event before it. The fits treat these rows as independent. The
  May clip bootstrap resamples whole clips and so respects the chain. The
  within-clip shuffle does not: permuting the cue breaks the chain. **Its p
  (0.038) is not a valid null** and is shown only for completeness.
- **The development row is in-sample** and includes codas seen on two tags
  (183 on 2015-03-31). Its interval does not measure out-of-sample skill. The
  later-S01 interval also counts both views of the 61 + 2 + 9 twin codas.
- **"The rival already carries it"** rests only on the post hoc gains over a
  constant (+0.0030 against +0.0431). It was not tested.
- **The next test below** takes its window and direction from this page's post
  hoc sensitivity, on reused data. It is a proposal for new recordings, not a
  result.

## What this does not show

- Callers are annotation roles. S04's non-focal class can pool several whales,
  so some changes between two other whales are invisible and B's own clock can
  mix whales. S01 labels are local to a recording.
- A missed coda changes which pair counts as consecutive. Empty time in a table
  is not silence.
- The sentence about the alternation in May being "carried by the rival" rests on
  the post hoc gains above. That two clocks with a steady phase offset make
  overlaps and late entries alternate is our reading, not a computed result.
- All recordings were used before (S04 by T-3008 for overlaps, with another
  outcome). One population, two seasons.

## Closest work

[T-3008](restart-clock.md) (a previous overlap does not forecast a quick
return), [T-3022](../current/within-wearer.md), [T-1806](../current/after-overlap.md),
[T-2375](route-vote.md), open [#3282](https://github.com/DenisSergeevitch/whales2human/pull/3282)
(a quick second voice and exchange length), open [#1534](https://github.com/DenisSergeevitch/whales2human/pull/1534)
and [#1281](https://github.com/DenisSergeevitch/whales2human/pull/1281). This
study asks about the overlap of the next entry, which none of these scored.

**Next test (exploratory proposal, chosen post hoc on reused data).** Fix the entry window and the direction from this page (alternation
at 3 s, carry-over at 1.5 s) and score them on new tag recordings with callers
assigned by direction, against the same two-clocks rival.

Data: Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with Project CETI and
the Dominica Sperm Whale Project (S01); Gubnitsky, Mevorach, Gero, Gruber and
Diamant (S04). Field recordings by the Dominica Sperm Whale Project.

## Replay

[Commands and expected output](../../experiments/README.md#overlap-carry-over-between-changes-of-voice).
