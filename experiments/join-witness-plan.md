# Does a second receiver preserve the cue, the caller and the quiet lead-in to a wearer start?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory · before scoring

[#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
reports a start excess after another onset. #740 compares preceding
and following onsets, #548 reverses the roles and #606 tests reply
deadlines. We know #714's label conflicts and #383's click order.
Here audit the **evidence for individual joins**, not a hazard ratio.
No training or new dates. Use [S19A](../SOURCES.md#s19a-retagged-deployment).

- For each same-day pair match complete positive trains ≥4 clicks by
  equal counts and each gap within 2 ms, unique both ways per tag pair.
  Require a separate link starting within 60 s on each clock with lag
  within 100 ms. Orient every single-credit match with its Focal=1
  target on A and Focal=0 on B. At A onset take the latest Focal=0 start
  strictly earlier by ≤1 s, including unknown endings. Abstain on tied
  latest. Score retrospectively on completed annotations. Never count a
  receiver as an independent date.
- **H1 · acoustic visibility.** If the trigger is shared, ≥75% of
  these cues should have a unique complete counterpart among all B
  rows also starting in the second before the B target. Require equal
  count ≥3, positive gaps and ≤4 ms spread of rank lags and start lag
  within 50 ms of the target. Require at least twice the mean yield in
  20 decoys moving B's entire window and expected cue by ±1…10 s.
  Include incomplete or short cues as failures. Need ≥12 cues.
- **H2 · identity.** Do B wearers account disproportionately for
  these visible cues? Require a majority credited to B and ≥15 points
  above mean positive fraction among other complete ≥3-click B rows
  with binary credit in the same REC excluding target and cue, within
  ±30 s of target. Need ≥8 binary pairs with a comparator. Count
  missing B focal context separately, then remove such excerpts.
- **H3 · ongoing exchange.** If onset primarily flags an ongoing
  interaction, at least half the proposed triggers should begin
  while the previous A wearer train is already running. Require last
  previous A wearer start within 30 s of target and known end.
  Compare also to the same indicator at all ten equally spaced
  lookback midpoints in the second before each target. Require ≥10
  points excess over this exposure control and ≥10 eligible. Count
  targets themselves overlapping a previous wearer and independently
  check the interval on B when the prior wearer and cue have both
  been located.
- For each test below its floor give insufficient evidence. At
  adequate support a missed condition retires that prediction here.
  Show dates, influence of dropping each, competing marks, ties,
  repeated views, counterexamples and an independent implementation.
  Check disjoint windows and stricter timing. Roles and unknown paths
  may confound all three. No identity, response or silence inference.
