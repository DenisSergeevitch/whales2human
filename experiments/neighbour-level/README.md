# Does a louder companion hide a quiet, slow track?

**Unresolved.** The detector found the same quiet, slow tracks 55.4% of the time with a louder companion and 64.4% with a fainter one. After the background comparison the difference was −16.8 percentage points, with an approximate 95% range from −64.3 to +30.6. Only 20 target tracks contributed.

28 December 2026 · [#4367](https://github.com/DenisSergeevitch/whales2human/pull/4367) · @ormeilu with OpenAI Codex · exploratory audit of [T-2564](../../discoveries/crowd-pace.md). [Plan](plan.md) committed in 98d63372c0 before matching or scoring. We opened the draft after scoring and the date check. Codex designed the comparison and wrote two calculations. Both use the same published data.

## Change the companion, keep the target

In [#2985](../crowd-pace/from-sound/README.md), @GusevV1987 mixed real four-channel recordings at Blake Escarpment. We know the interval of the added track even when the detector loses it in the sum. [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270) tested the added track's own level and pace. Here we measure the **other** track on the separate host recording, before the sounds are added. With just one detected companion, we need no estimate of which is nearest. All four sensors enter detection. There is no independent fifth sensor or evidence of two interacting animals.

We paired louder and fainter companions at least 3 dB apart in detected click level above noise, within 1 dB in background noise, keeping the added recording fixed. For each host we also used a recording of similar noise with no detected track. A missing track does not establish silence. The primary contrast subtracts the difference on these controls. Each target has one vote shared among all its pairs.

| Target | Targets | Pairs | Louder vs fainter, found | Matched controls | Net difference in points, approximate 95% range |
| --- | ---: | ---: | ---: | ---: | ---: |
| Quiet slow | 20 | 123 | 55.45% vs 64.39% | 60.39% vs 52.50% | −16.83 (−64.27 to +30.61) |
| Quiet fast | 32 | 225 | 60.48% vs 57.56% | 67.47% vs 62.08% | −2.47 (−28.19 to +23.24) |
| Loud slow | 32 | 210 | 87.80% vs 86.62% | 84.14% vs 87.08% | +4.13 (−18.00 to +26.25) |
| Loud fast | 20 | 105 | 92.08% vs 90.83% | 90.42% vs 89.58% | +0.42 (−26.35 to +27.19) |

The raw quiet slow counts are 89 and 100 hits out of 123 pair appearances (34 and 23 misses), with 94 and 87 hits on the controls. The detector found the target in both mixtures 85 times and in neither 19 times. In 15 pairs it succeeded only with the fainter host, for instance AMAR384 mixes 456 (miss) and 458 (hit). **Four went the other way**, including 3800 (hit) and 3795 (miss) with the same control 3777. In 69 pairs the two controls coincide. Pair counts give more weight to frequently mixed targets than the percentages do.

The quiet slow estimate is −16.15 points on AMAR384 and −17.50 on AMAR705. Requiring at least 70% agreement with the added track and under 30% with the host gave −16.37 points. The 20 targets span 19 UTC dates, 48 dates with hosts and controls. Dropping each of 38 weeks in turn gave −31.97 to −8.50 points. These are deletion estimates, not confidence limits. The jackknife accumulates their variation across weeks and fails the planned test. Matching on noise leaves differences in background spectrum, direction, overlap and number of host clicks.

## Can this make company look faster?

We kept the original interval of every target and weighted it by how often it was found. With perfect recovery the same targets on both sides would give exactly zero. In the actual recordings we compared 804 tracks in pairs with 657 single tracks. Each recorder has equal weight on the log scale.

| Interval relative to the comparison | AMAR384 | AMAR705 | Combined, approximate 95% range |
| --- | ---: | ---: | ---: |
| Selection alone, louder vs its control | −0.85% | +0.42% | −0.22% (−3.89 to +3.60) |
| Selection alone, fainter vs its control | +0.24% | +1.05% | +0.65% (−2.72 to +4.13) |
| Selection alone, both vs controls | −0.31% | +0.74% | +0.21% (−2.99 to +3.53) |
| Observed, two tracks vs one | −3.75% | −2.87% | −3.31% (−6.21 to −0.32) |
| Observed minus selection on log scale | −3.45% | −3.59% | −3.52% (−7.26 to +0.37) |

Selection alone went in opposite directions on the two instruments. Subtraction is a sensitivity calculation. It assumes the same exposure mix in nature and takes company counts as given. Losing one of two tracks can also move the survivor into the single group. The mixtures cannot estimate that error for unseen whales. The [coastwide slope and its corrections](../../discoveries/crowd-pace.md) stand. No response to sound follows from this comparison.

## Could the other lander check the losses?

After scoring we checked dates alone. [The two instruments were together](../adeon/lander-moved.md#how-it-came-up) from 28 October through 16 November 2019. Counting both end dates in full, only 17 of 104 targets and **none of the 20 quiet slow targets** start in that period. Ten of 29 hosts do, but no pair has both hosts in it. None of the 12 controls do. Thus even a perfect clock could not supply a second physical view of these matched comparisons. [T-3725](../../theories/current/ble-angle-loss.md) provides paired observations during that overlap, selected for tracks already linked across sensors. That selection cannot count tracks missed from the outset.

## Coverage and replay

Of 8,994 mixes, we removed 1,204 on days marked other, 299 same-day mixes, 4,395 with several hosts and 222 with disagreeing counts, in that order. This left 1,371 single-host and 1,503 background mixes before pairing. Of 194 targets, 104 supplied pairs (56 on AMAR384, 48 on AMAR705). Their median splits were 16.0 dB and 0.58365 s, 15.9 dB and 0.63458 s respectively. The 663 pairs use just 1,004 distinct mixes, 29 single hosts and 12 controls. Even the quieter targets survived the original 3 dB weakening screen. For the natural comparison 149 tracks failed the day screen, 563 failed regularity or lacked a value, and 1,785 had at least two companions.

From the repository root, Python 3.11+ with SQLite window functions, no network or manual steps:

```sh
python3 -I experiments/neighbour-level/score.py
python3 -I experiments/neighbour-level/check.py
python3 -I experiments/neighbour-level/score.py --pairs
```

[Expected scores and weekly counts](output.txt) · [Input digests](inputs.sha256). The first command verifies the seven tables. The SQLite recount checks the date overlap, rebuilds the matching and checks 663 pairs, 123 quiet slow pairs and −16.8269 points, then +0.2133%, −3.3114% and −3.5172%. The last command prints every assignment, keyed by target recorder and mix ID. H and L mean louder and fainter hosts, EH and EL their controls. Mixes with no output rows count as misses. Code 0 is a miss, 1 an ordinary hit, 2 a hit passing the stricter rule.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences (2020), *ADEON Raw Passive Acoustic Data*, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Reuse of repository summaries only, including @abarsegov's [tracker and pace tables](../crowd-pace/plan.md) and @lemonleks's [day labels](../../tools/whale-minutes.md). No sound redistributed. Independent verification would need a synchronized receiver held out of the detector, with known continuing trains, actual temporal overlap and measured noise. See the [listener guide](../../theories/current/listener-summary.md).
