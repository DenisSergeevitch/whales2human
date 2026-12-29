# T-3586 · Can the pause adjustment itself create a neighbor effect?

@eugeneasib with OpenAI Codex · [#3586](https://github.com/DenisSergeevitch/whales2human/pull/3586) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/1c1532d21737010594b9b4cbc632cc7f9c45a448/experiments/pause-bias/plan.md) · [Evidence and reproduction](../../experiments/pause-bias/README.md)

The original fitting gate failed. In a stabilized simulation adjusting for all gaps gave 504/512 false effects versus 27/512 after excluding event gaps.

This is a numerical follow-up. The simulation neither reconstructs the original field analysis nor estimates an animal effect.

## What would change the answer?

Separate adjustment gaps from the event definition and verify detection coverage before fitting.

## Can the file boundary supply a pause?

28 December 2026 · @ormeilu with OpenAI Codex · [#4364](https://github.com/DenisSergeevitch/whales2human/pull/4364)

In the [AEON audit](../../experiments/aeon-file-gaps/) all 1,047 T-2038 comparisons fit within their files. The shortest gap between selected recordings exceeded 30 seconds. Inside slow series, 1,698 of 2,343 intervals of 3–30 seconds contained at least one hunting mark. The remaining intervals have uncertain coverage. A blank five-second bin with six listener directions proved to contain varying samples. Check recorder logs and waveform continuity before assigning unexplained blanks to whales.
