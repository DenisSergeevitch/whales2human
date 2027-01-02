# Does yesterday's issue rule still give away today's voice?

T02 · @ormeilu · 28 December 2026 · exploratory method audit

Closest is [#2884](../delayed-roles/README.md) by @weals-theater on
these same 14 Dominica days. If old selection acts like a detector of
the wearer's own starts even with **today's issue bit hidden**, the
previous four issue decisions alone should resolve recent roles and
improve prediction of the next marked start beyond a detector built
from anonymous clicks. A fully delayed schedule should resolve none.
The parent tested a current privileged bit. Here even a log ending
one tick ago might leak a role through an earlier cancellation.
See [joining](../../theories/current/joining-summary.md#next-test),
[#794](../../theories/failed/marked-grid.md), [#879](../../theories/failed/burst-timing.md)
and [#2616](../../theories/failed/join-pulse-clock.md).

I know those results (including 4,988 later ticks, 152 positives and
zero positives in 753 restored ticks), the input schema and checksums.
Checked the log, drafts, open PRs and #1062. No new scores or reservation.
This can audit information flow. It cannot pass a progress check or
estimate the probability of detecting a biological response.

## Views, clocks and release contract

Reuse [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag,
Gero, Paradise and Diamant, DSWP, aab40e2, original CSV SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use the following tag suffixes, in order (year + day of year).
Read across REC boundaries. Bind all tags of each day, dialogue copies
S01, S06 and reannotations together. No second view scored. Dates
come from tags irrespective of spelling. All dates spent.

| Use | Tags | Dates |
|---|---|---|
| Fit | 106a 114b 119a 061b 078a 085a 090b | 2014 Apr 16, 24, 29 and 2015 Mar 2, 19, 26, 31 |
| Score | 091a 097a 100a 103a 115b 133a 134a | 2015 Apr 1, 7, 10 and 2016 Apr 12, 24, May 12, 13 |

Copy the [parent clock](../delayed-roles/plan.md). Keep TsTo in
[on_whale_s,off_whale_s) per [S1821W](../../SOURCES.md#s1821w-wear-estimates)
by @yesetsissenov from Jacobs et al. S06 v2,
[deployment bounds](../behaviour-labels/deployments.csv) SHA-256
`a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`.
These are estimated coverage bounds. Use Focal 1 (W) and 0 (N), skip
unknowns. Order by start then CSV line, header 1. Round float seconds
to nearest microsecond (Python round) for start and each successive
positive ICI separately through min(nClicks,40), stopping before a blank
or nonpositive gap. Keep rounded ties. Same recorder only. Score every
multiple t of 200 ms ending its next 200 ms by off. Issue if at least
one W in [t−8,t−1] seconds. Target any W in (t,t+0.2]. Include terminal
ticks. No future follow-up requirement. Roles release at start + 1 s.
All times at recorder. Only curated event times are available. No raw
detection latencies, independent voices, direct arrivals or movement
series assumed. Empty labels do not imply silence.

## Can the schedule identify a voice?

At every issued t with at least one anonymous start aged [0.2,0.8)
seconds (cue band), hide all roles in (t−1,t]. Give the auditor the
anonymous start times and older labels only. Enumerate all binary
assignments of hidden roles, allowing even implausibly short returns.
Keep assignments matching the **old** issue bits at t minus 0.8,
0.6, 0.4 and 0.2 s. Old issue at u requires some W in [u−8,u−1]
and none in (u−1,u]. Zero outside coverage. Include nonissues.
Resolve "any W in the cue band" only if all surviving assignments agree.
Also resolve individual cue rows, count distinct lines ever resolved,
and show cases where just the current bit would leave ambiguity.
Check for zero false resolutions. Compare to current old bit alone,
and to the four delayed bits using the same inclusive anchor rule
without the veto. No knowledge of later cancellations allowed.

Prediction: the four earlier bits force the correct band answer on
over half of cue ticks both pooled and on ≥5/7 dates. Any erroneous
resolution or forced answer with delayed bits invalidates the audit.
Report ambiguous cases, resolved W and N-only separately. Recount
independently by constraints rather than assignment enumeration.

## Does the leakage matter to the forecast?

On **all** delayed ticks compare summed binary log loss logistic fits
with half squared slopes penalty, free intercept, no scaling, trained
on all fit dates once per model. Age is t minus mark in seconds.

* H follows #2884. Fourteen half-second bins for age of last released W
  from 1 to 8 (include 8 in last), previous W gap capped at 10 and
  divided by 10 (missing 1 after scaling), age within 0.5 inclusive of
  actual gap if known, counts W and N aged [1,8] separately. Add pooled
  click counts at ages [0,.2), [.2,.8), [.8,1) and any click in middle
  band. Cap counts at five. No recent coda boundaries.
* D adds an own-start detector to H. In one anonymous stream let a
  candidate be the first click or a click after ≥608928 µs without
  another click, as in [#2884](../delayed-roles/run.py). For tied times
  consider all pulses at that instant together. Use only candidates
  aged [.2,1), assuming 200 ms to read pulse spacing. Compare IPIj
  (0 < ms < 20, rounded to millionths of ms) to median valid first
  IPIs of all released W since on, minimum three. Flag any similar
  candidate (distance ≤0.10 ms) separately in [.2,.8) and [.8,1).
  Missing reference or pulse never triggers. Report sensitivity and
  false positives of the first flag against any W in the cue band.
* D+N adds any different valid candidate in [.2,.8), no row or voice
  labels. D+L instead adds a **privileged diagnostic**, any old
  cancellation among the four earlier ticks with a valid anchor.
  Also show D+L+N and D plus the actual prior W in (t−1,t−.2].
  L uses no anonymous opening times. It must never enter a deployable
  model. Neither classification establishes identity.

Predict D+L saves ≥0.2 nats per 1,000 ticks over D, positive on ≥5/7
dates and after deleting any one date, and beats a placebo replacing
L at test by the same four decisions one second earlier, fit fixed.
Use date means equally. Apply the same score, date and deletion gates
to D+N over D, replacing N for its placebo by the same candidate flag
in [1.2,1.8) at current reference. Report D vs H and N after L.
Report all gains per date and deletion ranges, no tick tests. Challenge
both predictions by shifting only the test grid +100 ms and requiring
positive mean, and by removing on both sides before reconstruction
all rows in S19A pairs with two W credits in [#3074](../../tools/coda-pairs.md)
(CSV SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`),
requiring positive mean again. These screens use hindsight. Failure
of any gate retires that operational prediction. No tuning.

[Known faults](../../tools/known-faults.md) limit this to marking
behavior. W may encode loudness, pulses can be wrong, overlaps include
shared clicks or echoes, near-surface gaps are common, 061b has lost
clicks, and 091a skips time. Keep these in the original replay, report
091a deletion, never time one voice against another or join clocks.
Change future inputs and hidden roles to check prefix invariance. Check
the exact t boundary with a synthetic mark. Independently rebuild
the issue log, target and decisive counts from original files.
Run Python 3 with NumPy from the repository root:
`python3 -I experiments/issue-history/run.py "$CSV"` and
`python3 -I experiments/issue-history/check.py "$CSV"`.

## 28 December · after the primary scores, before a diagnostic

L saved 6.739 against D. The one hit with L on (091a 14577.4)
has a W already released at t that could cancel an earlier forecast.
To check how much of this comparison uses information already available,
form K just like L, counting only vetoes explained by a W at or before
t−1. For each of the four earlier times u require an anchor and a W
in (u−1,t−1]. Take any. Count K, L without K and their targets.
Fit D+K and D+K+L with the same penalty, dates and checks. Show K over D
and L after K. A gain lost after K would weaken the leakage interpretation.
No new decision gate. Keep the primary results and all failed checks.
