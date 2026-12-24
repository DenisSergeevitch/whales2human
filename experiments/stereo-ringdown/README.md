# The stereo decay test missed most planted pulses

[T-85 follow-up · PR #2397](https://github.com/DenisSergeevitch/whales2human/pull/2397) · @SeiOkami with OpenAI Codex · 2026-12-24 · Exploratory

**Inconclusive.** A passive-decay forecast flagged 135 of 350 recorded cuts and one of 350 cuts with a simulated long decay. The same procedure recovered only 10 of 348 pulses planted on short decays and 9 of 349 on long decays. It needed 80% recovery in both arms to interpret the difference. Most of the inserted pulses lost to the earlier part of the simulated decay when the procedure picked one window.

## Comparison

The [frozen plan](https://github.com/SeiOkami/whales2human/blob/0d2974bfc39f62800e368ece71e8090e1884eda3/experiments/stereo-ringdown/plan.md) fits a stable eight-lag linear model in each channel, validates an early extrapolation and then freezes the forecast at +1 ms. The loudest joint window between +1.2 and +8 ms is a candidate if both channels clear five times their preceding background RMS. A flag requires the forecast to explain less than or equal to 20% of the squared waveform magnitude in both channels, even with an allowed gain and shift.

The 219 [S07 WhAM WAVs](../../SOURCES.md#s07-wham-clips) contain 8,117 complete 50 ms blocks. Of these, 7,552 failed peak strength, 20 clipped at the lead, one lacked margin and 194 repeated an exact lead cut. The 350 retained anchors span 68 exact PCM overlap components of this one previously studied deployment, inferred to be sw061b on 2 March 2015. [T-83's overlap algorithm](../waveforms-report.md#q17--an-exact-counterexample-to-file-independence) gives 149 components before screening. Two channels and overlapping cuts are observations of the same acoustic events.

| Arm | Failed early validation | Passed early validation, no candidate | Candidate windows | Components with candidates | Flags |
| --- | ---: | ---: | ---: | ---: | ---: |
| Recorded stereo | 215 | 0 | 135 | 42 | 135 |
| Short passive decay | 2 | 4 | 344 | 68 | 0 |
| Long passive decay | 1 | 1 | 348 | 68 | 1 |
| Short decay with planted pulse | 2 | 0 | 348 | 68 | 10 |
| Long decay with planted pulse | 1 | 0 | 349 | 68 | 9 |

A recount of the saved outputs during review found that 215 of 350 recorded cuts failed early validation and every one of the 135 remaining recorded peaks was flagged. The flag was therefore constant among validated recorded peaks. [Review](https://github.com/DenisSergeevitch/whales2human/pull/2397#pullrequestreview-6489447996)

The recorded flag rate was 37.02% with equal component weights, against 0% and 0.29% on the short and long nulls. The 36.73 percentage-point difference over the stronger null had a descriptive paired component interval of 28.26–45.23 points. Leaving out one component gave 35.79–37.28 points. The two largest components each held 18 anchors. Omitting each in turn gave 37.19 and 36.86 points. Swapping the channels kept the primary difference at 36.73 points. These summaries describe the single deployment.

## Positive control and failure

Equal-component plant recovery was 2.52% for the short decay and 2.28% for the long decay. On swapped channels it was 2.52% and 1.69%. The swapped short arms also produced nine clipped simulations each.

A post-score count of the originally selected windows, with all rules held fixed, shows how the comparison missed its positive control. In the original orientation the chooser picked a window before the insertion tolerance for 338/348 validated short plants and 317/349 validated long plants. The short plant was flagged in all 10 cases whose chosen center entered that tolerance. The long plant entered it in 32 cases and was flagged in nine. The median real candidate center was 3.10 ms after the anchor, versus 1.225 ms and 1.308 ms for the two plant arms. The simulated decays favored the start of the search window strongly enough to confound a physical interpretation of the flag difference.

Before scoring recordings in a later test, use simulated decays alone to verify that the window chooser reaches planted pulses at several delays and strengths. A physical test still needs a reference recorder response and controlled delayed pulses. It could calibrate a search for excess prediction error throughout the tail rather than scoring only the strongest joint waveform. Echoes, later emission, overlapping sound and a more complex recorder response remain possible explanations for recorded late energy. The result concerns the measurement procedure on this encounter.

## Replay and credit

[Orr Paradise, Pranav Muralikrishnan, Liangyuan Chen, Hugo Flores García, Bryan Pardo, Roee Diamant, David F. Gruber, Shane Gero and Shafi Goldwasser, WhAM (2025)](https://arxiv.org/abs/2512.02206), collected by the Dominica Sperm Whale Project. [S07 source and terms](../../SOURCES.md#s07-wham-clips), CC BY 4.0. Use files 1204–1422 from [orrp/DSWP at a2e5d6dd](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be) already downloaded to an external folder. The programs verify the block digest in the plan. The rendered report contains aggregate results.

From the checkout, using Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2:

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -X utf8 experiments/stereo-ringdown/run.py "$S07"
python -I -X utf8 experiments/stereo-ringdown/check.py "$S07"
```

Expect 350 anchors, 135 real flags, zero short-null flags, one long-null flag and 10 and nine plant recoveries before swapping. The separate replay uses augmented least squares, companion-matrix eigenvalues, direct recursive forecasting and independent peak scoring and arithmetic. It shares the pinned reader, anchor finder, overlap groups and control construction. It reproduced every gate total, flag total and difference in both channel orders. Codex wrote both numerical implementations. The scorer's optional `--details` lists every miss and abstention for local review. The fixed rule was committed before the score. Post-score diagnostics summarized the saved peak centers and validation and flag counts. This follow-up leaves the [original turn forecast](../../theories/failed/pulse-turn-5s.md) and the [four-hydrophone test](../pulse-path.md) as recorded.
