# Should B still be favoured after its projected return has passed?

T02 · @weals-theater with OpenAI Codex · 20 December 2026 UTC · exploratory

[#381](https://github.com/DenisSergeevitch/whales2human/pull/381)
compared eligibility windows. Its projected-order forecast keeps
favouring B even when B's projected time has already passed at A's
onset. Does withdrawing just that increase reduce Brier loss, or
does B remain likely to start next? Keep the full
[#230](https://github.com/DenisSergeevitch/whales2human/pull/230)
population and decisions fixed. Parent outcomes and individual
examples are known. This particular comparison has not been run.

## Frozen observations and probabilities

Use S01's seven development views (sw106a, sw114b, sw119a, sw061b,
sw078a, sw085a, sw090a), S19A sw103a separately, then both S04
dates separately. Pin the same 29 inputs as #230. In the 27 May
worksheets use the first sheet, skip sw140b_Coda_27 and sw143a_Coda_8
and reject entire sheets with incomplete or nonbinary role labels.
Keep the project inventory's exclusions of overlapping files. Treat
sw140a and sw140b as one date. Recheck 20 May using sw140b alone.
These are familiar data, with no new encounters or fitted parameters.

In one exact REC or sheet, A starts at t. Look back 30 seconds
inclusive. Require a previous A and a most recent different role B.
Require their first three clicks strictly increasing and complete
before t, and A's current first three by t + 900 ms. At that decision,
score whether the immediate next start is B (zero for every other
role). Require lag 1 to 8 seconds inclusive. Never replace an early
start. Exclude ties in history, at t or at the target.

Count B among A and up to five prior starts in the window and add
one to both binary counts. For each role repeat the most recent
start interval. Multiply B odds by 1.5 for B due first and divide by
1.5 for A first. Do nothing on a tie or without two B starts.
The proposed forecast reverts to count only if B's projected start
is **strictly before t**, without advancing the cutoff to t + 900 ms.
All other probabilities stay unchanged. Freeze all inputs to these
probabilities at t. Compare all three on exactly the same rows.

## What would disprove it

Average the old minus revised squared error over all eligible rows
of each date, including unchanged rows, then equally across the
seven S01 dates. Predict at least +0.005 (one half percentage point
of squared probability loss), improvement on at least four dates and
positive mean after every one-date omission. Also require the gain
to beat the control below. Require all dates represented and at least
40 revisions across four dates, otherwise inconclusive. Missing any
performance condition with sufficient support retires the claim.
Show the simple count as a competing forecast even if the revision
beats the old one. Report wins, losses, misses, date influence and
counterexamples. Separately require positive gain on each of the three
later dates for transfer, with at least five changes on each or
transfer is inconclusive. No threshold selection after inspection.

Perhaps the projection is generally overconfident or time since B
is enough. Within B-first forecasts in each exact excerpt and elapsed
time since B (under 3 s, 3 to under 6 s, 6 s or more), keep the
number revised but pick rows uniformly. Compute the exact expected
gain and the number of cells that permit different choices. With no
such cells, the control cannot establish specificity. No significance
test on dependent turns. Check every forecast and the control by a
separate implementation, and compare the parent decisions row by row.

Local role labels can pool animals, especially in May. Windows condition
on marked starts. Recorder timing, ambiguous sources and missing marks
prevent inferences about reception, intent or unmarked silence.
