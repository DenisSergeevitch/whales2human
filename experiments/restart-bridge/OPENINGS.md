# Does the list rule recover individual restart times elsewhere?

2 January 2027 · T01 · @maximlafe with Codex · exploratory extension
to #5731, after the [primary result](results.txt). The check of 241
shows substantial disagreement even before the shared-click filter.
We know the extracted RC tag inventory and prior findings on buzz gaps,
including #2964, #3656 and the [241 interval comparison](../click-imprint/intervals.md).
No new per-tag restart matches outside the original panel inspected yet.

**Test the event detector alone.** No movement or receptor screen.
On every S2648R tag with RC marks and a same-full-name S429C list
except the four dates used in the Norwegian model (sw17_182, sw17_186,
sw19_241, sw19_259) and known copy sw19_243a, compare operational
restarts to annotated RC starts. Use all sessions including exposure.
Aggregate by deployment date code, dropping the final letter, so
multiple views on one day stay together. This cannot tell whose clicks
were made or test behavior. A poor list could be a feature of the
selected pair. A comparison outside that pair tests broader usability.

* Same hashes as [primary](PLAN.md). Same list parsing and exact tag
  names, no suffix joins. Use elapsed sss against sfromtot on the
  same recorder as in #2648. For RC only, round start and start plus
  duration separately to ms with ties even using decimal text. Stop
  on a negative duration or nonfinite value. Merge intersecting or
  touching RC spans including points. Keep all events in original
  chronology including at edges for building runs and prior intervals.
* For each method separately take starts of spans following the end
  of the preceding span by 20 to 120 s inclusive. The list spans
  require ≥4 successive gaps in [200,2000] ms, from first click through
  last as before. An alternative needs ≥10 such gaps, the most that
  can be checked in 20 s at the slow end. Short groups do not count as
  prior spans for either rule if below that rule's minimum.
* Require starts inside the intersection of first to last listed
  click and first RC start to last RC end, trimmed by 120 s at both
  ends inclusive. Count empty panels. One hit means agreement within
  ±2 s inclusive, one longest allowed regular gap. Also report ±1 s
  and ±5 s. Starts are ≥20 s apart on each side so no competing
  matches. No reassignment across tags. As a timing control at ±2 s,
  shift list candidates forward 10 s after selection with no retrimming.
* Report pooled recall (hits / marked starts), precision (hits / listed
  starts), and counts by date. Repeat omitting one date at a time,
  and excluding all short lists flagged by #2964 in tools/known-faults.csv.
  Count how many marked starts have **any** raw listed click within ±2 s,
  how many a qualifying run start there irrespective of the preceding
  pause, then how many a full match. No edge trimming for raw witnesses
  or run witnesses. These nested counts bound recall losses at each stage.
* Call a detector usable for follow-up only with ≥10 represented dates
  containing marked restarts and ≥80% recall and precision at ±2 s
  overall, after each date deletion and after the short-list exclusion.
  Empty denominators fail. Also require more exact-time hits than
  shifted hits. Keep both versions even on failure. No biological
  claim, adjustment of the original forecast or re-selection of its sample.

### 2 January 2027 · source stop before any opening score

The as-written check stopped while reading RC rows. In the pinned
extract the sole negative RC duration is sw10_147a, physical CSV line
4922 counting the header, −936.135 s to 1 ms. No event counts or
matching results had been computed. Preserve the full-set stop. In a
separate restricted replay exclude this entire tag. In a second diagnostic
drop only that invalid row before merging and retain the tag if its
list exists. Never guess its endpoint. Retain the short-list omission
and all other tests. No other invalid record is allowed. Report the two
results separately. The original complete-panel result stays unavailable.
