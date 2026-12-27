# Can the late sound identify a third animal?

@mussolene with OpenAI Codex, 26 December 2026. **Exploratory replay.** All local results, including the comparison windows, were seen before this plan. No reserved test recordings.

The closest audit is [T-2856](../../theories/current/optical-times.md). We share S130 on 4 May 2023 with it, [#3011](../../theories/failed/mauritius-sender.md) and [#3401](https://github.com/DenisSergeevitch/whales2human/pull/3401). Here we test whether an apparent second direction on three raw channels persists outside four selected examples without using published tracks. [#3398](https://github.com/DenisSergeevitch/whales2human/pull/3398) starts with known fragments in simulations. Our competing explanation is one emission arriving along several paths. Strong receiver agreement alone cannot settle identity.

## Rules for the public replay

One file, 20230504_085315UTC_V12.wav, one encounter. Verify SHA-256 8845db49dc93f85a4994c48af97a41d3b9b6bba0da34d954101bceda9f512b83. Use signed 16-bit counts, 256000 Hz. Channels 0, 1, 4. Invert 4. Filter causally with a fourth-order Butterworth bandpass from 5 to 45 kHz. Process 20 s blocks with 1 s context each side where available. Keep only the centre block with time strictly above 0.03 and below file duration minus 0.04 s.

Channel 0 RMS over 48 centred samples with reflected boundaries. Use SciPy find_peaks with height at least 1000 and separation at least 6400 samples. Take 128 samples either side of the peak, right end exclusive. On each other channel maximize the signed normalized dot product over integer shifts from -90 to +90 (first maximum). Require both Pearson correlations with channel 0 at least 0.5 after shifting. Euclidean distance in samples to (10, -48) up to 10 is near the selected direction and 20 or more is the comparison. Discard intermediate distances.

Four anchors within 1 ms of 17.63426171875, 17.7509921875, 17.978875 and 18.5090859375 s were noticed by examining late arrivals. Remaining peaks split at 17.3 and 20.91 s, left endpoints inclusive. The latter is a rounded clip boundary. These splits were chosen after inspection. Later audio can have different animals and geometry.

For each peak take 56 consecutive 256-sample windows starting at integer milliseconds -25 through +30. Shift channel starts by 0, -7, -32 samples respectively, fixed from the first three examples. Average the three pairwise unit-vector dot products without centring. Repeat with the primary shifts 0, 10, -48. Average by peak within each split. The local prediction is that [15,16) ms ranks first among 56 windows outside the four selected examples in the same short interval. A tie or loss defeats this descriptive check. Test whether the same rank persists later. This retrospective score requires data through +31 ms. It predicts no behavior. The caller, listener and actual delay path are unknown.

## What could this study detect?

No listener null or power estimate. Only one recording date. A unique attribution would require ruling out conflicting paths, including ones involving a different animal. Report the local reconstruction attempts separately, with their failures. They are context for this single audit, not independent replications.
