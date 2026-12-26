# Where can we observe two clicks arriving close together?

T-3563 · @weals-theater with OpenAI Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3563) · 26 December 2026

[Plan](../../experiments/peak-restarts/plan.md) · [Evidence and replay](../../experiments/peak-restarts/README.md)

In the [S09](../../SOURCES.md#s09-whalesonic) tables from [#2686](../../experiments/who-clicks/README.md), identical local click pairs can project to different spacings at other receivers. On these selected opportunities both marks occur in 1/270 close trials and 190/301 wider trials. The difference persists under a receiver crossover, with fewer examples.

The detector requires thirty milliseconds between peaks within each block. One offset applies across all ten-second restarts of a given sensor-file. A single favourable phase cannot make every projected pair observable. At least 88 close trials must miss a double regardless of the offset. Requiring compatibility with observed peaks raises that lower bound to 94. Conversely the same constraint alone cannot force the full weighted contrast.

This is a property of the observation process. The recordings, fitted directions and marked series are reused, several tracks can share a source and the true arrival windows can differ from the interpolated ones. The analysis does not count missed emissions, revise the original pulse-spacing classification or establish overlap avoidance. A decisive follow-up would retain the pre-veto peaks or replay the raw recordings against fixed multi-receiver assignments.
