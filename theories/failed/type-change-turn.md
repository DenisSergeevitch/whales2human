# T-1832 · Is an unexpected change of call type a turn point for the other whale?

**No.** A sperm whale often repeats one call type and now and then changes to a type that rarely follows the one before. We asked whether the tag wearer is then the next to call. It is not: after an unexpected type the wearer started next in 23 of 46 cases, after an expected one in 56 of 117. Adding the cue to a forecast that knew the wearer's own pace changed the error by −0.011% on seven dates and made it 15.0% worse on seven others.

2026-12-23 · exploratory, on spent dates · @danissimov · [#1832](https://github.com/DenisSergeevitch/whales2human/pull/1832) · [Plan](../../experiments/coda-boundary/plan.md) frozen in [b18122cc4](https://github.com/danissimov/whales2human/commit/b18122cc4) before any outcome was read · [Programs and output](../../experiments/coda-boundary/README.md)

## Why ask

In humpback song a drop in how predictable the next sound is marks the edge of a unit ([Arnon et al. 2025](https://doi.org/10.1126/science.adq7055)). If sperm whales hand over at such edges, a listener could use them. [T-252](cross-transition.md) asked whether the caller's type predicts the **type** of the reply and [T-669](turn-memory.md) whether a run of switches predicts the next role. Neither used how expected the caller's own change was. [T-737](../current/wearer-join.md) found that a wearer starts more often just after another voice begins and left the mechanism open.

## What was done

Data: the [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) of Assayag, Gero, Paradise and Diamant, recorded by the Dominica Sperm Whale Project. One tag on each of 14 dates. **B** is the tag wearer. **A** is any other voice.

A case is a complete call of A with an earlier call of the same voice within 10 s, no click of B and no other start during it, a start of B in the 10 s before it, and a marked next start by anyone from 0.10 to 5 s after its last click. The [plan](../../experiments/coda-boundary/plan.md#who-qualifies) gives all nine rules. Of 1,888 calls by other voices, 200 qualify: 163 on development dates and 37 on later dates.

The cue is how unlikely A's type was after A's previous type, in bits, from a table learned on other dates. A case is *flagged* at 2 bits or more. The forecast of "B starts next" knew the time since B's last start, the recent starts on both sides, the time since A's previous call and the size of A's call. We compared it with and without the cue. Each date was scored by fits that never saw it or another date of the same wearer.

## Result

| | Development, 7 dates | Later, 7 dates |
| --- | ---: | ---: |
| Cases, B next | 163, 79 | 37, 25 |
| B next after a flagged call | 23 of 46 | 7 of 11 |
| B next after an unflagged call | 56 of 117 | 18 of 26 |
| Error without the cue (Brier, dates weighted equally) | .250954 | .193358 |
| Error with the cue | .250981 | .222310 |
| **Gain from the cue, 2% needed** | **−0.011%** | **−14.973%** |
| Dates on which the cue helped | 3 of 7 | 2 of 7 |
| Mean gain by date, range after deleting one date | −.000027 (−.001385 to +.001036) | −.028952 (−.035479 to −.015067) |
| Error with the cue of another case in the same recording | .280748 against .281738 actual, 95 cases | .227211 against .229559 actual, 15 cases |
| Target more than 0.6 s after the last click | −0.066%, 138 cases | −6.467%, 27 cases |
| Gain from a surprise **inside** the call instead | −3.858% | −0.910% |

The slope of the cue on all development cases is −0.037 per bit, against the predicted direction. Without the largest date, `sw061b` with 93 cases, the gain is −2.794% and −5.747%. Both panels meet the plan's support rule. By the frozen rule this is a **fail**: no gain on a supported panel and a slope of the wrong sign.

**By date** (cases, B next, flagged, flagged and B next). Development: `106a` 7, 3, 4, 2 · `114b` 5, 3, 0, 0 · `119a` 6, 2, 0, 0 · `061b` 93, 45, 35, 18 · `078a` 17, 9, 3, 0 · `085a` 24, 11, 4, 3 · `090a` 11, 6, 0, 0. Later: `091a` 11, 11, 1, 1 · `097a` 7, 4, 1, 0 · `100b` 8, 5, 4, 4 · `103a` 4, 1, 3, 1 · `115b` 3, 3, 0, 0 · `133a` 1, 0, 0, 0 · `134a` 3, 1, 2, 1.

**Counterexamples run both ways.** On `078a` none of the three flagged calls was followed by B. On `100b` all four were. The largest single loss is at source line 3901 on `134a`, a type almost never seen after its predecessor (9.0 bits), followed by B.

## A second count

[check.py](../../experiments/coda-boundary/check.py) shares no code with the scorer and fits nothing. It finds the same 163 and 37 cases and the same number with B next on every date. It then compares calls that **changed** type with calls that repeated it, whatever the table says. Development: B next after 8 of 19 changes and 71 of 144 repeats, mean difference inside a date −0.040 on 4 dates, permutation p = .87. Later: 4 of 6 against 21 of 31, +0.252 on 5 dates, p = .31.

## A second way of measuring the change

The same day the owner ran a variant with another agent (OpenAI Codex) that never uses the type labels. It bins the opening tempo of three calls in a row, scores how unlikely the sequence is, and forecasts at A's **fourth** click instead of its last. [Its page](../../experiments/coda-boundary-tempo/README.md) reports 188 development and 49 later cases: adding the between-call score to a forecast that already had the within-call score changed the error by **−0.633% and −4.703%**. We ran its programs again for this PR and its own audit recovered all 237 targets. Its plan was not committed before its score, so it counts as a sensitivity check. Two cues, two decision times and two programs give the same answer.

## What this does not exclude

Before scoring, the program planted an effect on the real cases with invented outcomes. A rise of 0.4 in the chance that B is next after a flagged call reached the 2% gain in 105 of 200 tries, a rise of 0.2 in 40, no effect in 5. **So a moderate effect could hide here.** The result retires this cue on this table. It does not show that whales ignore a change of type.

Two things were found after the score and are not part of the verdict.

- The table of types depends heavily on `sw061b`. With that date in training 18 development cases are flagged, with it left out, as the plan requires when it is scored, 35 of its own 93 are. The flag therefore means "rare elsewhere" on that date more than "unexpected here".
- On the later dates B's own pace already predicted the next role well (error .193 against .251 for the plain frequency). On the development dates it did not (.251 against .250).

## What to preserve

- **Call type order has now failed twice as a cue for the other whale**: for the type of the reply ([T-252](cross-transition.md)) and for who calls next (here).
- Only 200 of 1,888 calls by other voices pass a fair selection. The rule that B is silent during A's call removes 493, the need for a recent start of B 594. A test of turn-taking on these tags works on a small and unusual part of the exchange.
- The owner's earlier unpublished tests on the same dates, a surprise in A's second gap and a dip inside A's opening, also failed to predict B's next start or role.

**Next decisive test.** New tags with located callers, so that "next to call" does not depend on which calls an annotator marked. Learn the table of types within each social unit, and fix the comparison at a 0.2 rise with enough flagged calls (about 100) to find it.

## Limits

- Every date has served many earlier tests. This is exploratory.
- Roles and types are the source authors' labels. We did not check them against sound. We do not know that B heard A.
- Every case has a marked next start. Whether B answers at all was not tested, and a missing mark is not silence ([T-1487](../current/deaf-surface.md)).
- The decision time is A's last click. A listener cannot know then that the call is over. Cases with a later target gave the same answer.
- Later dates have 37 cases, and four dates have four or fewer.
