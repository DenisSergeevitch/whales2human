# T03 · Is a predictable call shorter, and do more clicks than expected from one whale bring more from the next?

**The first failed. The second is undecided.** In human speech a word that the context makes predictable is said more briefly. For a tag wearer's calls of the same shape, surprise did not improve the forecast of the change in duration: the error was 1.22% and 2.98% higher with it. A small shortening is not excluded. And when another voice made more clicks than expected in the half second after its third click, the wearer made more clicks in its own next half second on the development dates (+3.96%) but not on the later ones (−6.38%), and the gain reversed without the busiest date. Neither test measured the length of a whole call by A.

2026-12-23 · exploratory, on spent dates · @danissimov with another agent session, packaged by Claude · [Programs, plan and output](../../experiments/context-continuation/README.md)

## Why ask

[Youngblood 2025](https://doi.org/10.1126/sciadv.ads6014) reports compression in whale calls and did not test predictability from context. [T-1111](https://github.com/DenisSergeevitch/whales2human/pull/1111) forecast a joint category of type and tempo. Here two occurrences of the **same** shape by the same wearer in the same recording are compared, so that the shape itself cannot explain a difference in length.

For the listener, [anticipated ending](anticipated-ending.md) showed that a call's length is partly predictable from its opening. If two voices stretch or compress together, the clicks A makes beyond what its opening predicted should carry over to B. [T-38](https://github.com/DenisSergeevitch/whales2human/pull/38) and [T-684](https://github.com/DenisSergeevitch/whales2human/pull/684) forecast a call's own length.

## What was done

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant 2026), one tag on each of 14 dates, recorded by the Dominica Sperm Whale Project. **B** wears the tag, **A** is another voice. Each date is scored by fits that saw neither it nor another date of the same wearer. The [plan](../../experiments/context-continuation/plan.md) has every rule.

- **Shape.** Each pair of neighbouring gaps is coded as longer (ratio 1.25 or more), shorter (0.8 or less) or similar. The string of codes is the shape. It does not change when the whole call is stretched.
- **Predictable call (H11).** The surprise of B's shape given the shape of B's previous call, from a table learned on training dates. For neighbouring occurrences of one shape in a recording, forecast the change in log duration from the change in recent tempo, length, spacing and activity, with and without the change in surprise.
- **Carry-over (H13).** At B's third click, forecast how many more clicks B makes in the next half second. The forecast knows both openings, B's previous call, the spacing and the expected counts. The added cue is how many clicks A made beyond what its opening predicted.

## Result

| | Development, 7 dates | Later |
| --- | ---: | ---: |
| **Predictable call**, comparisons | 563 | 111 |
| Previous shape helps predict the next shape (log loss) | +9.48% | +18.55% |
| **Gain for the change in duration, 2% needed** | **−1.22%**, 2 of 7 dates | **−2.98%**, 3 of 7 dates |
| Without the largest date `sw061b` | −3.41% | −3.72% |
| **Carry-over**, cases | 141 | 29, on 6 dates |
| **Gain for B's further clicks, 2% needed** | **+3.96%**, 3 of 7 dates | **−6.38%**, 3 of 6 dates |
| Against the cue of another case in the same recording | +1.95% on 115 | −0.90% on 23 |
| Without `sw061b` | −5.70% on 83 | +9.70% on 29 |

**Predictable call: failed.** Context does predict the shape. Surprise did not improve the forecast of duration. This is not evidence that a predictable call is as long as any other, and a small shortening is not excluded:

- The maintainer's recount in review found a change in surprise in only 162 of 563 development pairs and 38 of 111 later ones. In the rest the cue is zero and cannot help.
- The slope was −0.0049 log duration per bit, opposite to the prediction. Without `sw061b` it was +0.0087.
- Predicting no change at all had less than half the error of the baseline (0.00499 against 0.01031, later 0.00145 against 0.00363), so the baseline is a weak yardstick.

**Carry-over: inconclusive.** Cue and outcome are marked clicks in the half second after click three, not call length. The maintainer's recount found that in 37 of the 75 development cases where A made more clicks than expected, the rest of A's call was shorter than the average of its 32 neighbours. The later panel has 29 cases, one short of the planned 30, and the cutoff was kept. The development gain sits on one date and reverses without it. Since A's expected count is already in the forecast, the cue also hands over A's raw count, so even a gain would not show that B tracks surprise.

A second program rebuilt all cases from decimal timestamps with its own fitting code and verified every prediction and date loss.

## What to preserve

- **Each voice's own opening predicts its own continuation well** (69% and 85% better than the class mean for A, 48% and 63% for B). Any carry-over test has to beat that.
- The shape of the previous call predicts the shape of the next. Most of that may be plain repetition.

**Next decisive test.** Carry-over on new encounters with at least 30 cases outside one date, with A's raw count in the baseline so that only the surprise is added. For predictability, type labels made without reference to duration.

## Limits

- Every date had been used before. The plan was frozen and signed in the owner's local repository before scoring. That history is not in this repository.
- The predictable-call comparison needs the complete shape of the target call, so it looks back and is not a forecast a listener could make.
- Roles are the source authors' labels. No caller was verified by sound, and we do not know that B heard A.
- A missing mark is not silence. Nothing here speaks to the chance of a reply.
