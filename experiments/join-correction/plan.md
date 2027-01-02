# Scope of the T-737 correction

27 December 2026 · @rocketmandrey with OpenAI Codex · local verification.
The results in the three audits below were already known. This is
a correction to the description of timing in the original study.
No new hypothesis, data split, fitted delay or listener claim.

Test the statement about every covariate in
[T-737](../../theories/current/wearer-join.md) by @Takexito against
the [original plan](../wearer-join-plan.md) and its [implementation](../wearer_join.py).
A complete coda with three clicks at 10, 10.2 and 10.4 s and the
same prefix extended by one click at 10.7 s are indistinguishable
at 10.5 s. Hold role and prior rows fixed. Does adding the future
click change the ending flag, the extra onset bit or both? Also
check whether moving the final click from 10.7 to 10.9 s detects
the problem. Preserve the original algorithm and its results.

The correction must distinguish three comparisons on the same
Dominica views. All [S19A](../../SOURCES.md#s19a-retagged-deployment)
and [S01](../../SOURCES.md#s01-dominica-dialogues) inputs, exclusions,
clocks, scoring conventions, failed versions, planned thresholds
and post hoc decisions remain as frozen in the individual plans.

1. [Ending features](../join-end-audit/plan.md) at 8bd7936ae.
   Verify 959 returns from the input files, the original log gain,
   strict cutoff and 250 ms provisional ending refit. Separate exact
   ties from changing the ending convention.
2. [Which waits enter](../join-eligibility/plan.md) at ede8f9502.
   Reproduce the 1,308 return all-click comparison against the same
   history, the 10 s shift and the post-recording shared-click screen.
3. [Delayed roles](../join-blind/plan.md) at cf3faeacc. Check the
   one-second delay against recent pooled activity. Separate refits
   from the post hoc fixed-weight restoration of pending competitors
   at the same 1,304 returns.

Re-run the staged programs with input hashes checked and one CPU
thread each. Also have two agents reconstruct the above comparisons
from the plans and raw tables before checking the recorded outputs.
Flag any count or sign mismatch or gain difference above 0.000001
nat per return for investigation. Compare scope with #865, #1715
and #3792, including what the alternatives in each test represent.
The latter's reported values are for context only, no unmerged code.
Do not revise a hazard estimate based on a change of log score.
No reanalysis of S04, other animals or recordings.
