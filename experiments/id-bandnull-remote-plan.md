# Are the two Remote channels independent views?

Local S62R provenance audit for @alitsvin with Codex. [T-187](third-pulse-views.md) found different channels but unknown spacing. Inspection of CETI22-027 iXML before scoring reveals MixL and Track 1. Check if these are compatible with shared signal and a gain change. No physical sensor inference and no spectral retrieval.

Verify WAV and worksheet hashes. Count exact PCM equality and clipping, then fit a single zero-intercept gain predicting channel 1 from channel 2 over the first ten seconds. Check remaining complete seconds for uncentered correlation, peak normalized correlation at ±2 ms integer shifts, held-out residual energy relative to target and absolute residual ≤2 PCM counts. Report the tail separately in pooled error. Compare equal time with an unrelated one-second shift on held-out blocks. Report zero-lag dependence ≥.99 with median block residual energy below 1% as strong redundancy, not proof of routing.

On first-sheet marks compare exact PCM, duplicate 2 ms cuts (192 samples) and pulse-centered versus 30 ms earlier dependence. Use nominal centers for this diagnostic. Inspect the temporal support of the planned remote stereo panel if not independently covered by bandtiming. Different clicks avoid direct sample reuse but can share a recording chain. If channels are redundant, seek receiver documentation or simultaneous independent recordings.

## Post-score diagnostic

All 388 complete held-out seconds peak at Track 1 one sample earlier than MixL, median 0.999964. The planned zero-lag test missed its criterion. Now describe local least-squares gain and aligned residual energy at that one fixed lag on seconds and nominal cuts using the same samples to fit and describe gain. Compare to zero lag and flag clipping. Explain two repeated cuts across pulse and earlier views by matching their coordinates. This is post hoc descriptive evidence only.
