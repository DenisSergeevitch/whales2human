# What if a final click can belong to the wrong call on either shore?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory audit design for
[T03](../../theories/current/endings.md). On the same 61 spent dates as
[#223](../../theories/failed/advance-warning.md), [#1700](../../theories/current/w01-tail-omission.md)
and [#5604](../w01-audit-budget/README.md) I expect that verifying only Pacific
endings, even all of them, cannot protect the reported difference once a
Dominica call can also lose a wrongly assigned last click. The question is
which mix of blinded checks would suffice and whether it can survive losing
one date or one year of the checks. A positive worst-case margin for a
Pacific-only schedule would refute the expectation. Earlier reports, the
source headers and example date counts have been read. No scoring of
new audio, split, animal, translation check or inference about missing responses.

## Fix the printed comparison

Read [the date table](../runs/2026-12-20-w01-advance-warning/by-date.csv)
after LF normalization, SHA-256
`2195762af14744c7a9d9e2e1dfb867bcbc4dc877145c5e6fe56bec6db8c28e6f`.
This is a decision about that table. No rescreening or new forecasts.
Keep all and only S01 (5 dates, 115 eligible) and S02 (56, 354).
Keep #223's first gap of at least 100 ms ending on click nine or later
and eligibility fixed. Advance means one or two marks remain after that
alarm. Denominator includes abstentions. Score each archive by the mean
across its dates of advance / eligible. Require Dominica minus Pacific
strictly positive. Keep the dates in the score when checks are lost.

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., Project CETI
and the Dominica Sperm Whale Project, has 16 April 2014 and 2, 19, 26, 31
March 2015. S02 is [Hersh et al. and Pacific teams](../../SOURCES.md#s02-pacific-codas),
all full S02 dates listed in the table. Use these as printed, no partial
date imputation. [Known faults](../../tools/known-faults.csv) survive:
#223 removed 11 duplicate views, other copies or missed marks may remain,
and coarse Pacific timing can affect the original alarm. No new dates
inferred from other views, no scoring S03. In sensitivity drop 2 March 2015
(largest Dominica date) and 5 August 2000 (largest Pacific date) separately
and together, renormalizing each archive. Also omit 2 October 1992, the
only listed Pacific date in the coarse June 1992 to April 1993 period.

## Errors the reviewers must cover

Allow zero or one edit strictly after the alarm per call, independently.
Append a missed click or remove the final mark as belonging to another
source. No changed history, alarm, eligibility, number of calls or removal
of the alarm itself. A Dominica advance can always be lost: remove when
one remains, append when two remain. A Pacific terminal can gain by
appending. A Pacific early alarm can gain by removal only with three
remaining. The summary merges three with longer tails. Solve twice, allowing
all early alarms to gain for a conservative sufficient design and none for
a lower bound. These are limits from this table alone. Other outcomes
stay fixed in the least favourable reading. No rule for actual edit frequency.

A check verifies all marks after the alarm and excludes any further mark
of that call, including evidence of the emitting source and sufficient
follow-up. Clean checks only. A confirmed error or unresolved call earns
no protection. Cost one per call. Freeze the counts to check in each
date and category before reviewing. No clip identifiers here. One clean
check protects 1/(dates in archive × eligible that day). A lost block
removes exactly its protected weight. No loss, any one ISO date and any
one calendar year across both archives are separate designs.

Minimize total cost with integer counts. For a given cap on protected
weight per block, take the highest-weight checks within each block that
fit as a sorted prefix. Then take the highest weights globally up to
budget. Enumerate every block prefix sum as cap. Subtract the actual
largest block to test the guarantee. Break ties by date, then terminal
before early, and take the first passing cap in ascending order at
minimum budget. Compare with Pacific-only full verification and the
unrestricted weight order. Report a witness, worst gap, best gap one
check short and full-verification ceiling if impossible. Recompute by
an independent integer dynamic program. Check a removable last mark,
a two-left addition, an early call too long to fix and a lost block.
These are deterministic bounds with no independent sampling assumption.

Run `python3 -I experiments/both-shores/design.py` and
`python3 -I experiments/both-shores/check.py` from the repository root.
