# Check one-tag selection in S19A

Retrospective correction, @loglapa with Codex. The review results
were already known before this branch was opened.

[Date aliases in T-2793](../one-day-two-names/README.md#the-trap)
could defeat one-tag selection in the five adjacent-coda comparisons
#4168–4171 and #4173. Check the retained rows against the
[T-3074 register](../../tools/coda-pairs.md). Any retained direct
pair refutes complete separation. Compare the primary statistics on
the same rows under the original selection, after collapsing connected
components and after normalizing dates before tag selection. Check
that the last choice leaves no direct pairs. Do not change the
five-second gap limit, grouping or correlation rule.

Include the same loader fix for #4195 and #4197–4200 if they use the
same raw keys. Verify applicability to both scripts at every pinned
head. Leave full rescoring and verdicts separate. No new encounters
or inference about a listener's movement.

## Follow-up after review, before the five IPI replays

The adjacent-call guards changed in #4220. On the same S19A dates,
the remaining five loaders may change the sample without changing
the verdict, or may move a guard across its gate. Replay the pinned
score and separate count check for #4195 and #4197–4200 before and
after each existing patch. Keep all original seeds and gates. Reject
numerical agreement if a count differs, a defined mean becomes missing
between implementations or the absolute difference reaches 1e-12.
Report every primary mean, guard crossing and verdict change, including
none. These ten runs reuse one table. They cannot verify click arrivals.

## Does the calendar correction also remove suspect wearer labels?

[T-4389](https://github.com/DenisSergeevitch/whales2human/pull/4389)
flags 25 S19A wearer credits on sw106a at or after 30,625 seconds.
On the same 14 dates as T-4220, test whether the calendar rule alone
protects all five lag-one comparisons (#4168–71 and #4173). One
retained comparison touching such a row refutes protection. The rival
is that date normalization selects another tag or none of these marks
enter an eligible pair.

Before counting, retain the original tag selection, row order, gap
rule and group keys. Mask any pair touching a flagged row, never bridge
the gap. Compare raw and normalized selection, report flagged rows
and pairs, and repeat the five primary day-level summaries. Verify
pair membership independently. Stop if the 25-row flag cannot be
reproduced. No new biological test or inference about tag attachment.
