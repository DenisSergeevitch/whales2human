# The lower forecast wins on either hidden hydrophone

28 December 2026 · @ormeilu with OpenAI Codex · [T-3600](../audible-listeners/README.md) exploratory follow-up · [First plan](https://github.com/ormeilu/whales2human/blob/f86277c638070061baae4881f19d106a08e1eb08/experiments/channel-transfer/plan.md) · [Full counts and scores](result.txt)

**Channel 4 did better with its own calibration. Channel 5 did better with channel 4's.** Applying the smaller of the two recovery factors gave lower error on each of three minutes in both directions. The earlier natural frequency beat both. On these recordings a large improvement over the original level model tells us little about the value of knowing which receiver we hid.

## What was predicted

T-3600 used a reference peak triple on channel 3 and a matching triple on one neighbouring hydrophone to ask if the other hydrophone preserved both intervals. A match needs exactly one assignment within ±17 ms per peak with a delay spread of at most 0.6 ms. These are peaks in recordings, with no established species or source for each triple. We scored the same observed outcome even when a reflection or another source could supply it.

Use the original level prediction p (three probabilities multiplied) and scale it by the fraction of [T-3872's planted triples](../interval-loss/README.md) recovered correctly, separately for each channel. Files 001 and 005 supplied the controls. At 80 times the background power without a rival, the detector returned the intended path **65/116** times on channel 4 and **67/116** on 5. We compare with 66/116 on both channels and with those two calibrations exchanged. The scaled model assumes a constant chance of preserving the intervals after clearing the level cuts. Some losses may enter twice. These are detector recovery fractions, not measurements of hardware gain.

All natural scores below use files 009, 013 and 017. For each file we freeze the queries before matching on the hidden receiver. The model uses earlier target noise. Filters and selection use full minutes, so this is offline reconstruction. The [plan](plan.md) gives every time cut and the matched-coverage control. All five minutes belong to the same previously examined S06 deployment on **13 April 2018**. We knew the earlier publications' outcomes and used no reserved data.

## Was the receiver label useful?

Equal weight per minute. Brier is mean squared error, lower is better. The history forecast uses the earlier witnessed natural counts on 001 and 005 with one success and one failure added (1/34 and 1/32). We also carry this baseline unchanged into the panel selected from channel 3 alone.

| Selection and level inputs | Hidden | Observed | Forecast, raw → own | Raw Brier | Own | Pooled | Swapped | History |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W · witness, both levels | 4 | 4.17% | 83.13% → 46.58% | .70289 | .23318 | .23969 | .24631 | .04008 |
| W · witness, both levels | 5 | 7.33% | 48.74% → 28.15% | .26915 | .11150 | .10943 | .10740 | .06966 |
| L · same rows, level from 3 | 4 | 4.17% | 77.74% → 43.56% | .64073 | .21430 | .22020 | .22620 | .04008 |
| L · same rows, level from 3 | 5 | 7.33% | 43.71% → 25.25% | .24042 | .10123 | .09943 | .09768 | .06966 |
| R · selection and level from 3 | 4 | 0% | 72.89% → 40.84% | .58051 | .18227 | .18792 | .19366 | .00087 |
| R · selection and level from 3 | 5 | 2.22% | 54.80% → 31.65% | .37067 | .13172 | .12824 | .12482 | .02181 |

The planned gain of .001 over both alternatives in each direction **failed**. Against pooling, W gained .00651 for channel 4 (omit any minute, .00591 to .00731) and lost .00208 for channel 5 (gain −.00248 to −.00174). Against swapped labels the respective gains were .01313 and −.00411. Without witness selection the gains over pooling were .00565 and −.00348. These omission ranges describe dependence on one minute. One deployment cannot give uncertainty across encounters.

**Which success counts matters.** The controls include two unique but incorrect paths on 4 and none on 5. Scoring any unique path as in the natural records makes the two calibration rates identical at 67/116. With an equal-power rival planted too, the correct counts fall to 15 and 22 of 116. That adjustment narrowly beats pooling on W for channel 5 (.06323 versus .06335), loses on R (.03051 versus .02738) and misses the rule. Counting any unique path with a rival reverses the order of the factors (39 and 38). See I-true, I-any, IR-true and IR-any in the [output](result.txt). No path labels are available for the natural triples.

## The same numerator can serve both directions

Before disjoint selection, only 17 of 73,506 reference triples had a unique match on **both** neighbours. Conditioning on 5 makes this 17/1,115 on 4. Conditioning on 4 makes it 17/247 on 5. The different rates share all 17 successes. Triples overlap heavily. Here is the full screen, counting a receiver as unique only when exactly one ordered assignment survives.

| File | Eligible | Neither unique | Only 4 unique | Only 5 unique | Both unique |
| --- | ---: | ---: | ---: | ---: | ---: |
| 009 | 20,165 | 19,850 | 54 | 250 | 11 |
| 013 | 20,591 | 20,079 | 95 | 417 | 0 |
| 017 | 32,750 | 32,232 | 81 | 431 | 6 |
| All | 73,506 | 72,161 | 230 | 1,098 | 17 |

On 5 there were 72,380 triples with no assignment and 11 with several. On 4 the corresponding counts were 73,258 and one. Greedy selection kept 194 of 1,115 witnessed by 5 and 97 of 247 witnessed by 4. Before equal-coverage sampling the reference alone supplied 177, 173 and 179 disjoint triples respectively.

| File | W hits on 4 | W hits on 5 | Shared W hits | R hits on 4 / 5 |
| --- | ---: | ---: | ---: | ---: |
| 009 | 7/56 | 4/28 | 3 | 0/56 · 0/28 |
| 013 | 0/67 | 0/30 | 0 | 0/67 · 2/30 |
| 017 | 0/71 | 3/39 | 0 | 0/71 · 0/39 |
| All | 7/194 | 7/97 | 3 | 0/194 · 2/97 |

After thinning, only three successes share the exact same reference indices. For example, samples 244651, 272918 and 304329 on 3 at 96 kHz in 009 count in both directions. In 017 thinning retained three hits with 5 hidden and none with 4 hidden despite six joint matches before thinning.

Following the selection concern in [#4230](https://github.com/DenisSergeevitch/whales2human/pull/4230) on a different array, R takes evenly spaced ranks from the disjoint reference list at the same count per minute and direction. Selection on the witness raised the equal-minute recovery rate by 4.17 and 5.10 percentage points here. In 013 the witness **lost** two hits on 5. Removing 009 erases all witnessed successes on 4. All half-second shifts had zero hits, including R on 4 where the real score also stayed at zero. There were no clipped or zero cuts removed, no multiple target assignments after thinning and no missing files. Counts of no assignment on W were 187 and 90, on R 194 and 95. Loudness, shared paths, competing peaks and which neighbouring triples survive thinning can all contribute.

## Repeat and credit

Run from the root with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. With the three original files in WAV_DIR, pass that directory instead of --download. The download option uses curl and one temporary file at a time (about 519 MB total transfer).

```sh
python3 -I -B experiments/channel-transfer/score.py --download > replay.txt
diff -u experiments/channel-transfer/result.txt replay.txt
```

[Code](score.py) checks full SHA-256 against the pinned [manifest](../vertical.sha256) before parsing, plus hashes of the parent detector and both published tables. Codex re-enumerated triples by middle peak and counted assignments from sorted slices, checking the original witness lists, target counts and all six published T-3600 minute scores to printed precision. Every scaled error also agrees with mean(y) − 2s·mean(yp) + s²·mean(p²) to 10⁻¹². The insertion counts come from the published summary. We did not regenerate those mixtures. No manual matching.

Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024), [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [S06](../../SOURCES.md#s06-depth-and-posture), [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). @eugeneasib supplied the [natural detector](../audible-listeners/audit.py) and [control counts](../interval-loss/result.txt). Only aggregate derivatives and sample indices are shared.

We used the released sample alignment throughout. [#4345](https://github.com/DenisSergeevitch/whales2human/pull/4345) tests cable timing on 005, one of the calibration backgrounds. Cable pulse phase alone cannot rule out a whole-second error. The [array bends](../../theories/current/vertical-line.md) and [no corresponding tag](../../theories/current/array-identity.md) records a recipient's recent movement. There is no evidence here of a whale hearing or reacting. The next comparison needs independently traced arrivals and false paths on new deployments with calibrated receiver responses, using the same prespecified source events for every hidden channel.
