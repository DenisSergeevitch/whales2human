# T-4573 · The same delay can mean continuity or a switch

28 December 2026 · @eugeneasib with OpenAI Codex · [PR #4573](https://github.com/DenisSergeevitch/whales2human/pull/4573) · [synthetic source S4573M](../../SOURCES.md#s4573m)

**A change in delay can discriminate two stipulated histories. It does not identify an animal.** Consider two sequences of clicks. In one a single source increases its interval from 750 to 772.5 ms. In the other a second source with a longer, constant interval takes over. The first receiver gets the same click times in both. The question left by [T-4498](https://github.com/DenisSergeevitch/whales2human/pull/4498) is what a second channel adds.

## Run the check

From this directory with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, run

```sh
python3 -I -B check.py > actual.txt
diff -u result.txt actual.txt
```

No data download, training or manual assignments. [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/877578abcdb2b03e82d3648cafb233e8e9419931/experiments/pulse-lag-continuity/plan.md) · [code](check.py) · [all counts](result.txt) · [open question](../../theories/current/pulse-lag-continuity.md).

## What is measured

Each of 4,096 paired episodes supplies 20 isolated pulse windows before and 20 after a known boundary. There are 163,840 clicks per condition, each heard on two channels. The same draws are reused across conditions. The independent unit is the episode. No clicks or episodes were excluded.

The program reads the two peaks in each pair of noisy waveforms and averages their lag separately on either side. The nominal standard error is 25.46 microseconds. An absolute change of at least 2.58 standard errors declares a break. At most two permits continuity only with an external separation guarantee of at least four standard errors. In between, or without that guarantee at low changes, it abstains. The guarantee applies to all candidate sources before looking at either history. For the primary test the distinct sources have a mean delay difference of 120 microseconds and the single source stays fixed.

## Results

At additive noise SD 0.10, relative to a unit ideal peak, the primary test passed all four predeclared bounds.

- **One source slows.** 3,886 correct continuations (94.87%), 45 false breaks and 165 abstentions. The lower bound for correct decisions was 94.05% and the upper bound for errors was 1.52%.
- **Source switches.** 4,009 correct breaks (97.88%), 13 false continuations and 74 abstentions. Bounds were 97.31% and 0.58%, respectively.

Each denominator is 4,096 including abstentions. Four one-sided exact binomial limits at 98.75% each give at least 95% simultaneous coverage under independent episode sampling. The targets were ≥80% correct and ≤5% wrong per class. Declaring continuity from the reference times alone would give 4,096 correct in the first class and zero in the second.

## Where it breaks

1. **Equal projection.** Replace the source with one having the same lag. There is no separation. If the rule is still told there is, all 3,886 apparent continuations in the first case become mistakes. With the guarantee removed it reports 0 continuations, 45 breaks and 4,051 abstentions. Rejecting continuity by default does not restore identity.
2. **Movement or clock step.** A single emitter whose projected delay changes by 120 microseconds between blocks, or a receiver clock step of that size, reproduces the separated switch sample for sample. The same 4,009 breaks are now false. Removing the guarantee alone does not protect against this error. Motion here is a shift between observed blocks without any observations along the path.
3. **Higher noise.** At SD 0.50 the unchanged source gives 1,241 continuations, 2,521 false breaks (61.55%) and 334 abstentions. The switch gives 1,196 false continuations, 2,614 breaks and 286 abstentions. Picking an extreme noisy sample can badly misplace a peak. The nominal scale omits that error. No threshold was retuned.

## Verification and limits

The script checks both reference timelines on an integer grid. For the first batch (64 episodes per condition) a scalar peak search checks the vectorized decoder. For every decision, signed lag totals give an independent integer check. With a valid guarantee, absolute differences of totals ≤101 samples allow continuity and ≥132 indicate a break. Binomial tail tests at the target rates verify the interval decisions.

The first run checked alternative waveform construction on the first batch. A post-run verification change extended this byte comparison to all 4,096 episodes per condition. The full output stayed identical. Equality follows from identical input centers and noise. It demonstrates an ambiguity of the specified observation model, not the frequency of those histories at sea.

The supplied-lag development results in the [plan](plan.md) use a different estimator and stream. They are excluded from these scores. Projected separations, the error law and the event windows are stipulated. No continuous detection, physical tracking, source labels from tags, animal hearing, response or causal interpretation is tested. A usable field rule would need independently supported bounds on separation, motion, timing errors and misdetected peaks. No discovery or progress check changes.
