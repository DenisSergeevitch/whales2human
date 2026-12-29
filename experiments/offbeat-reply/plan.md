# Does an early or late turn move the other role's next two turns?

2026-12-26 · @dKosarevsky with Codex · exploratory audit.
[#1336](../../theories/current/off-beat-join.md) and
[#1797](../../theories/failed/off-beat-audit.md) tested joining
and unsigned surprise on these 14 dates. [#3670](https://github.com/DenisSergeevitch/whales2human/pull/3670)
forecast the next label on eight of them. Here an early and a
late cue must move the forecast in opposite directions. A single
displacement followed by recovery should reverse direction in the
next interval, unlike persistent tempo change. This distinguishes
timing predictions on known marks only. Saw those results, S01
examples, #3664, #2332, #2626 and #69. No new or reserved sample.

## Observations

Use [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
All excerpts, one tag per date in [register](../../tools/encounters.csv)
order. 2014 Apr 16/24/29 = 106a/114b/119b. 2015 Mar 2/19/26/31
= 061b/078a/085a/090b, Apr 1/7/10 = 091b/097a/100b. 2016 Apr
12/24 = 103a/115b and May 12/13 = 133a/134a. Combine Mar 31
and Apr 1, also May 12 and 13 as two adjacent-day groups.
No pooling of other tags, S01 or movement views. No split by
raw date spelling. Avoid the known clock gaps on 091a/078c
and 133b's missing focal flag. Use local Whale numbers only
within Tag, REC and Bout. No Focal, wearer identity, IPI or
cross-tag clock inference. All groups reused, no fitting.

Sort by TsTo in seconds then CSV line (header one). Keep every
mark in sequence. For quality control flag both rows of any
different-role pair in that group with any reconstructed clicks
less than 1 ms apart (TsTo plus cumulative positive ICI1–40).
Also flag ties in onset, [#2524's echo pairs](../../theories/current/second-voice.md)
at zero-based data indices 899–902, 3783–3786, 3798–3799.
Treat zero or missing ICI as padding. The screen uses full marks
retrospectively, never to skip to another onset. Repeat without
the click and echo screen, still dropping ties. Missing clicks,
echoes, resets and contradictory wearer labels remain possible.

## Prediction at A's onset

For consecutive B then A starts of different roles at most 10 s
apart, estimate prior periods for A **before** its current start
and B through its last start. For each, take the median of up to
five latest successive inter-start intervals scanning backward,
stopping at the first interval over 30 s. Require at least two
intervals per role. Both medians must be in [1.5,8] seconds.
The lookback and log SD below follow #3670. Following the time
scale in [#1336](../off-beat/plan.md), require A's new interval
<=12 s and a miss of more than 0.5 s. Unlike that study require
the new interval strictly between 0.5 and 1.5 A periods, so the
nearest beat is unambiguous. Define e as new interval minus A
period. Positive is late. Exclude if the cue or any mark used
in either history is flagged. Other roles may intervene in
histories. Neither gaps nor intervening roles are removed.

Forecast B's next onset delay from A. Take B's period as median
of a lognormal distribution of B's inter-start interval with
log SD 0.35. Given elapsed time u since B's last start, use the
conditional median on (u,u+10] minus u, i.e. invert the midpoint
of the endpoint CDFs. Compare the same rule with the mean of A
and B periods, and with fixed period 4.2865875 s (#3670, partly
derived from these rows). Primary follow prediction adds e/2 to
the own-period forecast, mirror subtracts e/2. Bound all adjusted
predictions to [0,10]. Half tests a substantial partial response,
not an estimated coefficient. Score first strictly later B within
10 s, even if other roles intervene. Exclude a tied cue or outcome
or flagged outcome. No later substitute. Count missing separately.

For these same scored cues also forecast the **entire** interval
from B's first to its second subsequent onset if <=10 s, and
independently A's next interval if <=10 s, skipping each target
if its endpoint is flagged or missing. Use the same frozen own,
shared and fixed rules with u=0. Following means +e/2, recovery
means −e/2. Compare B's first delay again on the subset with B's
second interval. A recovery can reflect ordinary regression or
a noisy last onset. No assertion about a deliberate breach.

## Decision and controls

For each outcome average absolute error within each group then
equally over nonempty groups. For primary B follow require >=50
scores, >=5 groups with >=5 each, >=20 per sign, >=50 ms gain
over own, beating mirror, shared and fixed, positive gain for
each sign separately and after each group omission. Also beat
the mean error over circular shifts of signed errors across
scored cues in onset order within Tag, REC, Bout, A and B label,
including zero (apply the same correction to each baseline).
With support, nonpositive gain over own retires this specific
rule. Other misses inconclusive. Apply the same gate to B's
second interval for recovery and persistence and to A for
recovery, swapping mirror and follow for negative adjustments.
Do not claim a two-step pattern without passing both B gates.
These are descriptive screens, no independent-trial p-values.

Report counts, losses, sign splits, omissions, examples and
sensitivity dropping B responses within 150 ms of A (as in
[#2524](../../theories/current/second-voice.md), a timing stress
only, no verified acoustic path). Repeat greedily retaining the
earliest scored cue per outcome then only those strictly after
the previous retained endpoint within each recording and bout.
History may still overlap. Verify by a second scan and numeric
inversion. No silence or unseen-listener inference. Run
python3 -I experiments/offbeat-reply/run.py S19A.csv.

## 2026-12-26 · After the first scores

B follow lost 199 ms across 96 cases. On the 76 with both next
starts A follow saved 542 ms vs A's pre-cue period. Only four
groups have five B1 cases and three have five A1 cases. The
support rule stays in force. These checks are descriptive.

1. Recompute the B1 comparison on exactly those 76 cues. Count
   groups where A gains more than B and show each omission,
   pooled cases and the subset where both returns are >150 ms
   after A. Greedily require the next retained cue strictly
   after both earlier outcomes in its block (Tag, REC, Bout).
   Show the same comparison on the tie-only screen.
2. Check stale history. On A1 compare unchanged forecast, signed
   half correction and three alternatives, each using the same
   lognormal conditional median at u=0. Use the latest interval
   alone, update the rolling median (last five including that
   interval), or move the pre-cue period halfway to 4.2865875 s
   without using e. Also forecast using the average of that
   fixed period and A's latest interval. Repeat for all usable
   A returns without conditioning on a B outcome, leaving the
   original cue screen unchanged. No promotion on these data.
3. Count rotating blocks that actually change e (>=2 distinct
   errors). Split A1 and paired B1 into stable prior A histories
   (all intervals used within 0.5 s of their median) and others.
   A gain confined to irregular histories would favor a noisy
   estimate over a clear departure from a steady rhythm.
