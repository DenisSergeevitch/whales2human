# T-4559 · Which missing peaks can other channels recover?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

[Plan](../../experiments/held-peaks/plan.md) · [Method and results](../../experiments/held-peaks/README.md)
· [Counts](../../experiments/held-peaks/results.txt) · [Review check](../../experiments/held-peaks/review-plan.md)

At Blake Escarpment we used [T-3326](../../experiments/ble-missing-middle/echoes.md)
candidates from two nearby recorders. Hide one local catalogue time
and use three marks on the other recorder plus two local marks to
predict where to look. Three channels recovered 1,138/1,276 marks
that had passed a check on channel 3, compared with 2/22 that failed.
The difference averaged 83.63 percentage points across four dates.
On possible returns alone it fell to 43.94 points.

A poor prediction can make recovery impossible. Even with the exact
time supplied, the three channels found only 5/22 rejected marks
against 1,266/1,276 passes. Moving the search one estimated period
produced 338 triggers. Of these, 232 pointed to an already known
neighbor. Removing votes at neighbors left 103 triggers and kept
all 1,140 correct recoveries.

The [same proposed events on opposite recorders](../../experiments/held-peaks/README.md#same-proposed-event-different-sides)
also showed a difference, sensitive to the energy threshold. All
22 original rejections came from possible returns. Adding the four
recordings excluded for lack of a complete comparison gave a
[counterexample](../../experiments/held-peaks/README.md#what-changes-with-all-67-comparisons)
on a proposed two-track case. The overall date gap remained 74.94
points. These are reused recordings. Shared noise, weak returns
and misplaced marks could all contribute. No listener was identified.

## Could calibrated searches transfer?

For [#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506)
and the [guide to finding starts](start-detection-guide.md), keep
a record of how a target went missing and which neighboring mark
a search could have found. On fresh continuous recordings, use a
separate synchronized array to identify direct pulses and returns
before looking at these four channels. Compare naturally rejected
pulses and hidden passes at matched background and received levels
within path, with timing fixed by the reference. A persistent gap
would challenge an explanation based solely on timing, path mix
and level. These catalogue-relative misses cannot calibrate events
absent from all lists.
