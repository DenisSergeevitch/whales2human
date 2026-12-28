# Could restoring the historical clocks make a count test possible?

26 December 2026 · @ivan-magda with OpenAI Codex · exploratory source audit
at 91ab54856 · [Coda choice guide](../../theories/current/coda-choice-summary.md)

Closest is [T-3152](https://github.com/DenisSergeevitch/whales2human/pull/3152)
(seven changeable returns on 14 tag dates, no shared dates here).
We share the earlier 2005–2012 Dominica inventory with
[T-1969](../../theories/current/role-ranks.md) and [#3072](https://github.com/DenisSergeevitch/whales2human/pull/3072).
If even a free choice of order with the listed callers cannot supply
enough dates with two contrasting cues, restoring timestamps alone
cannot resolve the shortage. This counts possible comparisons, not
observed exchanges or biological responses.

I read [T-1459](../../theories/failed/session-trend.md),
[T-1199](../../theories/current/reply-source.md) and the
[caller screen](../caller-truth-screen.md). Historical keys can be
sorted by count. The two workbooks in T-1950 and S01 overlap.
I saw prior totals, examples, methods and file headers and checked
digests, but have not computed these ceilings. Checked issue #1062
and open PRs including #3155 (different years and repetition question).
No reserved outcomes or training. No claim to a progress check.

## Frozen inventory

Use [S82R](../../SOURCES.md#s82r-recording-identifiers), Results.xlsx
at 3c0fe9d, SHA-256 eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29.
As in [T-1969](../role-ranks/plan.md), allcodas keys codaNUM2018
1–4930, whole Excel Date in 2005–2012. Use every such row with
nonempty REC and positive integer nClicks. Keep even suspect counts,
repeated vectors and unresolved units for the optimistic bound.
Use a single decimal integer IDN >0 except 9999, no composite IDs.
Group by day and exact REC, never infer a clock from rows. Check
TsTo and Tag on + TsTo for nonblank values. Keep all dates including
partial coverage together and list them locally. No other recording
views enter. In particular S01, S24G, S07 and S28V can repeat events.
No dates overlap T-3152, but individuals and families can recur.

## Capacity, before recovering any times

The future forecast at the start of B's next marked coda would use
B's previous count p and shared context, then add A's last eligible
completed count q. As in [T-1242](../count-convergence-results.md),
the prior B starts within 60 s and ends by the return, A starts
between the two and is the unique latest finish at least 250 ms
before the return. The prediction is that B's completed count t
comes closer to q than p was, more often than after exchanging cues.
Here give away all clock, duration, coverage, conversation, movement,
direct-path and identity checks in favor of finding support.

For each ordered pair of distinct labels A and B in one recording,
ask whether B has two calls with the same p and **a third** with t,
while A has two different counts q and r, both unequal to p.
Require that exactly one of |t−q| < |p−q| and |t−r| < |p−r| holds.
A possible sequence is B(p), A(r), B(p), A(q), B(t).
The middle B can be both a return and the next prior. This uses
distinct calls and admits adjacent returns. The two priors cannot
be the same call for two successive B returns. Both A alternatives
must occur and the final change needs t different from p. Thus
this condition is necessary for even one score to change in a
T-3152 reassignment, including cycles longer than two. It suffices
in the relaxed inventory. It does not establish that the order occurred.

Primary tally is the number of dates with any such recording. Predict
at least six dates, fail below six. Five independently signed nonzero
date contrasts are the least that can attain a one-sided .05 sign
tail even if every sign favors the prediction (1/32 vs 1/16).
Six would leave five after dropping one date. This is only a necessary
floor for that design. Passing it warrants a clock and attribution
check, never scoring hypothetical replies. Report each contributing
date, leave-one-date range and maximum dates possible using each
individual at most once across both roles. No inference of absence.

## Challenges and replay

Report the same date capacity before requiring the change in score
(two p plus any third B and the two distinct unequal cues). Also
replace the change-of-distance comparison by exact copying
(t equals q or r). Separately, allow q or r to equal p, pool all
recordings within day, and relax all identity restrictions (arbitrarily
relabel calls within each recording, requiring five distinct rows).
Each changes only the indicated primary condition.

As a stricter check require matching IDN, date and nClicks on the same
key in [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv
7228c8e, SHA-256 53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45
(day/month/year, slash or dash), unique key. This checks transcription
only. No independent validation by agreement between releases.

Run python3 -I experiments/count-clock-screen/run.py "$D" with
Results.xlsx and DominicaCodas.csv outside the tree. Print exclusions,
recording, role-pair and date support. Independently read workbook XML
and test all role pairs by midpoint inequalities and alternative counts.
Keep summaries public. Next seek synchronized, localized entries for
promising days or new dates if the inventory alone falls short.
