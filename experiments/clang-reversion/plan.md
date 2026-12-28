# Does a second slow mark predict more than a return from a burst?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory LISTENER audit

Closest result [T-1439](../../theories/current/male-slow-clicks.md) shares
all eight Norwegian recordings below, and a fall specific to a second mark
should exceed the fall at an earlier sham with the same recent trajectory
and beat the equivalent comparison for single marks.

I saw the published 16 cases on three dates, the frozen −0.046 and revised
−0.152 clicks/s, the loss in forecast accuracy, the ambiguous case and
the aggregate coverage and decoy counts. The [T-3274 guide](../../theories/current/slow-click-summary.md)
reports −10.6% versus −3.8% with a different baseline on separate AEON
recordings. That comparison does not establish a pre-call rise. Its second
time uses the entire series. [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105)
looks at continuation on AEON. Here we can time individual marks, match
both halves of the run-up within the same recording and ask whether a
fixed three-click forecast adjustment helps. Checked LOG, SOURCES, open
PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
The public Norwegian tag intervals discussed there do not give independent
assignments for these buoy events. No new outcome calculation yet.

## Inputs and split

Use @meowfield's two tables from [S09](../../SOURCES.md#s09-whalesonic),
Rychen et al., WhaleSonic, ETH Zurich 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Verify SHA-256 before reading. Reconstruct from localized events, no
waveforms or new downloads. Only spent data, no training or reserved test.
The [register](../../tools/encounter-register.md) does not cover S09.
[Known faults](../../tools/known-faults.md) has no S09 entry. Keep all
simultaneous views, shifted decoys and prior uses together by date
([overlap](../../theories/current/male-slow-clicks.md), including #68,
#70, #1030 and #1064). One recording per date. Individual reuse unknown.

| experiments/male-slow-clicks- | SHA-256 |
| --- | --- |
| events.tsv | a94d1139a207525109c329b183a763bc681afed07439004411651a1a2ca286a1 |
| windows.tsv | 8f723d80020c8b85edb9c4deb93f3bd9cbc1623db43af1628b85fe6c88844238 |

| File date | Seconds from file start | Buoys | Use |
| --- | --- | --- | --- |
| 2023-12-01 | 3600–7200 | ABD | audit |
| 2023-12-07 | 300–1500 | ABCD | audit |
| 2023-12-15 | 240–1140 | ABCD | exclude development |
| 2023-12-19 | 0–1248 | ABCD | audit |
| 2023-12-24 | 300–1500 | ABCD | audit |
| 2023-12-28 | 300–2700 | ABCD | audit |
| 2023-12-29 | 300–1500 | ABCD | audit |
| 2024-01-11 | 300–1500 | ABCD | audit |
| 2024-01-12 | 3800–5600 | ABCD | audit |

## Clock, assignments and comparisons

Follow the [revised detector](../male_slow_clicks_posthoc.py) on each
real stream. Use integer 10 μs time ticks and circular distances in
degrees. Rec-B is the reference buoy, distinct from direction B. The
[extraction](../male_slow_clicks.py) used GPS, 100 kHz to 50 kHz,
0.5 ms onset bins and a whole 150 s block for thresholds, filtering and
association. Use no offsets. This is a forecast on **filed marks**.
Raw decisions need later samples. Neither drift nor direct paths can
be revalidated here. Unknown travel times to B can reverse apparent
order. Make no individual, hearing or live prediction claim.

1. Spectral candidate requires 1800 ≤ f_pk ≤ 5500 Hz, f_c ≥ .55,
   f_vl ≤ .25, f_vh ≤ .15, dur25 ≤ 18 and pk_pre ≥ 8. Reject if
   any event in [t−.30,t−.02) is within 15° or has f_c ≥ .50 and
   amp ≥ .7 times its amp (echo). Reject another event within 5°
   with amp ≥ .4 times its amp in [t−2.2,t+2.2) by dropping the
   candidate. Append survivors by time to the first created chain
   whose last mark is 2.8–12 s earlier and within 5°, else start one.
   Count chains reaching two also on the +1.37 s shifted stream as a
   source check only. The arrays just determine a solution. Exclude
   the known competing bearing (29 Dec, first mark 674.588 s) from
   both real arms before cooldown, show its effect by reinstating it.
2. Issue q at mark +2.7 s for the second member of each chain and
   separately for its first member (single so far). Use circular
   mean of first two bearings or the single bearing, rounded to .001°.
   For an isolated-mark check retain matched singles whose chain
   never extends, after scoring only. Sham q every whole second
   from s0 with no surviving slow mark in [q−14.7,q−2.7] in any
   direction (one maximum gap before the hypothetical mark). Require
   [q−40.5,q+20] within s0 to s1, missing every closed em_windows
   interval, for all arms. No future cue veto. No inference of silence.
3. At each q cluster all events in [q−20,q) in time order. Append to
   the closest last bearing strictly under 4° with gap ≤4.5 s, first
   created wins ties, or start a cluster. Require ≥4 events, last
   within 5 s, ordinary median azimuth rounded to .001° at least
   15° from A when present. Keep the parent definition, including
   low-frequency events. Drop a case within 10° of a kept case less
   than 20 s earlier in its own real arm (stable time, creation order).
   Enumerate shams without cooldown. This measures detections within
   6° of B's frozen median, including possible competing sources.
4. For each real case consider shams in the same file with
   sham q +20 ≤ real q −40.5. Allow reuse and list it. Both histories
   must show comparable recent activity. Lay each pair on a common
   relative clock. Mask [t,t+.5) after **every spectral candidate**
   in either window on both timelines, including candidates just
   before a boundary. This borrows the half-second precaution from
   [T-2827](../../theories/current/slow-click-beat.md), without
   assuming equal detector losses. No future veto enters a mask.
   Use unmasked B counts in [−20,−10), [−10,0) requiring differences
   ≤2 in each half (one click per five seconds) and the same sign
   of last minus first, zero its own class. Rank by sum of absolute
   half-count differences, then absolute difference in time since
   last cluster click, then absolute difference in numbers of events
   outside B's cone in [−20,0) before masking, then circular B
   separation, then most recent sham, then cluster order. Take one
   or abstain. Same recording controls local conditions imperfectly.
   A matching bearing is not proof of the same whale.
5. For [−40,−20), [−20,0) and [0,20) divide unmasked counts by
   unmasked seconds separately. Omit a pair with zero exposure and
   report it, never replace. Baseline prediction for B is its recent
   rate plus the sham's post minus recent rate, floored at zero.
   Cue prediction subtracts .15 clicks/s (three per full 20 s,
   T-1439's revised scale), floored at zero. Score actual minus
   baseline and absolute-error reduction, positive for improvement.
   Report the earlier, recent and post rates on both sides, unmasked
   in the sense of dropping the same masked intervals. Repeat scores
   without dropping intervals on the very same matches as a diagnostic.
   Report rising-history pairs separately. A prior rise or fall may
   already include the first mark. This tests incremental information
   at confirmation, not the total response from call onset.

## What could this study detect?

Average pairs within date, then dates equally. Show every miss,
leave-one-date-out estimates and exact directional sign tail under
independent fair date signs, dropping ties. Even all three parent dates
agreeing gives 1/8, or 1/4 without the largest, so a one-sided 5% test
has zero power on three dates even for a three-click deficit. Audit
the forecast on known examples only. Keep the adjustment as a lead if
mean residual ≤ −.15, mean gain positive and gain stays positive on
each date deletion, with a more negative residual than both single
controls on common dates (compare each separately). Missing comparisons
or fewer than two matched second-mark dates leave specificity unresolved.
Retire a non-improving adjustment on scored cases even then. No absence
claim or progress check. A new test needs independently located animals
and enough fresh dates to resolve a three-click change.

Run `python3 -I experiments/clang-reversion/replay.py` from the root.
Check decisions after deleting events from q onward, including an
event inserted at q. Independently recount matched windows directly
from the TSV locators. Keep all attempts and exclusions.

## 27 December clarification before scoring

The shared post mask in step 5 depends on later candidates in the real
window. Preserve that comparison as a retrospective score only. For a
forecast available at q, freeze the sham post rate using its own candidates
and only real candidates strictly before q (include half-second tails).
Keep recent rates and the measured target unchanged. Apply the same rule
for a lead to both versions and require both to pass. Check that the
frozen forecasts as well as assignments survive truncation. For the
unmasked diagnostic both versions coincide.

Rising means last ten exceeds first ten on the matching counts.
Use half-even rounding on exact millidegrees, including circular
midpoints in [−180°,180°). Use exact rate arithmetic for sign ties.
For date signs test a negative residual and a positive gain separately.
