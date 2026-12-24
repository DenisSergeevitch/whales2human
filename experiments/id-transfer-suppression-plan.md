# Does removing later peaks improve exact four-click recovery?

Post hoc engineering diagnostic for #1508, frozen before scoring either
suppression arm. The original transfer support gate failed and stays
failed. This test changes which windows reach the original #1472 TLS
classifier. It cannot validate the matched-budget ranking hypothesis.

## Evidence already inspected

The local interruption audit replayed the pinned peak filters. In March
S07, 68 interrupted positives contained one to four extras in 29, 23,
12 and 4 cases. Of 91 distinct extras, 90 followed the nearest worksheet
mark and 76 fell within 10 ms. Median absolute distance was 6.15 ms,
near the #1477 detector's 6 ms exclusion boundary. Remote had 57
interruptions (40, 13, 3, 1) and 15 of 53 extras within 10 ms.
Enumerating one skip would add 3,915 and 8,919 proposals respectively.

The forward rule below was chosen after seeing those distances. Before
prediction, we also counted reachable positives under that rule. S07
went from 10/116 to 62/116 in 890 candidate windows, losing nine
matched peaks. Remote went from 248/592 to 257/592 in 3,834 windows,
losing 25 matched peaks. Both corpora informed this diagnostic. Neither
is independent validation. No reversed-arm support or new classification
results were inspected.

## Fixed comparison

Use the [#1508 replay](id-transfer.md) and its pinned dependencies.
Apply the #1480 event filter out of group on the same 33 Remote files
and from all Remote groups on the same 148 merged S07 segments. After
filtering, process each file or segment separately in three arms.

* Keep all retained peaks, reproducing 131/426 exact hits/alerts on
  Remote and 9/321 on S07.
* Traverse forward. Keep the earliest peak, then keep a peak only when
  more than 960 samples (10 ms at 96 kHz) after the last kept peak.
  Ignored peaks do not extend suppression.
* Traverse backward from the latest peak with the same absolute gap,
  then restore time order. This controls for reducing short gaps while
  reversing the preferred arrival order. Counts can differ by arm.

Reassemble four consecutive survivors under the original 600 ms span,
gap, edge and pulse checks. Use one fixed S04 #1472 timing, level and
shape fit on the original 2,062 windows. Emit the highest-probability
ABAB or ABBA only if it wins with probability at least 0.80. No
retraining on detected windows, alert quotas, threshold tuning or
alternative gaps. Repeat one-to-one ±2 ms matching to unchanged marks
for each arm. Exact recovery requires four consecutive eligible
worksheet marks and the correct partition.

Report each corpus separately. Compare exact F1 (primary), precision,
recall over all 116 or 592 positives, hits, alerts, nonmatches per
recorded minute, reachable windows, retained peaks and lost matches.
Show hits and alerts per cluster or group, gained and lost hits, and
paired F1 differences after deleting each of six S07 clusters or 14
Remote groups without refitting. Call the direction robust within a
corpus only if forward beats both controls on pooled F1 and under every
single deletion. Report ties and failures. Reused windows, one S07 day,
crop selection and incomplete worksheets limit interpretation. A
nonmatch is a worksheet error for scoring and may be a genuine signal.
No physical echo, identity or causal claim follows.
