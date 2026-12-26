# Can pulse spacing break a tie between ordered arrival matches?

@SeiOkami with OpenAI Codex · 25 December 2026

[T-2956](https://github.com/DenisSergeevitch/whales2human/pull/2956)
links separately formed hunting-click trains across two bottom hydrophone groups.
On four nights pulse spacing with a median-gap fallback and median gap alone
each recovered 8/8 links, and pulse spacing alone recovered 6/8. On the earlier
[T-2942](https://github.com/DenisSergeevitch/whales2human/pull/2942) panel,
median gap recovered 68/80, spacing alone 55/80, and the post-hoc fallback
75/80. Those published aggregates and case descriptions were known before
this plan. No new comparisons have been inspected.

Will pulse spacing add any correct links once the timing rule uses the ordered
arrivals rather than the median interval? Matching the same emission schedule
can recover links when trains have similar median gaps. Pulse spacing could
still resolve a tied ranking when received clicks are missing. The opposite
prediction is that ordered arrivals leave no readable tie to resolve, or that
spacing points to the wrong candidate on the remaining ties.

This is an offline link decision when the published minute exports are available.
The exported lists can include boundary marks just beyond the minute. The prediction is which simultaneous detection is a
copy of the query train. Candidate emitters are anonymous hunting sperm whales.
There is no observed listener, later behavior or estimate of how long spacing
identifies a whale. [T-2110](https://github.com/DenisSergeevitch/whales2human/pull/2110)
tested cue decay and buoy transfer for individual clicks at different lags.
Here the unit is a directed choice between two separately formed bottom-array
train detections, evaluated only on spent recordings.

## Sources and groups

Use [WhaleSonic S09](../../SOURCES.md#s09-whalesonic), Rychen et al., ETH
Zurich v1.0, CC BY 4.0. Credit @gulldan and Claude for the T-2686 detector and
derived exports, and @Serouce and Codex for the T-2942 and T-2956 studies.
Read immutable bytes from project base
`8f90e2d502a94403471a2b97830e937c86f29dc1` through local Git. Confirm
published SHA-256 before parsing these six files.

| Path under experiments | SHA-256 |
| --- | --- |
| who-clicks/voices.csv.gz | eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1 |
| who-clicks/decisive-A.csv.gz | bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1 |
| who-clicks/decisive-B.csv.gz | 821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33 |
| who-clicks/delays.csv.gz | c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5 |
| who-clicks/development.csv.gz | 18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5 |
| pace-on-new-nights/arrivals.csv | 5ff4206579f8bde4adb4eb195dbb2568e3b798afc8fd77939c8eb3a8d3de7f57 |

Group all simultaneous channels and directions by UTC evening (20:00–04:00),
joining across midnight. Keep the two panels separate. The first comprises
the 38 evenings in the [T-2942 manifest](../who-clicks/files.sha256), from
21 November to 15 December 2023 and 29 December 2023 to 10 January 2024.
The second comprises the 30 screened minutes in the published
[T-2956 arrivals](../pace-on-new-nights/arrivals.csv) from 17–28 December 2023,
with published contributing evenings 19, 21, 23 and 25 December. Other minutes
lack reconstructed arrivals. The first panel has a detector-export selection,
and both share the station and season. Animals may recur, views are dependent,
and no group is reserved or independently validated here. Use only published
derived inputs and small attributed summaries. No audio is required.

## Labels and candidate roster

Reconstruct the choices from the published
[T-2942 plan](../two-array-links/plan.md) and
[T-2956 plan](../pace-on-new-nights/plan.md). Header is physical line 1.
For the first panel join voices and delays by physical line with identical
integer minute-centre timestamp, site and exact printed bearing; join
decisive rows by the same key and unique receiver, with site checked
against the export. For the second panel join by physical development
line number. Verify there is exactly one arrivals row for every development
row in the 30 screened minutes and no extra rows. Rebuild the minute screen
from the development table as in the T-2956 plan: among rows with share
<0.300 and at least four receivers, require both sites and a same-site
reference pair satisfying the readability, spacing and bearing conditions
below. A row with C times must have at least four receivers. Use all supplied
rows for a minute before applying the following gates.
Parse all arrival lists as sets of exact tenths of a millisecond relative
to the start of that minute, preserving negative or late offsets.

1. Discard rows with share ≥0.300 as possible echoes and rows lacking a C
   list. Compare A/B rows within the same minute. Require ≥8 exact C
   times in common and ≥half of each list; disallow if either endpoint
   shares ≥3 with another opposite-site row.
2. For each link try each direction. Q is the opposite-site query and I
   its linked reference. J is the closest-bearing eligible alternative on the
   reference site, then lowest physical line. Both references must have
   local quality ≥2 and local pulse spacing >5.750 ms, their spacing
   difference must be ≥0.100 ms, their smaller circular bearing difference
   ≥3°, and their C intersection at most two. No eligible J gives no
   directed choice. Query readability never selects a directed choice.
3. Reproduce the known pulse and median-gap counts and compare at directed
   choice level. C times, count, and identity of the linked reference are
   unavailable to all ranking rules. Present candidate measurements in
   increasing physical line order and score against the separately stored
   link only after producing the decisions. The roster depends on the
   original labeling and reference screens. It does not estimate real-time
   open-set identification.

## Decisions

Use only A1 readings for A-formed rows and B1 for B-formed rows. Do not use any
third-channel confirmation screen, attached foreign-site list, or C timing
within the scores. For a pair of sorted unique local time lists Q and R,
translate R by a single lag in ±3,000 ms (a round allowance for separation of
about 4 km). For each allowable lag, match in time order one-to-one with a
residual ≤40 ms, inclusive. This tolerance follows the scale of the detector
association allowance, without assuming exact inter-site clock or path
agreement. Maximize the matched count over lag. An exact implementation tests
the lower search limit and each interval entry `q-r-40 ms` within the
search range, including endpoints. For each tested lag, compare the earliest
remaining marks, match when compatible, and advance only the earlier list
when they are incompatible. Testing interval entries suffices because removing
edges cannot increase maximum match count, and the earliest compatible pair
gives a maximum ordered matching at each fixed lag. Keep all date, minute
and rotation operations on integer times, with exact rational scores.

The score for each candidate is maximum matches divided by the larger list
length in that query–candidate pair. Choose the higher score. An exact tie
abstains. An empty local list for any of the three rows makes the timing arm
unavailable. Score the timing arm on the full reconstructed roster, report a
separate complete-local-list subset, and keep the incomplete cases separate
from true ties. The combined rule makes the same decision on a strict timing
ranking and on missing coverage. On an exact timing tie it chooses the closer
reference by absolute difference in local pulse spacing if all three readings
pass the same readability gate as above. An unavailable or tied spacing
comparison still abstains. Thus spacing cannot overwrite a strict timing
ranking. Count wrong rankings, wrong tie resolutions and abstentions
separately, and show the descriptive IPI-only outcome even for strict timing
misses. No choices are tuned to signal strength or to the published wins.

Use three other comparators on the same roster. The spacing-only and
median-gap-only rules use strict nearest absolute distance. The T-2956
combined comparator uses spacing when query spacing passes the readability
gate and median gap only if the query spacing is unavailable. A tie does
not trigger that fallback. A missing or non-finite comparison abstains.

## Readout and checks

The primary contrast is timing plus spacing versus timing alone. Report
strict correct links per identical denominator, changed calls (right and
wrong), ties, and unreadable or missing fields. Report wrong contenders on
all scored ties, coverage gaps, and strict timing misses. Show the counts by
panel and by evening, equal-evening means across contributing evenings,
every one-evening deletion and distinct undirected links; do not treat
clicks or reverse orientations as independent. Report the balance of correct
and wrong additions among ties. The prediction of useful extra evidence
requires more correct than wrong added decisions on the scored panel and a
positive gain in strict correct choices. No true ties, or no readable tie,
means that coverage cannot answer the conditional question. A nonpositive
balance with usable ties fails the prediction on these choices. If all added
wins are from one evening, limit the inference to that evening. The previously
published panels were screened for readable and separated references, so
neither a gain nor a failure estimates recovery in unseen or unselected data.

Prespecified sensitivity: rerun with 20 ms and 80 ms tolerances separately
while keeping ±3 s, eligible triples and all decision rules fixed. Tabulate
changes in correct, wrong and tied judgments without choosing the preferred
tolerance from results. Repeat with only the A-reference choice where a
link supplied both directions. Show that swapping the candidate order
preserves scores and only swaps candidate slots. Permuting the truth labels
after the roster is made must leave emitted predictions unchanged. Audit
both the positive and rival match counts and the supporting lag or tie,
with a second implementation using explicit interval events and an
independent matching calculation. Same-emission clicks on the two receiver
groups have deliberately correlated schedules, and the upstream detector
can attach shared arrivals to both trains. Direct paths, echoes and clock
corrections are not independently verified by this replay.

Run, from the worktree root, after clearance:

```sh
python -I experiments/recheck-pulse-after-arrival-order/score.py
python -I experiments/recheck-pulse-after-arrival-order/check.py
```
