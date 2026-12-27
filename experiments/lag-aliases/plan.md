# Does a correct train choice also pin down the delay?

26 December 2026 · @Serouce with OpenAI Codex · exploratory timing audit

On the same seven contributing S09 evenings as [#3029](../../theories/current/pulse-after-arrival-order.md)
and [#3288](https://github.com/DenisSergeevitch/whales2human/pull/3288),
an equally good alignment at least half a typical interval away, before or
after losing one timestamp, would separate a strong choice of train from
a stable choice of delay.

We know the timing score chose the C-linked train in 80/80 and 8/8
comparisons. Reordering short gaps often preserved the rank in #3288.
A rhythm could match the same train at several offsets. The earliest
maximum in #3029 conceals ties. [#3291](https://github.com/DenisSergeevitch/whales2human/pull/3291)
checks transfer across parts of a minute with pooled marks. Here keep
the original detector tracks, score the whole minute and examine all
maxima. We have seen the earlier studies and inputs. We have yet to
measure ambiguity or run this deletion test.

## Recordings and units

Use the six published tables below at project revision
`8209302a7592979af8586fe777d907b744c436f5`. Verify SHA-256 on stored bytes.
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
or independent recording is claimed. The uncertainty addressed here is how
far equally good alignments of these detections can move.

## Recreate the two candidates per query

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

## Primary measurement

Collapse reciprocal directions to one linked pair per panel, identified
by A and B row numbers. Also score each actual rival against its query.
Always translate B1 toward A1, regardless of the query site. With fewer
than two unique local marks on either side, abstain and count separately.
Use the following rules for either pairing, without the label.

1. For every integer lag from −30,000 to 30,000 ticks inclusive count the
   largest ordered one-to-one matching with |A1 − B1 − lag| ≤400 ticks
   (40 ms). Pair the earliest compatible marks and otherwise skip the
   earlier one. Equivalent constant-score intervals may replace the grid.
   Keep all maximizing lags, including isolated endpoints. To reproduce
   #3029, compare maximum count divided by longer length between candidates,
   requiring a strict win. A tie or missing comparison is unresolved.
2. Freeze H at half the smaller of the two median consecutive local gaps
   before deletion. Average the middle two for an even number. Use exact
   comparisons. Half an interval is where rounding to the nearer cycle
   can change on a regular train. This uses the faster typical rhythm
   without treating every gap as a click period.
3. Delete exactly one local mark, trying every index on either side once.
   Recompute all maximizing lags for the remaining pair. Do not change the
   link, tracks, H or minute. Include the original intact case. Record D,
   the largest absolute distance from any intact maximizing lag to any
   maximizing lag under these alternatives. Also report the intact span
   alone. Flag D ≥ H. Keep a witness with the largest distance, preferring
   intact then A then B, lowest zero-based index, lowest original lag then
   lowest new lag. A deletion tests sensitivity conditional on a fixed
   pairing. Do not infer the rival would still lose after deletion.
4. A shortcut is exact. With original maximum M, deleting one mark lowers
   the optimum by at most one and cannot increase any fixed-lag score.
   Thus only intervals originally scoring at least M−1 need inspection.
   Report also how often the full M−1 or better span is below H. This
   sufficient certificate can fail even when no actual deletion breaks
   stability. No assumption about how often missed marks occur.

Predict every primary linked pair has D < H. One exception retires the
prediction. Missing support with no exception is inconclusive. Even a
clean pass describes only this selected roster. Report separately for
the smaller panel. Compare linked and rival flag rates on complete
directed choices matched by query, including both discordant counts.
Show counts by evening, omit each evening in turn and give equal-evening
rates. Keep dates and panels separate. A low rate common to both sides
would make stability a weak discriminator. This control preserves minute,
detector and query. It cannot equalize length or guarantee distinct animals.

## Internal cross-check on the first panel only

A stable offset could still be wrong. For each linked pair compare the
intact optimum set to the difference between the detector's printed C
delays, B row minus A row in ms. By [voices.py](../who-clicks/voices.py)
and [split.py](../who-clicks/split.py) these estimate C−B1 and C−A1 at
minute centre clipped to each fit's supported times. Subtraction predicts
A1−B1 if both fits describe the same path at the same instant. Preserve
printed precision, no rounding or clipping. Count missing delays. Report
how often **all**, **some only** or **none** of the intact best offsets
fall within the original inclusive 40 ms tolerance of this estimate.
Repeat with sign reversed as a control, retaining near-zero delays.
The fits can share detections and refer to different times. This checks
internal agreement only. The second panel lacks the same delay table.

## Replay and stopping

From the repository root use Python 3.10+ with Git. Run
`python3 -IB experiments/lag-aliases/audit.py` for the exclusions,
case table and summaries and `python3 -IB experiments/lag-aliases/verify.py`
for a separate roster and matching check using ordered chains of compatible
edges. Check inclusive boundaries, ties, deletion witnesses, both signs
and date summaries. Preserve all misses. No further cutoff search.
For a physical delay test seek independently timed, direct arrivals of
identified emissions with calibrated clock errors on untouched nights.
