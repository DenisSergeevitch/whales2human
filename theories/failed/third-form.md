# T-3684 · When B breaks a run, whose form comes next?

**Both apparent exceptions fit an older form from A.** After repeating its own type, B gave a type different from both its own and A's latest on 2 of 18 marked returns after A switched and 6 of 45 after A repeated. In both of those two switches B matched A's **previous** type. That leaves delayed matching and shared repertoire open. Neither case shows that a whale reacted.

@ormeilu with OpenAI Codex · [#3684](https://github.com/DenisSergeevitch/whales2human/pull/3684) · 27 December 2026 · [Frozen plan](https://github.com/ormeilu/whales2human/blob/b4100bad9e2e9ad58523717b52f5b4c33f7298be/experiments/third-form/plan.md) · [Results and case locators](../../experiments/third-form/result.txt)

## Why a third type?

[T-135](type-switch.md) asked if changes spread. [T-1832](type-change-turn.md) predicted who calls next. [T-1280](repeat-dose.md) asked about adopting A's type. Here a run by B could break even without matching A's latest call. Following the [choice guide](../current/coda-choice-summary.md), [T-1111](coda-context.md) and [T-1443](wearer-heard-type.md), we asked how much that forecast gains beyond the recent histories.

Take B's last two calls Q and U of the same type. A follows U with a different type V. At 600 ms after V ends on the recorder, forecast a third type on B's next listed start within ten seconds, conditional on a usable return. We estimated A's habit of repeating from its earlier transitions in this conversation. A switch from W (A's previous call) to V should predict more third types when that habit is strong. The forecast already has A's habit, both run lengths, B's earlier changes, both tempos, local type frequencies, roles and activity. The [full rules](../../experiments/third-form/plan.md) keep a switch itself separate from its interaction with habit.

## Who returned?

Of 3,041 marks in 185 streams, 2,856 had an immediately preceding start. The adjacent-pair screen removed 2,392. Missing or unsuitable history cost 137, absence of B's repeat 95, possible shared clicks or echoes 65 and intervening activity 76. The remaining 91 decisions include 28 without a usable answer.

| A | B kept U | B matched V | B chose a third type | Unclear X | No B listed, later mark present | No B listed, near edge |
|---|---:|---:|---:|---:|---:|---:|
| Switched | 15 | 1 | 2 | 2 | 3 | 6 |
| Repeated | 32 | 7 | 6 | 5 | 4 | 8 |

An unclear return fails quality, timing or duplicate checks. Gaps are unknown even if another mark follows. A third type means neither U nor V, with copies retained as zeros. Thus 18 and 45 include copies. Dropping copies gives 2/17 versus 6/38.

## Forecast error

Each fit excludes the tested date and all dates linked through tagged individuals. Average squared error within each date and then equally across dates. Lower is better. The last column subtracts the habit interaction model's loss from the simple switch model's loss.

| Comparison | Usable | Dates | History and activity | Also switch | Also switch × habit | Gain |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 63 | 9 | .175274 | .177225 | .175100 | +.002125 |
| Without sw061b | 28 | 8 | .213086 | .220782 | .221807 | −.001025 |
| Remove copies | 55 | 9 | .185401 | .188466 | .186032 | +.002434 |
| Decision tree types | 60 | 8 | .147298 | .151406 | .150761 | +.000645 |
| No overlaps and extra lag | 15 | 5 | .228179 | .238808 | .242025 | −.003216 |

All six fitted interaction slopes were positive. Yet the primary gain against history alone was only .000174. Neither gain met .005. Deleting one connected group and refitting gave −.001025 to +.003270 against switching alone. The negative end removes 2 March 2015, which supplied 35/63 returns. Strict boundaries left both third types in one group. There is no independent sample here.

**The planned control had no exchanges.** Each of 18 switches occupied a different conversation and ordered role pair within its recording section. Switching to decision tree labels allowed four substitutions on one date, with actual error .019207 versus .019186 reassigned. A [post-score diagnostic](https://github.com/ormeilu/whales2human/commit/413686f3e0) also allowed repeat cases to donate their earlier habit to the interaction. Six switches on three dates then scored .074822 against .073444 with displaced histories. This changes which histories qualify and cannot rescue the original comparison.

## What the two returns share

The [independent recount](../../experiments/third-form/check.py) checked all 91 decisions. After seeing the aggregate scores we checked whether X matched W. CSV lines include the header as line 1.

| Tag | Q, U | W, V | X | Outcome |
|---|---|---|---:|---|
| 061b | 618, 620 | 619, 621 | 623 | X matches W |
| 103a | 3155, 3158 | 3157, 3159 | 3161 | X matches W |
| 061b | 21, 23 | 22, 24 | 26 | B kept U despite a switch |

In both third-type examples W came between Q and U, so B had already repeated once after W started. Both involve local roles 2 and 3. Neither identifies a tag wearer as B. The [role numbers](../current/one-name.md) can pool voices. The screens cannot certify source, path, arrival, hearing, movement before the cue or complete coverage. Even the recognition lag assumes the published boundary is usable then. Consecutive decisions may share history and cases on one date are correlated.

Retire the proposed forecast on these annotations. To distinguish disruption from delayed matching, seek continuously recorded pairs with independent caller assignments, movement history, verified arrival and several switches at different habit levels in the same conversation. Prespecify returns matching neither of A's last two types and keep missing follow-up separate. The present score cannot exclude an effect on such pairs.

## Replay

The Dominica Sperm Whale Project recorded these encounters. Assayag, Gero, Paradise and Diamant supplied [S19A](../../SOURCES.md#s19a-retagged-deployment). We use [the paired-row ledger](../../tools/coda-pairs.md) and [attachment bounds](../../experiments/behaviour-labels/README.md) derived from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture). All 14 dates were previously used. See the [split and digests](../../experiments/third-form/plan.md). The external table has no clear separate data licence. Obtain only the pinned CSV outside the repository. From the root with Python 3.13 and NumPy 2.3.5, set CSV to that file and run

```sh
python3 -I experiments/third-form/score.py "$CSV"
python3 -I experiments/third-form/check.py "$CSV"
```

Compare the first output with [result.txt](../../experiments/third-form/result.txt). Case rows list Q U W V X, switch and disposition, with X zero if unlisted. The second program reconstructs the original selection and compares those rows, with 91 agreements, 18 distinct switch cells, zero movable and earlier matches at 623 and 3161. This verifies arithmetic and selection on reused data. No manual decisions enter replay.
