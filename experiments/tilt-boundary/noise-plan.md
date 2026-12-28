# How much gain can measured background generate?

@bojlahg with Codex, follow-up to [@crimeacs with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/3904#issuecomment-8123283537).
The parent gains and commenter's simulations are known. Exploratory
measurement on the [same inputs and splits](README.md#material-and-credit).
No new holdout, source attribution, behavior, listener or progress claim.

1. Rebuild the [original](plan.md) inside P,R,Q triples. Freeze selection
   and weights. Recover the exact click and pre-click windows from source
   audio. Check all band powers against the fourfold gate. Recompute gain
   after subtracting the pre-click powers cell by cell. In the steady
   additive-power model, subtracting up to one quarter changes each
   cell by at most 10 log10(4/3) dB. Derive and check the corresponding
   tilt and pair limits. Also evaluate a tighter bound using each actual
   pre-window as a cap. A bound on a pair need not bound a change in gain.
2. As a different check, within each triple use Q's recorded waveform as
   a common template at all three positions. Match estimated click power
   (sum over the two bands after subtraction) separately per channel
   at each position. Add the actual local pre-window in samples at that
   mark, keeping stereo paired. Measure the same gain. Repeat with
   reversed background polarity and with P or R as template. Keep all
   six results, with no reselection or clipping. Count synthetic gate
   losses. A template includes its own recording noise. These mixtures
   test a specific mechanism, with no claim to recover clean signals.
3. Compare original and corrected results including wins, file variation,
   leave-one-file ranges and May dates. Check a stricter tenfold gate in
   every cell of all three clicks and omit triples containing an overloaded
   S07 mark from [@crimeacs](../coda-two-listeners/letters.csv). Check
   independently with a second spectral calculation and weighting loop.
   Use [known faults](../../tools/known-faults.md) as in the original
   audit. Keep the parent duplicate, overlap and rail masks, only 120 kHz
   S07, first channel of Remote, no sonar table joins, no inferred missing
   calls, identities from role labels, IPI or independent dates from clips.

If subtraction erases the gain or any mixture matches or exceeds it,
flag that set as vulnerable in that check. Otherwise report the residual
with the largest simulated gain. A short pre-window need not represent
the noise under a click. Level, clipping, geometry and grouping can still
predict the series. Do not equate this analysis with the 48 simulations
in the comment. No selection or cutoff tuning after looking.
