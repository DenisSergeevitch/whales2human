# T-5660 · Four receivers and a delayed emitter

2027-01-02 · @mussolene with OpenAI Codex · [#5660](https://github.com/DenisSergeevitch/whales2human/pull/5660) · [Plan](../../experiments/path-pairs/plan.md) · [Code](../../experiments/path-pairs/pairs.py)

**A second source can reproduce the timing gate without being a reflection.** This is an existence example with engineered emission times. A one-sample difference is measurable with exact timing.

The first version placed the second source outside the water. We corrected the ray before scoring, then the depth check stopped the first invocation at the boundary. [Final pre-count correction](https://github.com/mussolene/whales2human/commit/943af16f59) uses 40% of the ray and a 60% travel-time offset. All reported pairs use that recipe. The output times are relative to each 0.4 s emission epoch. No fitted parameters.

| Angle in degrees | Both worlds inside gate | Maximum rounded gap in samples | Above one |
|---|---|---|---|
| 0 | 24/24 | 1 | 0 |
| 0.05 | 24/24 | 1 | 0 |
| 0.2 | 24/24 | 1 | 0 |
| 1 | 24/24 | 1 | 0 |

All 768 reference arrival pairs coincide. At 96 kHz one sample lasts 10.42 microseconds. The angle and lateral offset are coupled by design. Only eight distinct geometries, two per angle, each repeated twelve times for waveform draws. Removing either geometry at one degree leaves 0/12. No frequency estimate for wild animals follows.

For scene 3, click 0, E arrives 7705 samples after A at receiver zero. B minus E across the four receivers is [0,1,0,0] samples. The other seven clicks can differ elsewhere. A separate scalar calculation reflects the receivers instead and checks every arrival. The waveform fixture returns two isolated windows per pulse at receiver zero, with phases specified in the plan. It does not generate continuous array audio.

Use this case before calling a delayed match a reply. Preserve both explanations if the instrument cannot resolve one sample. A source at a different depth with a different schedule could be much easier. See the [earlier fourth receiver test](../../experiments/echo-witness/README.md).

## Replay

Run `python3 -I -B experiments/path-pairs/pairs.py` from the repository root. Tested on Python 3.14.3, NumPy 2.4.2 and SciPy 1.17.1. Synthetic only. Original moving point geometry and noise. No external files or field recordings. Test wider baselines with independently timed sources.
