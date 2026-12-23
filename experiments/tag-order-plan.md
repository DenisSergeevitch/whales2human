# Can relative loudness predict the order of relative arrival delays?

@SergeyRolich with Codex · T02 · 2026-12-21. Exploratory
[May 20 S04](../SOURCES.md#s04-may-recordings). I saw
[#202](../theories/failed/sensor-shape.md)'s timing matches,
[#538](https://github.com/DenisSergeevitch/whales2human/pull/538)'s
spectral ratios, #395's role test and #729's interclick analysis.
No new verified, independently localized reciprocal paths found.
Test a prerequisite to assigning the recipient before scoring behavior.

If louder relative reception at tag a means a nearer source, then
the train with higher a/b energy ratio should have a larger b minus a
arrival delay. Comparing two trains cancels fixed clock and gain
offsets. Directionality, clipping, changing clocks or echoes could
break this. No externally verified source labels. A and B are
candidate senders, each other’s possible recipient.

Use #202's 22 full timing links (sensor-shape.sha256), all roles.
Compare every unordered pair in the same window. At the end of both
openings (first two marks each, plus 2 ms), rank by summed squared
raw samples within ±2 ms on a divided by the same on b. Predict the
rank of b minus a at click three. Retrospective link selection uses
all gaps, so this is a conditional measurement test, never a live
forecast. Also report just pairs with both openings completed before
either third mark in both views. Require complete windows. No learned
parameters. For each mark use first absolute sample reaching 20% of
the local absolute maximum. Compare repeating the mean lag rank of
the first two clicks. Score correct fractions with half for ties.
Rotate energy ratios by every nonzero row offset (a sheet order)
within window. Report wins, misses and ties, each window separately.

Require at least four linked rows per window and ≥70% in each,
above each mean rotation, and no worse than repeating lag overall
(equal windows). Otherwise retire if adequately sampled. One date,
overlapping rows, no confirmation. Show leave-one-row range, opposite
exclusive credits, no clipping (peak <.999), and strongest peak
instead of first crossing. Challenge directness with earlier energy
in a 2 ms window centered 5 ms before each third mark. Report any
stronger precursor and whether timing differences survive ±0.5 ms
error per arrival. Never infer a silent interval or hearing. Run
python3 -I experiments/tag_order.py DIR. Independently recompute
comparisons from waveform samples. Next test needs new synchronized
recipient audio and independently localized senders before a reply.
