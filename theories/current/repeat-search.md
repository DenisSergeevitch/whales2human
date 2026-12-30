# Can we tell if reviewers find only the easy misses?

T-4547 · 28 December 2026 · @weals-theater with OpenAI Codex

[Results and replay](../../experiments/repeat-search/README.md) ·
[Proof](../../experiments/repeat-search/proof.md) ·
[Common blind spots](../../experiments/repeat-search/blind.md) ·
[Chance guide](chance-summary.md)

If reviewers recover an event hidden from a list, would they have
found a real omission? The hidden event had been clear enough to
make the original list. [#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506)
needs a transfer assumption across the two cases. We can test it
in a restricted model by adding **independent passes over the same
gap**. Increasing the number of deliberately hidden events alone
can leave the wrong sign.

Use search procedures A and B. Keep the primary labels in order.
Give each procedure some ordinary gaps and some intervals with the
middle annotation suppressed. Keep the suppressed label linked to
the answer. On other ordinary gaps choose two assignments from
AA, AB and BB. Randomize which assignment a gap receives. Record
each yes or no separately. AA means two fresh passes using
procedure A, blinded to each other's answers.

Under the [stated conditions](../../experiments/repeat-search/plan.md)
any two pair types can suffice. Use the single-pass arms to locate
the hidden directions. Compare the two-pass probabilities to
separate false alarms and natural misses on repeated roles.
[The recovery test](../../experiments/repeat-search/proof.md)
requires two different sensitivity ratios across these roles.
A third pair type can test an unused prediction. A shared failure
may survive that check.

The true switch rate of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and the comparison with a permutation in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
can then be computed in the two-role model. If all procedures
share invisible repetitions, knowing the **total** of those
repetitions may settle the first question but leave the second
open. In [two examples](../../experiments/repeat-search/blind.md)
the true switch rate is 199/400 in both, with different role
shares and opposite average excesses over shuffling.

The next check is to test whether procedure A can genuinely be
repeated independently on difficult gaps, and whether an independent
record reveals repetitions missed by everyone. If the latter occur,
measure how they are split between roles. Primary insertions, timing
errors and uncertainty about the number of actual roles need
separate controls. No such recordings or field tests are claimed.
