# W17-3 · Does a wearer slow its repeat more after an unfilled gap?

Exploratory reuse of the seven S01 development dates with S19A roles and
guy_coda_type. Reviewed published work, masked.py, headers and type frequencies,
no new contrasts. No fit or reserved sample. At the next wearer onset predict
greater log duration change (last minus first click span, log second/first)
after no intervening other-role onset than after one or more. Condition
retrospectively on repeating the same nonempty type and click count (≥3).
This tests caller timing only. Other roles are potential respondents, never
verified recipients. No mark cannot establish no call.

Use masked.data(folder, False), unique S19A type join by tag, onset and first
two intervals within 1 ms as for roles. Take consecutive role-1 calls within
REC, first end to second onset 0.1–10 s. Require good rows throughout,
no overlapping calls or separations ≤2 ms from first through repeat onset
and no earlier call still underway at first onset. Count other marks only
inside that gap. Record exclusions, dates, recordings and negative contrasts.

Compare opposite contexts within recording, type and count. Require absolute
log differences ≤0.5 for gap and ≤0.1 for first duration, maximum absolute
difference ≤0.05 in first call interval fractions of total duration, and
differences ≤2 each in wearer and other onset counts in the preceding 10 s.
Greedily take smallest summed caliper-normalized differences first (source
IDs break ties), without reusing endpoints. This targets activity and
opportunity bias. Faster initial calls may simply rebound toward average.
Also compare repeat log duration alone, equivalent to full regression to
a common type mean within match.

Average no-mark minus marked changes within date then equally over dates.
Break context links by swapping labels within all matches together per date,
enumerating signs (one-sided tail including ties). Candidate requires ≥4
matched dates, ≥20 matches, ≥0.02 log gain, positive repeat-only contrast
and positive gain dropping largest date and largest recording, tail ≤.05.
Below coverage or uncertain positive is inconclusive, nonpositive with
coverage fails. Check source spans independently. Replay with Python 3.11+
and NumPy via python -IB experiments/slower_retries.py ../inputs using
[S01](../SOURCES.md#s01-dominica-dialogues) and
[S19A](../SOURCES.md#s19a-retagged-deployment) hashes in masked.py and
inputs.sha256. Next test requires new localized continuous recordings.
