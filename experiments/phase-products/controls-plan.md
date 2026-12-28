# How far does a match travel?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**After the [first comparison](plan.md)**, before scoring the extra
comparisons below. Q won 200/200 on each planted contrast. In the
field it gave 13 E and 10 D order hits in 43 matched comparisons.
Equal dates give 20.75% and 15.71%, below the targets. Q was higher
on the E assignment than its matched D in only four comparisons.
T-3326 already saw weaker later pulses in E.

Does this failure extend to two views of the *same interval*?
Try the channels on one lander first. Then compare the pulses
already linked **between** landers by T-3326. Finally check how
often the nearby channels can also match a slice *before* the mark.
All three are diagnostics on spent material. They cannot change the
original verdict.

Keep all 43 pairs, masks, dates, individual peak indices on each
station, 128-sample processing, three pulse pairs, Q calculation,
M, P, correlation and six strict order tests from the first plan.
Use forward waveforms only. No new peak search. A missing or
invalid cell drops a whole matched comparison across diagnostics.
Report exclusions. Require the same minimum support as before.

- **Near.** The two views are channel 3 and channel 2 (one-based) on
  the same lander at identical sample indices. Use the three X
  windows on each, permuting the second channel only. Average the
  scores of 384 and 705 equally for each order, as before. Report
  single stations too. Repeat separately on the three Y windows.
  Channel 3 is the corner of the short array, see
  [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
  Arrays may share coherent sound or electronic noise.
- **Earlier.** Repeat near with all centres 512 samples (32 ms)
  earlier, preserving synchrony. These offsets can contain other
  pulses or parts of the same event. They are a control for the
  usefulness of a nearby simultaneous slice.
- **Across.** Compare channel 3 of 384 to channel 3 of 705,
  permuting the latter only, X to X and separately Y to Y. Keep
  the peak indices from each station's own file. The X match
  uses the linked direct track in each class. The Y match uses a
  second linked track in D and two selections of possible returns
  in E. A clock or an incorrect association can defeat this test.

Primary diagnostic uses X, averaging the E and D hits equally
within each match and dates equally. Call the local comparison
informative if near reaches 75% order recovery and beats earlier
by ≥20 percentage points with a positive difference dropping
each date. Otherwise it may work on shared background alone or
fail even at this range. Ask separately if across reaches 50%
with a positive advantage over the original X/Y order rate
(both roles and equal dates) after each date deletion. Show both
contrasts, E and D separately, the Y controls and all four methods.
Also report counts after retaining only the first match using any
given mark, in ascending pair order. Skip if a retained match
already used a peak within 127 samples on that file, either role or
station. The diagnostic thresholds apply to the full panel only.

Successful local matching cannot establish a reflection, whale
identity, a noise-free source or causal effects of range. The
geometry, arrivals, propagation and noise all change together.
