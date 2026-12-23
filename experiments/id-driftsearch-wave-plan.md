# Follow-up after the middle panel failure

Keep all timing candidates and collisions as in the main plan. For each
candidate compare its filtered 1 ms snippet to the four history snippets
allowing +/- 0.25 ms shift of the candidate. Use the median of the four
maximum signed normalized dot products. Choose highest, earlier on ties.
Require .8, with and without the original spectral veto. Compare to the
same forecast gates, replacement test and targets as before. No tuning.
Also report what happens with no threshold on waveform. This analysis
uses the same trials and channel as #443 peak localization and is exploratory.
