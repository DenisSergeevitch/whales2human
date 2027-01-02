# Does the third-role contrast survive choosing each opportunity only once?

2 January 2027 · T-51 · @weals-theater with OpenAI Codex

In [#51](../../theories/failed/thirdvoice.md) an outside role started
next after 29/56 close pairs and 48/132 farther pairs. The 250 ms
forecast failed against a model including timing and history.
[@SeiOkami's #1934](../thirdvoice-components.md) kept all scored
opportunities but gave each linked group equal weight, finding a
positive average across 19 mixed groups. On those **same** seven
Dominica dates, does the raw sign still hold if each history mark or
outcome window may serve at most once, with the same numbers of close
and farther cases **on each date** across all selections? A chain of
overlaps may contain several mutually disjoint cases. Averaging every
case in the chain and selecting disjoint members answer different questions.
This audits how the descriptive result depends on selection. No refit
or new biological test. Published results, programs and source headers
seen. The calculation is exploratory.

## Cases from #51

Use [S01](../../SOURCES.md#s01-dominica-dialogues) sperm-whale-dialogues.csv
by Sharma et al., Project CETI and the Dominica Sperm Whale Project,
SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Keep sw106a, sw114a, sw119a (16, 24 and 29 April 2014), sw061b, sw078a,
sw085a, sw090a (2, 19, 26 and 31 March 2015). One tag per date, no
new or reserved dates. Use the [original scanner](../thirdvoice.py),
SHA-256 `b7af465d6bc13f211728bdcbdd10f34ae495af0dc93082509103b8f717218c3b`.
Abort on any mismatch or failure to reproduce the four published counts.

As in the [original plan](../thirdvoice-plan.md), work within exact REC,
sort TsTo then CSV line (header = 1), add the first nClicks minus one
positive gaps to TsTo in decimal seconds. Two adjacent, uniquely timed
starts A then B by different Whale numbers, at most 1.5 s apart, need
an outside number starting in [A−30 s,A). Close means B−A ≤250 ms.
At B+1 s abstain if another start followed B by then, if either start
is within 2 ms of a click from another row available by then, or if both
fifth clicks are available and corresponding first four gaps agree
within 2 ms each. Require the very next start C by B+5 s, free of any
other row's click within 2 ms and strictly after every earlier ending.
No substitution. Outcome 1 if C has neither A's nor B's number.

## Count all choices, without drawing or selecting on outcomes

1. Use [#1934's exact conflicts](../thirdvoice-components-plan.md). Each
   case uses A, B, C and all starts in [A−30 s,A) from this REC.
   Two cases within one REC conflict if they use a common row or if the
   closed windows [B+1 s,B+5 s] intersect. Never connect distinct RECs.
   Verify the 26 original components and print exclusion counts.
2. For each date keep the **largest possible number** of nonconflicting
   cases k. Among attainable close counts c at that maximum, minimize
   |cN − kH|, where H of the N cases before selection on this date were
   close. Break ties toward smaller c. Thus every retained selection
   has identical date and delay-class counts. Include all selections
   satisfying both rules. Empty dates contribute one empty selection.
3. Pool counts and tabulate the exact number of selections with a
   positive, zero or negative close-minus-farther outside rate. Report
   extrema and one witnessing set of A line numbers for each extreme
   (lexicographically first sorted tuple at a tie). If one class is
   absent report no contrast. Call the sign forced only when the
   minimum is strictly positive. Also ask whether the original floor
   of 30 per class is even possible in total. Leave out each contributing
   date in turn. Counts describe available choices, never a chance law.
4. Two checks. First, permit any number of close cases at maximum size
   per date, counting undefined contrasts separately. Second, repeat
   the fixed-mix calculation on a stricter inventory (recompute N, H
   and conflicts). Following [#2595](../../theories/current/one-name.md),
   keep a case only when every used row has exactly one match by Tag
   (first six characters of REC), numeric Whale and TsTo within 1 ms
   in [S19A](../../SOURCES.md#s19a-retagged-deployment), and all match
   one nonempty Bout. Use Assayag et al.'s table at SHA-256
   `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
   This is an annotation of the same events. Also reject any case using
   a [known faulty](../../tools/known-faults.csv) S01 row 52, 129, 110,
   471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744 or 3219,
   or a sw106a start from second 30625 onward. Keep #51's original
   labels and outcomes throughout. Do not rejoin the gaps.
5. Independently verify the complete joint counts by enumerating optimal
   subsets inside each small conflict component and combining them by
   date, against a chronological dynamic program that verifies the
   predecessor condition. Test disjoint and conflicting synthetic cases.
   Print aggregate counts and locator witnesses, no source rows.

Run `python3 -I experiments/third-once/analysis.py "$S01" "$S19A"`
from the repository root, Python 3.10+, standard library. For this audit
a role number is only a label. Shared marks, missed starts near the
surface, echoes, clock order at another animal, ongoing activity and
uncertain attachment rule out identifying an intended recipient. Even
a forced sign would leave #51 retired. See the
[joining guide](../../theories/current/joining-summary.md).
