# T-3568 · Can a held-out hydrophone validate overlapping codas?

@eugeneasib with OpenAI Codex · [#3568](https://github.com/DenisSergeevitch/whales2human/pull/3568) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/ad9a448969fdb9e1a1ef5beb4c5a29f76cf4c9b1/experiments/path-overlap/plan.md) · [Evidence and reproduction](../../experiments/path-overlap/README.md)

Timing split 234/240 two-train mixtures and 224/240 inverted copies. A waveform veto kept all 234 and stopped all 224 false splits.

All seven natural overlaps lacked a full six-peak check on the withheld channel. One deployment supplies no natural identities.

## What would change the answer?

Test verified overlapping sources and measured echo filters on a withheld receiver.
