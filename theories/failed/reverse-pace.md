# T-219 · Another voice did not follow the tag wearer's calling pace

**Knowing how fast the tag wearer had just been repeating its codas did
not improve a forecast of when another voice would call next.** The forecast
gained +0.000245 in date-averaged squared log error on 562 events and six
dates. That gain came from the two 2014 dates left (36 events). It lost on
all four 2015 dates (526 events). 886 of 1,000 within-recording shuffles of
the cue did at least as well. The wearer's *future* period, which had not yet
happened at prediction time, did better than the real cue.

*Corrected after review.* The [earlier version](#earlier-version-as-first-scored)
scored 563 events. It reported +0.001966, 3/7 positive dates and 809/1,000
shuffles. It had not checked that the recipient's previous coda had
ended by τ, as the plan requires. The verdict is unchanged: **fail**.

[Plan](../../experiments/reverse-pace-plan.md) (first commit, unchanged) ·
[scorer](../../experiments/reverse_pace.py) ·
[commands](../../experiments/README.md#reverse-pace) · owner @Takexito ·
[#219](https://github.com/DenisSergeevitch/whales2human/pull/219) · parents: the recipient goal in [AGENTS.md](../../AGENTS.md) and
[T02 shared rhythm](../current/shared-rhythm.md).

## The question

A sperm whale often repeats codas at a fairly steady interval, its calling
*pace*. Suppose the tag wearer has just sped up. Does another whale in the
same recording then shorten its own coda-to-coda interval?

The tag wearer's own codas are the best-attributed calls in the
[Dominica dialogue table](../../SOURCES.md#s01-dominica-dialogues). That
makes the wearer the most reliable *caller* available in the table. Here
the recipient is each other local voice (role 2, 3 or 4) in its own
recording. The companion PR [#214](https://github.com/DenisSergeevitch/whales2human/pull/214)
tested the opposite direction, with the wearer as recipient. That forecast also
failed. This page covers only the reverse direction.

- **Prediction time** τ: the end of the recipient's current coda.
- **Outcome**: `ln T`, the time from the start of that coda to the start of
  the recipient's next annotated coda, at most 30 s later.
- **Baseline**: the recipient's previous period `ln P`, the number of
  codas by other roles that finished in the last 10 s, and the length of
  its current coda.
- **Cue added**: `ln Q`, the wearer's latest start-to-start period. It
  uses only the wearer's two most recent codas that had **ended** by τ.
  The latest of them had to end within 10 s of τ.
- Ridge regression, leave one recording date out, seven development dates.

## Result

| Test | Gain in MSE (ln period) | Comparison |
| --- | ---: | --- |
| 6 dates, 562 events | +0.000245 | shuffle q95 +0.008362; 886/1,000 shuffles ≥ observed |
| Dates with positive gain | 2/6 | needed 5 of 7 |
| Folds with positive cue coefficient | 5/6 | needed 5 (passes) |
| Without 2015-03-02 (355 events), refit on 5 dates | −0.002426 | 2/5 positive |
| Wearer's future period (unheard), same 496 events | +0.002874 (5/6 dates) | real cue −0.000619 (2/6) |
| Another non-wearer's period instead, same 176 events | −0.020758 (0/3) | wearer cue −0.006618 (1/3) |
| Power: inject 25% following | +0.017739 (5/6) | the design can detect it |
| Also block any-role duplicates, 541 events | +0.000213 (2/6) | — |

Criteria (a) gain above the shuffle 95th percentile and (b) at least 5 of
7 positive dates both failed. Only six dates now have a scored event, so
(b) could reach at most 6. **The forecast fails.** The third-voice and
any-role rows are unchanged because the removed case was already outside
those subsets.

### By date

| Date | Tag | Events | Gain | Cue coefficient |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a | 23 | +0.005651 | +0.0205 |
| 2014-04-24 | 114b | 13 | +0.002854 | +0.0255 |
| 2014-04-29 | 119b | 0 | — (see below) | — |
| 2015-03-02 | 061b | 355 | −0.002402 | −0.0164 |
| 2015-03-19 | 078a | 53 | −0.001162 | +0.0300 |
| 2015-03-26 | 085a | 104 | −0.001233 | +0.0353 |
| 2015-03-31 | 090b | 14 | −0.002236 | +0.0282 |

The small positive average rests on the two 2014 dates left. The plan
weighted every date equally. All four 2015 dates lost. On 2 March 2015,
which holds 63% of events, 8 of 13 recordings lost under that date's
held-out fold. sw061b003, the largest with 176 events, lost (−0.001759). The coefficients were mostly positive. That is the direction
pace following would predict, but too small to reduce error on new dates.

## The rival: shared pace

Every date with both classes showed the recipient's next period shorter,
relative to its previous one, when the wearer had been faster (`Q < P`).
The median `T/P` was 0.890 vs 1.057 on 2 March 2015, 0.933 vs 1.087 on
26 March and 0.985 vs 1.077 on 19 March. This raw pattern is what
following would produce. It is also *consistent with* two simpler
explanations:

- **Regression toward the recipient's usual period.** `Q < P` often means
  the recipient's previous period `P` was unusually long.
- **A pace shared by the whole recording.** Bursts of activity speed up
  everyone at once.

The forecast already includes `ln P`. With that included, the cue did not
help. The future-period placebo carried more information than the real
cue. That too is consistent with pace shared across the recording rather
than a response to what had been heard. It cannot identify the cause.
The design was sensitive enough. Injecting 25% following raised the gain
to +0.018 on 5/6 dates (earlier version +0.026 on 6/7).

## Exclusions and coverage

All 3,840 S01 rows are accounted for:

- 2,453 rows are on the seven development tags.
- 577 rows are on the other tags of those dates. They were read only to
  flag duplicates.
- 810 rows on other tags are unused.

Of the 2,453 development rows, 860 are role 1 (cue or context) and 1,593
are recipient codas. Those 1,593 = 562 retained + 133 first in its
recording + 43 previous period outside 0.5–30 s + 113 no later annotated
coda + 1 next start before τ + 36 next period over 30 s + 693 no wearer cue
in the last 10 s (671 with no wearer coda ending in the last 10 s, and
22 with one that recent but no second wearer coda finished by τ) + 9 wearer
period out of range + 2 blocked as duplicates +
1 previous coda still running at τ (`prev_open`, post hoc, see
[below](#previous-coda-still-running-at-τ)).

- **Coverage.** The dialogue table is a partial annotation. A recipient
  coda with no annotated next coda within 30 s is **unknown** and
  abstains. It is never coded as silence (149 cases). An unannotated
  stretch cannot supply a cue, so it produces no event.
- **Cross-view duplicates.** A role-1 coda on a development tag that
  matches a role-1 coda on another tag the same day (equal click count,
  every gap within 2 ms) is flagged on both sides. Flags were 37 on each
  of 119a/119b, 8 on each of 090a/090b, and none elsewhere. A case
  touching a flagged row in its history, cue, target or activity window is
  blocked. **This removed 2 cases.** Blocking matches against any role on
  the other tag as well removes 21 more (22 in the earlier version). The result does not change
  (+0.000213, 2/6 dates).
- **Dominant date.** 2 March 2015 was dropped from training and testing,
  and the model refitted on the other five dates. The gain fell to
  −0.002426 (earlier version −0.003675 on six).

## What this cannot show

- Roles are annotators' local labels. A non-wearer role can pool several
  animals, and role 1 is presumed, not verified, to be the wearer. The tag
  recording a coda does not show that the recipient heard it.
- The S01 development dates have been used before for other timing
  questions, so this test is **exploratory**. No independent transfer set
  exists for this direction. The 2023 birth encounter has no tag wearer,
  and the six later S01 dates are spent.
- A small amount of following is not excluded. The result rules out a
  forecast-useful effect of this form on these recordings. It does not
  rule out every kind of pace coupling.

## Forward direction for comparison (descriptive)

The same code with role 1 as recipient and the most recently finished
other role as caller scored 491 events. The gain was −0.000388, positive
on 4/7 dates. Neither direction showed a usable effect.

## Next decisive test

Use paired tags on new dates where both voices are assigned independently
of timing, for example by pulse interval and arrival direction. Use the
caller's *natural* pace changes as the cue. Pre-register the unheard
future-period placebo as the primary comparison.

## Deviations from the plan

### Previous coda still running at τ

The plan defines a coda's end as its start plus the sum of its click gaps
and requires every feature coda to finish by τ. The previous period `P`
uses the recipient's previous coda `b_{k−1}`. The first scored version
did not check that coda's end. A review of #219 found one case where it
mattered. In sw119b001_1020, S01 row 3514 (header = 1), role 2, starts at
1033.3636 s. Its six clicks include ICI5 = 6.95 s, so its gaps sum to
8.1042763 s and it ends at 1041.4678763 s. The forecast for the next role-2
coda, row 3516, is made at τ = 1040.2543922 s. By the plan's rule the
previous call was still running. That case was the only event on
29 April 2014 and so supplied a whole date to the equal-date average.

**Source discrepancy.** Row 3514's own `Duration` field is 1.1542763 s,
which equals the sum of its first four gaps. The table does not show
whether the 6.95 s fifth gap or the `Duration` is wrong. The plan's rule
uses the gaps, so we follow it. Among all 3,840 S01 rows, this
is the only one whose `Duration` and gap sum differ by more than 10 ms.
Recorded in the [S01 use log](../../SOURCES.md#use-log); the source file is
unchanged.

**Fix (post hoc, after scoring).** Both [reverse_pace.py](../../experiments/reverse_pace.py)
and [reverse_pace_check.py](../../experiments/reverse_pace_check.py) now
exclude a case whose previous recipient coda ends after τ, as `prev_open`,
checked after `dup_block` so that no frozen reason count changes. It removes
exactly this one case. Every other feature coda was already restricted to
those ending by τ. The fix follows the frozen text rather than a new
choice, but it was made after the outcome was known. `--as-scored`
reproduces the earlier version exactly.

### One-click recipient coda

The plan did not say what to do with a one-click recipient coda, whose
duration is zero. There is one: S01 row 1908, sw085a003_20590, role 2.
The primary floors its duration at 1 ms. The independent check excludes
it instead. This is separate from the end check. With both exclusions
(`--drop-one-click`, 561 events) the gain is −0.000161, positive on 2/6
dates. 915/1,000 shuffles did at least as well, and the result was
−0.003146 without 2 March 2015. The placebo gave +0.002951 against
−0.001353 for the real cue. Every variant gives the same verdict,
**FAIL**. No threshold or feature changed after scoring.

### Earlier version (as first scored)

Kept visible as published before the review (`--as-scored`). It scored 563
events on seven dates, including the 29 April case above.

| Test | Gain in MSE (ln period) | Comparison |
| --- | ---: | --- |
| 7 dates, 563 events | +0.001966 | shuffle q95 +0.010499; 809/1,000 shuffles ≥ observed |
| Dates with positive gain | 3/7 | needed 5 |
| Folds with positive cue coefficient | 6/7 | needed 5 (passes) |
| Without 2015-03-02 (355 events), refit on 6 dates | −0.003675 | 2/6 positive |
| Wearer's future period (unheard), same 497 events | +0.005226 (6/7 dates) | real cue +0.000921 (3/7) |
| Power: inject 25% following | +0.026253 (6/7) | — |
| One-click variant, 562 events | +0.001657 (3/7) | 854/1,000 shuffles; −0.005613 without 2 March 2015; placebo +0.005315 vs +0.000351 |

By date it gave +0.005794 (2014-04-16), +0.002871 (2014-04-24),
+0.011768 on the single 2014-04-29 event, −0.002020 (2015-03-02),
−0.001175, −0.001220 and −0.002257. sw061b003 lost −0.001467. The verdict
was also **FAIL**.

## Independent check

A separate agent wrote [reverse_pace_check.py](../../experiments/reverse_pace_check.py)
from the plan text and a list of operational definitions, without reading
the scorer. It reproduced the following to six decimals against
`reverse_pace.py --drop-one-click`, both with the end check and with
`--as-scored`:

- the duplicate flags (90 primary, 161 any-role) and the full
  reconciliation;
- every date's count, both MSEs and the cue coefficient;
- the dominant-date refit, the placebo, the power check and the any-role
  sensitivity.

Its 200 shuffles (93% at least as good, q95 +0.008202; earlier version 87%,
q95 +0.010611) agree with the 1,000 in the scorer. This is a calculation check on the same recordings,
not a replication.
