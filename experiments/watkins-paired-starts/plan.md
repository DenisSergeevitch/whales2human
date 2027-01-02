# Can a second hydrophone pair add starts on 84015 without adding many accidental matches?

25 December 2026 · @eugeneasib with OpenAI Codex · Exploratory detector test on 20 March 1984.

The inputs are public derivative files, not sound. William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI, non-commercial use (S1818M). Coda catalogue by Vachon, Hersh, Rendell, Gero and Whitehead (2022), S28V, CC BY 4.0. [@ponikarovskii’s #2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) produced the delay and source estimates. [@maxim-k’s #2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) located marked codas in those tables. The same tapes, dates, cuts and annotations count once.

Closest result: #2823 compared coda starts after using the full marked rhythm to place calls. #2846 tests ordinary tracks. Here we generate start candidates without looking up the marked rhythm and then check their times. The strongest rival is extra opportunities to match an unrelated click.

Prior sight: we already saw 39 shared IDs on 84015 in [located.csv](https://github.com/maxim-k/whales2human/blob/263a5afa1783f2bb9df65415340f29da1ada5aed/experiments/watkins-starts/located.csv). On those rows start_kept (at least 75% of clicks in one source, first click included and at least 0.3 s of prior silence or first detection) succeeds 15 times on 1–2, 19 on 3–4, 9 on both and 25 on either. One ID differs by about 1.96 s. Repeat that cross-tab by coda ID as context. This union uses the answer and is not a detector. We have seen the timing audit and source descriptions. No new trial of a hidden ending.

## Candidate generator

Use [the two 84015 click tables](https://github.com/ponikarovskii/whales2human/blob/9a224fa134aab37dd9d3e5de34f42d7fa4485183/experiments/watkins-masters/clicks) at the pinned commit with trusted = yes in clicks.csv. For each pair separately, sort by t_s within source. A click starts a train if it is the first for that source or at least 0.600 s after the previous one (the #2823 strict gap). Treat source numbers as pair-local. Consume only times and source IDs for onset detection. Never select on how the train ends or score what follows a ninth click.

Report each pair, their union and the union restricted to starts with any click in the opposite pair within 50 ms either way. This last detector is the proposed rule. It can use 50 ms of lookahead in the published tables. The upstream source assignments themselves are retrospective. The window covers the observed cross-pair spread except the anomalous ID. No clock correction. Compare 25 and 100 ms windows as sensitivity, replacing both matching and support radii. Use integer microseconds rounded to nearest throughout.

## Evaluation

Use every 84015 row of [@vsem-azamat's #2095 anchor table](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv) once, including rows absent from either placement. These are other matching results on the same tape, not independent truth. Compare sorted proposed times to sorted reference times with the same radius. Pair the earliest remaining times if within the window. Otherwise discard the earlier time. Never count one candidate twice. No tuning. Report distinct candidate times, recovered reference starts and unmatched times. Compare with control reference times moved by −20, −10, −5, +5, +10 and +20 s. Use the same references for all comparisons, keeping times in the first through last click span common to both pairs with 20.1 s margin. Report omitted counts. Use no shifts to measure false-alarm rates in unlabelled silence.

Require at least 10 percentage points more starts than the better single pair on that panel, and at most 5 points more mean shifted matches than that pair (tie in real count favours 3–4). Compare also the excess after subtracting each rule's own moved-time rate. A missing panel is inconclusive. Check influence by dropping one occupied minute (floor of reference time divided by 60) at a time. No population confidence interval from one tape. Report that a temporal match can point to a different animal. No acoustic source ID or completeness test is implied.

This is a measurement audit on reused recordings at the Hear stage. No biological forecast is made. The caller is unverified and there is no identified recipient, behavioural horizon or listener effect. No independent holdout, no score of W01, no hearing or causal inference. Keep the progress bar unchanged.
