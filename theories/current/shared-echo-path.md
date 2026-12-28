# T-3118 · A shared echo filter ranks 200 of 200 fixed-path pairs and 50 of 200 under drift

Two early clicks let a fitted stereo filter recognize held-out replicas when the synthetic path stays fixed. Changing its timing and polarity makes the learned rule worse than local correlation. Both results come from constructed scenes with nominated windows.

[T-2912](https://github.com/DenisSergeevitch/whales2human/pull/2912) still split 26 of 91 known one-input scenes after removing near-identical echoes. In 24 of those splits it found the right number and order of direct peaks. We tested a one-path explanation before declaring a second input. In each matched pair the observations have the same direct arrivals, early echo evidence, later candidate times and later levels. The second-input scene replaces the final two waveforms with filtered clicks from a different donor clip. Two early pairs fit the filter. The late scores use unseen candidate shapes from nominated windows through the last sample at 435.99 ms. [#3110](https://github.com/DenisSergeevitch/whales2human/pull/3110) compares delay clustering across planted emitters. Delays are held equal between classes here.

## Results

| Rule | Fixed path, echo ranked higher | Changed path, echo ranked higher | Fixed path, false echo calls at 80% recall | Changed path, false echo calls at 80% recall |
| --- | ---: | ---: | ---: | ---: |
| Shared filter, matching direct arrival | **200/200** | 50/200 | **0/200** | 175/200 |
| Local joint stereo correlation with level gate | 141/200 | 140/200 | 106/200 | 150/200 |
| Local correlation with independent channel lags and no level gate | 198/200 | **197/200** | 84/200 | **83/200** |
| Shared filter, wrong direct arrival | 185/200 | 62/200 | 35/200 | 184/200 |

Every pair in each panel had scores for all four rules, without ties. Thresholds for the false-echo columns are descriptive points selected on the scored synthetic cases, with exactly 160/200 echoes recovered for every rule and panel. They are not field operating thresholds. The relaxed local comparison is the strongest rival on paired ranking. On the fixed path, the filter corrects its only two ranking reversals, component pairs 1293/1294 and 1297/1298. Leaving out every pair that uses any one donor component leaves 196 comparisons and a gain of **1–2 credits** over that rival. Under drift the filter reverses 150 pairs, starting with 1207/1209, where the relaxed local rule correctly ranks the echo. Each omission leaves the filter **143–146 credits behind** the relaxed rule.

## Inputs and checks

The 219 staged stereo WAVs matched the release pins. The boundary-based exact PCM check found 71 pairs in 150 components, including 84 singletons. Of 219 clips, one unmapped clip was excluded from donation and 70 lacked four usable patches. The remaining 148 clips supplied 100 component representatives. Each panel uses 200 ordered pairs and 800 late candidate windows across both scene classes. These patches all come from the same spent deployment, sw061b on 2 March 2015. No estimate across independent encounters is possible.

The [first plan](https://github.com/SeiOkami/whales2human/blob/63d52f882090e5672199489e8898b942a1b99382/experiments/recheck-shared-echo-path/plan.md) preceded scoring. The separate recount shares the WAV inventory and deterministic fixture generator, fits the filter with an augmented least-squares solver and uses explicit lagged arrays for the correlation scores. It matched every score, ranking and threshold count, including all 100 deletions per panel. It checked equal candidate levels and identical early observations, and changing the late windows left the fit unchanged. The [result file](../../experiments/recheck-shared-echo-path/result.json) includes input locators, donor assignments, all ranking misses by rule and omission counts. The exact-block search was accelerated before the first completed replay by indexing a PCM frame and still comparing the full 6,000-frame block. No comparison, cutoffs or scenes were revised after scoring.

The fixed paths were drawn from the exact filter family fitted by the rule, and both classes have clear, separated candidate windows. The drift panel changes both delay and polarity, so it does not isolate either factor. Continuous recordings with independently verified reflections and matched competing arrivals are needed to test whether real paths remain stable across clicks. The result changes no HEAR check.

## Replay

Save the [pinned manifest](https://github.com/DenisSergeevitch/whales2human/blob/8f90e2d502a94403471a2b97830e937c86f29dc1/experiments/stereo-caller-label.sha256) separately. Run from the repository root with Python 3.11 and NumPy 1.26.4 tested, where INPUT contains the 219 numbered WAVs and MANIFEST is the saved file.

```sh
python -I experiments/recheck-shared-echo-path/score.py INPUT MANIFEST
python -I experiments/recheck-shared-echo-path/check.py INPUT MANIFEST
```

Expect 200 matched pairs in each panel and the counts above. The scorer emits derived JSON and the check emits its agreement counts. [S07](../../SOURCES.md#s07-wham-clips), Paradise et al., WhAM, audio collected by the Dominica Sperm Whale Project, CC BY 4.0. No audio distributed. @SeiOkami with OpenAI Codex · 25 December 2026 UTC · [#3118](https://github.com/DenisSergeevitch/whales2human/pull/3118).

## Aligning the filtered waveform

[Independent channel alignment after filtering](../../experiments/echo-align/README.md)
ranked all 200 drifting replicas above their replacements. Only 159
cleared a fixed-path cutoff calibrated without either donor. Changing
the simulated tap spacing by a frame eliminated all 200 calls.
This limits the result to the original constructed paths.
