# Does the direction of a neighbour's bearing reverse after a rapid run of clicks?

29 December 2026 · @ivan-magda with OpenAI Codex · Exploratory, T-4258.
[Movement guide](../../theories/current/listener-summary.md) · [Chance guide](../../theories/current/chance-summary.md)

**Closest work.** On the very same Blake Escarpment recordings from 2018–20,
[@lemonleks's #4258](../../theories/failed/turn-to-hunter.md) found little
net drift toward the quick run and [#4668](https://github.com/DenisSergeevitch/whales2human/pull/4668)
compares signed changes with quiet stops, but if neighbours break their
previous course in opposite ways we should see extra **reversals** against
matched ordinary clicking both for bearings moving toward A and for those
moving away. This tests one form of cancellation. Keeping the same sign
while speeding up or slowing down would escape it.

## Input and prior knowledge

Use two public derived tables at `d0cf214103dfa0e445d14c51df0ccc7e1d0b0b39`,
relative to experiments/. Verify SHA-256 before use.

- [turn-to-hunter/minutes.csv](../turn-to-hunter/minutes.csv)
  `4aace657af55a490e94b0aa9767f7eb5203352ba5b83f72771f0da766f43cad3`
- [whale-minutes/days.csv](../whale-minutes/days.csv)
  `9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308`

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, the ADEON team and
NOAA NCEI (2020, [archive and terms](https://doi.org/10.25921/0ysj-0c90)).
Credit @abarsegov for tracking and @lemonleks for [#2986](../../tools/whale-minutes.md),
[#4066](../../tools/whale-buzzes.md) and #4258. No raw replay, new listening
or new sample. I saw the signed results, code, headers and example rows,
including two calm outcomes. I counted support from metadata and prior
slopes without scoring reversals. All dates are spent. No fit, train or
reserved split. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
has no new aligned, identified pair for this test. No requests made.

The two rows below cover **all** recording start dates of the Blake views,
including unmatched or excluded dates. Year followed by month and day in UTC.
For each view use exactly the intervals published in minutes.csv.

| Recorder | 2018 | 2019 | 2020 |
| --- | --- | --- | --- |
| BLE2018-384 | 1125 1126 1129 1205 1218 | 0208 0410 0616 0617 0826 1003 1004 1015 1028 1030 1031 1101 1102 1104 1105 | — |
| BLE2019-705 | — | 1028 1030 1031 1101 1102 1104 1105 1106 | 0126 0324 0414 0415 0503 0607 0608 0609 0612 0615 0621 0625 0626 0703 0704 0706 |

Combine both recorders on each date and **join consecutive dates** into
maximal blocks before exclusions, even across month ends and dates without
matches. Thus the midnight clip on 3–4 July stays together. The two nearby
recorders can hear the same run. Count neither sensors nor adjacent dates
as independent trials. Also join across gaps of up to seven days between
listed dates as a stress test. Recurring whales remain possible.

## What can be compared

At A's listed onset ask whether B's next fitted bearing slope reverses
its previous sign. This is a retrospective comparison of two tracked
windows, **not a forecast available in real time**. Use #4258's labels
as delivered. The [upstream method](https://github.com/lemonleks/whales2human/blob/e9fdcf5cbf/experiments/closing-in/towards.py)
separated tracks by direction on a four-hydrophone recorder (16 kHz),
15–120° apart. B supplies ≥12 clicks spanning ≥50 s in each of [−95,−5]
and [5,95] seconds from the anchor. Positive slopes point toward A's
bearing. The preceding window measures motion already under way.
A quick run (`buzz`) need not be a feeding buzz. `calm` has ordinary
clicks of A and no listed run nearby (190 s since end, 100 s to start).
`silent` marks a 10–40 s gap without a nearby listed run.

One recorder clock per comparison, no cross-device time conversion.
Run recognition, tracking, angle within ±20 s or nearest click, day label,
follow-up and control eligibility may use later data. No verified onset at
B, delay or drift bound, direct path, independent identity or tag. Echoes,
splits, rotation, masking and earlier turns could all mimic reversals.
No assumption of hearing, signal order at B or silence outside detections.

[Faults checked](../../tools/known-faults.md) for SADEON. Use only the two
Blake deployments with #2986 orientation corrections and day kind
`sperm` (recorder and first eight characters of recording, omit missing).
No Virginia doubles, lifted landers or other sites. Use no ranges, depths,
speed error estimates, compass alignment, absolute positions or track
numbers across versions. Local slope reversal survives a mirror reflection.
Repeated bearing errors can last about 20 s. Control within device and day.
Check the hourly hum by dropping every 384 file starting in minute 46
(in both arms). The table lacks loudness and undetected tracks. A 20 dB
check and the effects of selective loss therefore remain unresolved.

## Locked comparison

1. Use the stored decimal slopes in degrees per minute. Exclude zero
   `before`. Require finite slopes, stop on malformed input. Reversal
   means `before × after < 0`. Zero after is a miss. Match without reading
   `after`. For each buzz row seek calm rows on the same recorder and
   recording start date, same prior sign and same published `kind`
   (2 if at least 210 s into the file, else 0, plus 1 if separation
   exceeds 45°). Use the closest signed prior slope within **0.5°/min**
   inclusive (0.75° over 90 s, about a click's bearing error,
   [T-2229](../../theories/current/unseen-turns.md)). Average all equally
   near ties. Allow reuse. No match means abstain. The comparator estimates
   a rate in similar conditions, without assuming the same whales.
2. For each matched row compute the reversal indicator minus its matched
   calm rate. Average rows within each published `buzz` ID, then IDs
   within a date, dates within a block, then blocks equally. Only matched
   rows enter both arms. Show raw counts, unique controls, abstentions,
   every date, block differences and range after dropping each block.
   Give a way to print every hit and miss by CSV data row (1-based).
3. **Prediction** — an excess above 10 percentage points in a majority
   of blocks, a large enough signal to flag one extra reversal per ten
   observations. Count a block as a win only above +0.10, ties lose.
   Use the exact upper binomial tail at 0.5 over all supported blocks.
   Require at least 12 blocks, tail ≤.05, positive equal-block means for
   each prior sign separately and positive mean after any block deletion.
   Insufficient blocks or an absent direction is inconclusive. Otherwise
   failure retires this consistency rule here. Report a distribution-free
   median interval from sorted block differences, ranks k and n+1−k,
   largest k with twice the Binomial(n,.5) probability of ≤k−1 at most
   .05. Independence is a working assumption, common prey or repeated
   animals can break it. No claim of an absent biological response.
4. Stress tests have no vote. Repeat with each prior sign, with a stricter
   reversal (require |before| ≥1 in both arms, also |after| ≥1 for a hit
   to reduce near-zero noise), with `first_heard=yes` only, with
   `both_say_buzz=yes` only, with the hum exclusion and the longer blocks
   separately. Re-run with controls restricted to the same recording,
   anchors at least 190 s apart so windows cannot overlap. Run the same
   match on `silent` instead of buzz, grouping by recorder, recording,
   second and a. Similar excesses could reflect ordinary pauses or
   tracking. Show one matched miss and one hit in source order if available.

## What could this study detect?

Coverage alone gave 538 matched rows on 24 dates in 16 blocks. With
independent blocks, 12 wins suffice for the sign component (false alarm
3.84% at a 50% win chance). If 80% of blocks independently clear +10
points, its chance is 79.8%, at 65% only 28.9%. Removing one block
requires 12 of 15 (1.76%, 64.8%, 17.3% respectively). These are upper
limits for passing all gates. This audit can resolve whether a frequent
reversal pattern was hidden by signing these tracks. It cannot estimate
power for a listener effect without verified arrivals, coverage and motion.

Run `python3 -I experiments/blake-reversals/score.py` and
`python3 -I experiments/blake-reversals/check.py` from the root.
Verify the matches and block results by an independent implementation.
A new test needs simultaneous tagged movement and verified arrivals before
the turn, including neighbours lost from the acoustic track.
