# When both reviewers miss the same start

T-4094 · [#4094](https://github.com/DenisSergeevitch/whales2human/pull/4094)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Two reviewers inspect the gap between consecutive coda reports.
Neither finds an unreported start. How safe is it to call those
reports adjacent? In a [constructed example](../../experiments/gap-witnesses/README.md)
this shortcut turns a tendency to repeat into apparent alternation.
The true source changes 45% of the time against 50% for independent
roles at equal shares.

**Even a check that looks well calibrated can miss a reversal.**
In a [second construction](../../experiments/gap-witnesses/failures.md#a-single-transition-invisible-to-b-can-defeat-that-check),
B never detects a missed start on one particular transition. The
observable tables fit a constant sensitivity for A. They fit equally
well if A is less sensitive on that blind transition. The true
dependence parameter changes from −2/13 (excess switches) to +1/26
(excess repeats). The full marked gap observations have the same
law at every length. This is why coverage must be checked externally.

## A different way to use the same two answers

Keep both answers and the two marks bounding each gap. Compare all
consecutive pairs with the pairs on which A found nothing, B found
nothing, and neither found anything. Include the distribution of marks
two steps apart. In the [specified model](../../experiments/gap-witnesses/proof.md),
these tables identify whether the true roles switch more often
than expected under independent draws at their true proportions.
The investigators need not match A's discoveries to B's or know
either channel's sensitivity in advance.

One reviewer must have the same chance of finding each missing start
across transitions. The two checks must be independent on that missed
step. The other reviewer may favour one transition. Both must avoid
false finds. This is a population calculation on correctly ordered
records under a stationary Markov model, with independent observation
steps given the true path and enough information in the original marks.

A disagreement can reject the model. Agreement cannot establish it.
The blind-transition example above
passes that internal check in both cases.

## What to test before using this

Use a reference recording with independently established starts,
direct arrivals and source roles. Conceal selected starts from the
working list. Retain the full reference separately. Check both channels
blindly on the same gaps. On reserved encounters measure false finds,
misses by role transition, correlated failures on quiet calls, and
whether finding one start stops a reviewer looking for another.
Repeating a detector on the same noisy input is no guarantee of
independence. Include gaps with no omission and with multiple omissions.

Compare the inferred adjacency table with the reference, with uncertainty
by independent encounter. A systematic mismatch, a blind transition,
unresolved echoes, ambiguous ordering or inadequate precision should
stop the application. The [finite precision calculation](../../experiments/gap-witnesses/controls.md)
shows how demanding even a valid design can be. Without these checks
the method cannot establish biological alternation or a response.

[Plans and replay](../../experiments/gap-witnesses/README.md) ·
[Background and credit](../../SOURCES.md#s4094m-gap-checks)
