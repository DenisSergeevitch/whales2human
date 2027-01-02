# Does BLE waveform review survive changing hydrophones?

Post hoc stress test of #2327. The channel 2 waveform ranking gave
120/120 and 38/38 at the per-file half quota. #2324 checked agreement
on other channels at an alignment estimated from channel 2 in a
different 15 s design. Here redo the original lag search for every
fixed #1631 timing call on each specified channel pair. The detector
in [adeon_listener](adeon_listener.py) triggers on channel 1, then
uses all four for coherence. [Track extraction](id_twoarrays_extract.py)
also uses channel 1 for the SW label. Replacing channel 2 does not
give independent labels.

- Use the frozen 408 transfer and 124 interior queries and exact
  original timing winners. Replay the channel 2 scores to 1e-8 and
  all selected sets before comparisons. Keep A and B centers fixed
  at the predicted lag. Use the same filter, max absolute Pearson
  within ±160 frames, no per-channel recentering or correction.
- Test A/B pairs 1/1, 2/2, 3/3, 4/4 separately. To isolate one
  recorder also evaluate 1/2, 3/2, 4/2 and 2/1, 2/3, 2/4. Keep
  floor(half) timing calls per file, descending correlation then
  earlier sample and input index. No channel selection or averaging.
- Show coverage, hits, wrong represented and outsider calls, gains
  and losses of hits and turnover against 2/2. Report minimum hits
  among four same-index pairs and among all ten fixed combinations,
  per date and panel including zero support. Also show intersection
  and union of the four same-index selections as dependence diagnostics.
  Any error defeats perfect transfer in that comparison. These
  are shared automatic labels on reused files, without independently
  identified animals.
