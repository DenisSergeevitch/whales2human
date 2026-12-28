# How much does the order of short gaps matter for matching two recordings?

26 December 2026 · @Serouce with OpenAI Codex · exploratory measurement audit

On exactly the seven contributing WhaleSonic evenings of [#3029](../../theories/current/pulse-after-arrival-order.md),
a loss of at least ten percentage points after reordering short gaps inside
runs would distinguish a useful dependence on local click order from a
choice that survives on run boundaries, counts and the same gaps.

The published comparison chose the train linked by a third hydrophone in
80/80 and 8/8 directed choices. Median gap alone got 68/80 and 8/8.
[#3061](../../theories/failed/six-arrival-rejection.md) also reports losses
with a short prefix, a different gate and sometimes more candidates. Keep
the entire train, both actual candidates, their order of presentation and
the original matching rule here. Only change the timing inside the query.
We know the earlier results, cases and method. No shuffled scores inspected.

## Recordings and units

Use the six published tables below at project revision
`a2aac97bdf342700b94b5f4587fc325d2dbad2a6`. Verify SHA-256 on stored bytes.
[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Rychen et al., ETH Zurich
v1.0, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
@gulldan with Claude made the [detector and exports](../who-clicks/README.md).
@Serouce with Codex supplied the second panel's [arrival offsets](../pace-on-new-nights/README.md).
@SeiOkami with Codex supplied the [roster and timing rule](../recheck-pulse-after-arrival-order/plan.md).

| Under experiments | SHA-256 |
| --- | --- |
| who-clicks/voices.csv.gz | eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1 |
| who-clicks/decisive-A.csv.gz | bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1 |
| who-clicks/decisive-B.csv.gz | 821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33 |
| who-clicks/delays.csv.gz | c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5 |
| who-clicks/development.csv.gz | 18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5 |
| pace-on-new-nights/arrivals.csv | 5ff4206579f8bde4adb4eb195dbb2568e3b798afc8fd77939c8eb3a8d3de7f57 |

Group all channels, directions and minutes by UTC evening, using the
date of minute centre minus 12 hours for the 20:00–04:00 sessions.
No fitting or reservation. All recordings are spent, even those from
different dates at the same station. Animals can recur.

| Panel | Screen | Evenings supplying choices in 2023 |
| --- | --- | --- |
| [#2942](../two-array-links/plan.md), primary | 38 nights, 21 Nov–15 Dec 2023 and 29 Dec 2023–10 Jan 2024 | 25 Nov, 6 and 8 Dec |
| [#2956](../pace-on-new-nights/plan.md), descriptive check | 17–28 Dec 2023, offsets available only for 30 screened minutes | 19, 21, 23 and 25 Dec |

This is an offline choice after the full minute export is available,
including any boundary marks. It asks which of two simultaneous detections
corresponds to the query. Callers are anonymous. No recipient, subsequent
behavior, hearing, silence or response size is inferred. Receiver C and
local marks can share emissions and detector decisions. Echoes, clock drift,
split tracks and missing peaks can survive the screens. No progress check
or independent recording is claimed. The uncertainty addressed here is which
part of the detected timing matters for these choices.

## Recreate the two choices per query

Follow #3029. Header is line 1. Join voices to delays by line, confirming
minute-centre timestamp, site and printed numerical bearing, and join decisive
files by those three identifiers and receiver. Join the second panel by
development line. Screen minutes using rows with share <0.300 and ≥4
receivers. Require both sites and at least one same-site pair with both
local pulse spacings >5.750 ms at quality ≥2, spacing difference ≥0.100 ms
and smaller circular bearing separation ≥3°. Check that arrivals covers
every row of those 30 minutes exactly once. A C list there needs ≥4 receivers.
Use sets of integer tenths of milliseconds relative to minute start (convert
the decisive files from ms, take arrivals as ticks), including offsets
outside the minute. Apply no extra clock correction.

Remove possible echoes (share ≥0.300) and rows without C marks. Link
opposite-site rows in one minute when they share ≥8 exact C times and
at least half of each C list. Reject if either shares ≥3 with any other
opposite-site row. Try both directions. The linked reference needs a
same-site rival satisfying the pulse, quality and angle requirements
above with it and sharing ≤2 C times with it. Choose the nearest eligible
bearing, then lowest line, or skip that direction. Never screen query
pulse readability. Present references in line order. Use only local A1
for A and B1 for B in matching. C and the answer stay outside the scorer.

## Change one schedule

Keep the query's first mark. Use consecutive differences of sorted unique
local times. A long gap is strictly greater than 1.5 times the median of
these differences (mean of the middle two if even). This places the cut
halfway from one typical interval to two. It is a partition of detections,
without assigning the cause of a gap. Use exact arithmetic.

- **Original** uses unchanged marks.
- **Within runs**, the primary intervention, leaves every long gap fixed.
  Permute gaps separately in each maximal contiguous block of remaining
  gaps. Each run keeps its first and last time, count and gap distribution.
- **Whole train** applies the same permutation procedure to all gaps as
  one block. Long intervals can move. This also permits cumulative timing
  shifts across runs, so a difference cannot isolate long gaps alone.

For replicates 1 through 99 use the same priorities in both interventions.
Index gaps from zero in the entire query. Within each block put gaps in
ascending lexicographic order of SHA-256 digest bytes of the ASCII text
`panel/query/replicate/index` with ordinary decimal integers, no padding or
newline. Panel is 2942 or 2956 and query is the physical line. Break a
digest tie by index. Reconstruct by summing from the first mark. Keep
repeats, invariant and short lists. Never alter the references. Verify
counts, endpoints, gap multiset and fixed run boundaries. These are
controlled perturbations, not a null model of whale behavior.

## Readout and falsification

For each query and candidate translate the latter by one constant lag
between −3 and +3 seconds inclusive. Maximize the number of one-to-one,
ordered pairs within 40 ms inclusive, divided by the larger list length.
At fixed lag pair the earliest compatible marks, discarding only the
earlier mark when incompatible. Test the lower bound and every in-range
query time minus reference time minus 40 ms. These are all possible gains
in compatibility. Compare exact fractions. Pick the higher, abstain on
equality or any missing list. Abstentions count as misses.

First require the published 80 and 8 choices and all original hits.
Stop on mismatch. Each altered hit rate is the mean over 99 versions of
each query, then over directed choices. **Predict a loss of ≥10 percentage
points** from original to within-run recovery on #2942, also after each
single evening deletion and with only the A-reference direction for
doubly represented links. Ten points is eight of 80 choices in expectation,
two thirds of the published 12-choice advantage over median gap. A smaller
full-panel loss fails this prediction on these data. A full pass with a
failed robustness check is inconclusive. Panel #2956 is too small to
decide this question. Report it separately. Never count perturbations as
new events or pool panels to rescue the result.

Show counts of errors and abstentions, per-evening means, equal-evening
recovery and every omitted-evening result. Give the range over the 99
panel rates as simulation spread. Show minutes, distinct links and
one-direction scores. Report how many choices never change schedule,
the fraction of marks more than 40 ms from every original query mark
(pooled across versions), and how often the linked match count falls,
ties or improves relative to the original. Show individual losses and
surviving examples by line. This separates a loss of shared timing from
a loss of the winning rank. Reconstruct the labels separately and check
every transformed timing score with another matching algorithm.

Run from the project root with Python 3.11+ and Git.

    python -I experiments/gap-order-links/score.py
    python -I experiments/gap-order-links/verify.py
