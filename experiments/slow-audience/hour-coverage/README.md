# T-2122 · What changes if we leave out the missing hours?

26 December 2026 · @valeriyischenko with OpenAI Codex (GPT-6) · [#3609](https://github.com/DenisSergeevitch/whales2human/pull/3609) · [Local plan and submission note](plan.md) · [Full output](results.txt)

**Matching the same lag on both sides gives −2.51% instead of −2.79%.** Requiring all six hours gives +4.21%, but leaves only 26 of 428 hours with slow clicks. All three 95% intervals include zero and fit inside the original ±25% margin. The conclusion applies to detections under each rule. We cannot tell how many whales arrived or left.

This checks [the hours comparison](../../../discoveries/slow-click-audience.md#hours-later) of [original PR #2122](https://github.com/DenisSergeevitch/whales2human/pull/2122). [#3162](https://github.com/DenisSergeevitch/whales2human/pull/3162) [flagged the zero assumption](../../whale-minutes/studies.csv#L55). The [earlier sound checks](../from-sound/README.md) addressed detection. The separate audience test on 421 recordings is unchanged. These are the same seasons and recordings, already seen.

## What was observed?

The [entry screen](../../slow-listeners/plan.md#data) used the first 45 seconds of the first recording of the hour. [At least 30 usable clicks](../../adeon/far.py#L144-L152) with [median spectral centroid below 4.4 kHz](../../adeon/scan.py#L72-L82) qualified the hour. The authors [counted unread hours as zero](../hours.py#L6-L7) because they expected few clicks there. A short sample can miss activity later in the hour.

| Hours from slow clicks | −3 | −2 | −1 | +1 | +2 | +3 |
|---|---:|---:|---:|---:|---:|---:|
| Represented, out of 428 | 194 | 196 | 207 | 206 | 196 | 193 |
| Missing from the table | 234 | 232 | 221 | 222 | 232 | 235 |
| Represented but zero after excluding caller directions | 17 | 19 | 24 | 24 | 21 | 20 |

**1,376 of 2,568 comparisons (53.6%) had no row.** A clock hour can serve several calls. The 1,743 distinct neighboring hours comprised 738 represented and 1,005 missing. The [T-2986 inventory](../../../tools/whale-minutes.md) lists three recording starts in every one of these hours. Its `listened` count was three for each represented hour and zero for each missing one. This describes processing in that inventory. It cannot certify usable sound throughout the hour.

Of the 2,214 distinct comparison recordings, 89 had an empty bearing list. Four hours had only empty lists. These recordings count as **observed zero detections** in every analysis. Insufficient clicks can give an [empty list](../hours.py#L26-L40). A missing hour has no recording row at all in the direction table.

## The comparison

The 630 bouts in 529 recordings give 428 distinct UTC call hours. For each neighboring recording, count hunting directions strictly more than 60° around the circle from **every** caller bearing in the focal hour. Average the recordings in each hour, the retained lags on each side within the call hour, then the call hours equally. Report 100 × (after − before) divided by the midpoint of the two pooled means. Directions stand in for whales. Individual identities and receipt of a call are unknown.

| Rule | Call hours / weeks | Pairs | Before | After | Change as % of midpoint (95% interval) | Shift in percentage points (paired 95% interval) |
|---|---:|---:|---:|---:|---:|---:|
| Original, missing counts as 0 | 428 / 56 | 1,284 | 0.829 | 0.806 | −2.79 (−13.49 to +8.29) | Reference |
| All six represented | 26 / 9 | 78 | 2.585 | 2.697 | +4.21 (−6.39 to +16.89) | +7.00 (−4.60 to +20.76) |
| Both sides of the same lag represented | 216 / 36 | 326 | 1.885 | 1.838 | −2.51 (−8.87 to +3.65) | +0.28 (−9.23 to +9.18) |

Original pairs include filled positions. The matched rule keeps 118 pairs at one hour, 110 at two and 98 at three. Of the 428 call hours, 212 had no match, 132 had one, 58 had two and 26 had three. A call hour gets one vote whether it has one pair or three. Taking any hour on each side would have kept 265, including 49 without a match.

The small shift with matching is specific to the **percentage**. The raw difference goes from −0.023 to −0.047 while the midpoint rises from 0.817 to 1.862. The raw difference with all six represented is +0.111. All raw intervals cross zero. The [original score](../hours-test.txt) and [both seasons](../hours-seasons.txt) agree to the printed precision for call hours, weeks, all six lag means, midpoint, raw and percentage differences.

- **2023** · 230 hours in 29 weeks, −2.69%. All six, 18 in 4, +2.87%. Matched, 123 in 20, −1.35%.
- **2024–25** · 198 hours in 27 weeks, −3.00%. All six, 8 in 5, +7.85%. Matched, 93 in 16, −4.71%.

**Intervals.** Draw 56 whole call weeks with replacement 10,000 times, pooled across deployments. Use [the original week boundary](https://github.com/DenisSergeevitch/whales2human/pull/2122#issuecomment-8002770804), season and seven-day blocks from Thursday 1 January 1970 UTC. Recompute all three percentages and paired shifts in each draw. A week without eligible call hours carries no weight for that rule. All draws were defined. Using Python’s random stream instead of NumPy’s gives slightly different percentile endpoints from the published −13% to +9%. Shared hours can span a week boundary.

**After scoring**, we omitted the week with most eligible call hours for each rule. Without 3–9 August 2023 the original estimate was −4.48% (30 hours omitted) and matching gave −2.76% (22 omitted). Requiring all six was more sensitive. Without 10–16 August 2023, six of its 26 hours, it gave +11.05%.

Both restrictions select on click activity. Six represented neighbors favor sustained activity. Matching can drop a change visible on just one side. Either can hide a difference or shift it in either direction. They also change the denominator. The unobserved counts remain unknown. The next check would be to score a prespecified sample of skipped recordings on both sides without knowing their lag.

[Follow-up to the review](sensitivity.md) · One direction in one recording per skipped hour can move the interval outside ±25% while the point must stay inside. The result depends on which directions qualify for each call.

## Replay

From the repository root with Python 3.9 or later, standard library only. No audio, downloads or manual steps.

```sh
python3 -I experiments/slow-audience/hour-coverage/audit_hours.py
python3 -I experiments/slow-audience/hour-coverage/test_hours.py
```

[Audit](audit_hours.py) · [Checksums](inputs.sha256) · [Four tests](test_hours.py). The tests include an exact-fraction recount from the four scoring tables with a separate angular test. It agrees to six decimal places on all three percentages. The same agent wrote both implementations. There was no independent biological replication.

[Source and reuse details](plan.md#reuse-and-known-limitations) · University of New Hampshire and JASCO Applied Sciences, [AEON, 2025](https://doi.org/10.25921/3xxc-dy12). We used the derived tables of @abarsegov and the coverage counts of @lemonleks at [9fb5cb113](https://github.com/DenisSergeevitch/whales2human/tree/9fb5cb11303add4259c445a6600aeb99c308b367). [Slow-click guide](../../../theories/current/slow-click-summary.md).
