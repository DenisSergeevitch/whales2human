# T-4249 · Which second click belongs with each first one?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Shared rhythm](../current/shared-rhythm.md) · [Plan](../../experiments/second-pairing/plan.md) · [Replay](../../experiments/second-pairing/README.md)

**The stereo test missed its target.** In 22 pairs of overlapping openings, 11 uniquely supported the listed pairing, two uniquely supported exchanging the second clicks, one admitted both assignments and eight admitted neither. I required at least half the pairs to support the listed assignment alone and at most one reversal. The second requirement failed.

## Why look at the second click?

Suppose one marked series of clicks begins between the first two clicks of another. [#4246](https://github.com/DenisSergeevitch/whales2human/pull/4246) asks if the later starter could still adjust its second click toward the other's rhythm. Exchanging the two second clicks reverses which second click came first for each role. We have to know whether the assignment can be checked without assuming either rhythm in advance.

In one recorder's two channels, the same sound path should give a similar channel ratio at each frequency on successive clicks. The two signals can differ greatly in strength or spectral content. [The shared-path calculation](../../experiments/second-pairing/geometry.md) asks how large a relative correction to the worse click is needed to fit one common channel ratio at each frequency. It handles zero channels without dividing by their amplitudes. The two possible assignments each get the larger correction needed by their two paths.

## What agreed with the catalogue?

The [S07 stereo clips](../../SOURCES.md#s07-wham-clips) and [S19A annotations](../../SOURCES.md#s19a-retagged-deployment) represent **one reused recorder on one date**. The first 25 qualifying overlaps lost two to clipping and one to overlapping measurement windows. Five activity blocks supplied the remaining 22 pairs. In 19 the row marked as the outside role started first. The two second clicks were supplied in chronological order with their ownership hidden from the scores.

| Pick the assignment with… | Matches out of 22 | Equal weight per block | After omitting one block |
|---|---:|---:|---:|
| Unchanged order | 18 | 65.0% | 56.3–81.3% |
| Closer levels | 21 | 93.3% | 91.7–100% |
| Closer spectra | 18 | 82.5% | 78.1–90.6% |
| More consistent stereo paths | 18 | 82.5% | 78.1–90.6% |

Against level the stereo criterion corrected one disagreement and introduced four. Against spectrum it gained two and lost two. Level itself may help determine [the catalogue assignment](../current/caller-audio.md), so high agreement is insufficient to identify an animal.

An assignment can be cheaper but still a poor fit. I used the 90th percentile correction on isolated first intervals in **other blocks**, with 59–89 references per held-out block and no shared analysis samples. Tolerances ranged from 8.39% to 10.08% of a pulse norm. The resulting 11 unique agreements were 47.5% with equal block weights, varying from 34.4% to 59.4% after deleting a block. These deletion figures describe contributions to the fixed comparison. The data do not provide five independent encounters.

## Could a changing path explain the choice?

Allow up to ±2 µs change of channel delay and ±1 dB change of relative gain per proposed path, keeping the previous tolerance. The [first grid](../../experiments/second-pairing/drift.txt) left two assignments undecided. [Further subdivision](../../experiments/second-pairing/extra.txt) resolved both. **Thirteen pairs supported the listing alone and two supported the reverse alone** under this more permissive test. One allowed both and six neither. The reversals remained. These are assumed allowances. No channel drift was measured independently.

A single unchanged channel ratio admitted both choices all 22 times in a constructed check. Keeping the same four times and combined spectral amplitudes but imposing a **single changing delay** yielded as many as 12 unique reversals under one of the proposed profiles. None met the original success rule. These controls demonstrate ambiguity. They do not estimate the error rate of physical source assignment.

This result cannot correct an individual annotation. It depends on supplied marks and a restricted recording, and does not verify who emitted or heard a click. Unmarked pulses, echoes, the instrument and relative motion may account for an apparent separation. On new encounters, test the two assignments against an independent array with measured movement and propagation. Match levels before asking whether the stereo criterion adds information.
