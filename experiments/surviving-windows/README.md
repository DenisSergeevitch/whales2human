# When can run lengths identify a switching tendency?

28 December 2026 · T-4405 · Performed by: @weals-theater with OpenAI Codex

**The sign follows under factorized stopping, which these recordings
cannot check**, if the gap answers are exact and the rank condition
holds. A [trace above one](proof.md#what-the-records-cannot-test)
already forces persistence without the factorization. Arbitrary
stopping can otherwise allow opposite signs at identical full laws.
Fixed-length truncation, a fixed recording deadline and stopping
depending on elapsed time in a state can violate the model.

**Checking every gap can still leave the direction wrong if records
are grouped by length and the relative frequencies are lost.** Two
constructed mechanisms have identical conditional observations at
each length. In one, 25% of runs reaching a second mark reach a
third. In the other, 75% do. One underlying source tends to persist,
the other to alternate.

[Plan](plan.md) · [Count rule](counts-plan.md) · [Proof](proof.md) ·
[Centered guard](precision.md) · [Audit protocol](../../theories/current/surviving-windows.md)

## What is new here?

The [change excess](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks whether real neighbors differ more often than in a random
ordering at fixed counts. The [gap question](https://github.com/DenisSergeevitch/whales2human/pull/4005)
checks whether two recorded neighbors were actually adjacent.
Use the transition-dependent registration of
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031).
The [finite-level calculation](https://github.com/DenisSergeevitch/whales2human/pull/4245)
and [frequency limits](https://github.com/DenisSergeevitch/whales2human/pull/4399)
address different mixtures of stationary retained sequences.

Here one common two-state mechanism governs all runs. The recording
can **end** at any real step, including an unreported one. A missed
start leaves later evidence possible. Termination removes it. No
invented events, wrong ordering or false check results. The initial
distribution can be nonstationary. The parameter λ is the second
eigenvalue of the underlying transition matrix. Negative means
positive expected change excess in a stationary true block.

## What to keep

For all runs reaching two recorded marks, keep counts in binary
order 00, 01, 10, 11. Use a single denominator.

* H counts the first two marks.
* G counts the same pair only if a separate observer verified that
  no intervening true start was missed.
* T counts marks one and three if the third arrived. Every run
  ending at two remains in the denominator.

When H has full rank these determine a matrix similar to the
true transition multiplied entry by entry by continuation probabilities.
If continuation has a factor for the previous state and a factor for
the next, the determinant gives the **true sign**. For constant
continuation we get λ itself. If continuation may depend arbitrarily
on the transition, even perfect labels, every gap check and the
whole length distribution can agree at opposite true signs.
The [proof](proof.md) also bounds departures from the factorization.

| Information removed | Two possible λ values | What agrees |
|---|---:|---|
| Relative frequency of lengths | +1/4, −1/8 | Every conditional word and all hidden gap counts at every length |
| Link from gap answer to marks | −1/5, +1/4 | Mark law, lengths and separately the gap answers |
| The third mark | −1/4, +1/4 | First two marks, gap answer and length frequencies |
| No data removed, unrestricted termination | −1/4, +1/4 | The full recording law including its end |

Each row compares a **different pair**. Each pair has full-rank H.
The first row means that the separately normalized tables do not
carry their original sample sizes or any other information about
length frequencies. Retaining those counts is the proposed fix.

## A reproducible example

For both mechanisms in the first row choose artificial counts out
of 320 runs qualifying at two. H is (40,120,120,40), G is
(32,96,96,32). T is (25,15,15,25) or (75,45,45,75). These are
integer multiples of exact probabilities. The inferred determinants
of the surviving transition are +1/25 and −2/25. The small panels
themselves are insufficient to report a direction under the guards.

Use Python 3.11+ with its standard library and assertions enabled.
Run here. There are no external inputs, recordings or training files.

```sh
python3 -I recover.py --h 40 120 120 40 --g 32 96 96 32 --t 25 15 15 25
python3 -I verify.py
python3 -I precision.py
python3 -I independent.py
```

[recover.py](recover.py) prints abstain, trace 1/2 and determinant
1/25 on that example. Replace the three arguments with actual counts
only if the sampling assumptions hold. No automatic check can verify
independence or the continuation law.

[verify.py](verify.py) reconstructs physical probabilities and checks
all four pairs. It sums 682 joint word and full answer cells through
five marks in each of the first and fourth examples. The nonstationary
example with both survival factors has λ = −5/12 and determinant −1/10.
A neutral and a singular control return no certified direction.
Both controls use exact expectations with a zero determinant in the
sign or rank check. They check algebra alone. They cannot measure the
rate of errors in noisy panels.

The [additional plan](precision-plan.md) followed the first grid scores.
[precision.py](precision.py) checks 4,096 substitutions. On the fixed
grid of ideal panels the centered rule first certifies the direction
at 320,000 versus 32,000,000 qualifying runs for the original rule,
for each sign. Only the tested decades are compared. Every qualifying
run has a perfect adjacency check. This describes the conservatism of
the bounds on exact inputs. It gives no estimate of power.
[independent.py](independent.py) is a computational reproduction by another
Codex agent who knew these results. It matches both grids and the determinants on 297
nonsingular tables among 300 synthetic mechanisms.

Only [plan.md](plan.md) was public before the results. The exploratory
[count note](counts-plan.md) first appeared with the results. See the
[review](https://github.com/DenisSergeevitch/whales2human/pull/4405#pullrequestreview-6527810871) for an external reproduction and the distinction
between factorized and arbitrary stopping.

No date splits, speaker assignments, listener predictions or field
prevalence estimates. Recording conditions that change during a
run, selective review, false starts, echoes or different mechanisms
on different dates can invalidate these calculations. An association
with switching cannot establish hearing or response. See the
[chance guide](../../theories/current/chance-summary.md).
