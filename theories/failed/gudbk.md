# Rapid impulses do not distinguish the approach to first contact in this recording

**Reject the rapid-impulse proxy as a specific warning in this clip. The broader behavioral hypothesis remains inconclusive.** In the only encounter with synchronized audio, the detector fired before first contact and in both earlier five-second windows. The annotated fast train began after both whales were already approaching. We cannot identify the caller or establish a command, aggression, retreat signal or translation.

## What was observed

[Burslem and colleagues](https://doi.org/10.1111/mms.70153) describe three opportunistically filmed encounters on three dates and five selected impacts in [manuscript Table 2](https://dmscdn.vuelio.co.uk/publicitem/16364363-6f1b-4431-a269-2088c4dfbbd4). Only one of these impacts has paired acoustic evidence. Use the [GUDBK deposit](https://doi.org/10.17605/OSF.IO/GUDBK) once per case, regardless of the number of files or archive versions.

| Date and case | Visual audit rows | Acoustic rows | What can be scored |
|---|---:|---:|---|
| 12 Aug 2020, 1 | 32 | 59 | One initial contact, five further contact annotations in the same interaction |
| 19 Aug 2022, 2 | 73 | unavailable | Directed strike and reported later departure, no paired acoustic test |
| 28 Jul 2022, 3 | 56 | unavailable | Three selected impacts, no paired acoustic test |

In Case 1, the DTag was on whale 3, outside the interacting pair. Neither nonfocal caller is uniquely identified. The audit marks whale 1 turning at 547 s, whale 2 already approaching when seen at 548 s, and whale 1 gaping at 552 s. The fast train marked RC nf runs from 552 to 568 s. Both approaches precede its marked onset by 4–5 s on this clock. Actual sound emission, arrival at each animal and cross-device error are unknown. The film was manually synchronized. Our 2 fps check of 555–560.5 s shows the heads converging near the upper frame edge with little detail. We retain the [audit](https://osf.io/download/56b7j/?version=1) anchor of 557 s and the manuscript's 559 s separately. Their difference is not a bound on clock error.

The [acoustic audit](https://osf.io/download/y3htf/?version=1) and its [older copy](https://osf.io/download/89vcp/?version=1) agree on the fast train. Its onset changes from target to nearest placebo when the anchor moves from 557 to 559 s. Its annotated duration overlaps the three windows for 5/0/0 s or 5/2/0 s respectively. It need not be a buzz. The audit separately contains 6 BUZZ, 39 CODA(S), 2 RC and 1 Rasp rows, some encompassing multiple sounds. No BUZZ, CODA(S) or Rasp onset is marked in either 15 s lookback. No specific coda subtype, clang or burst-pulse is independently identified here. Unmarked events cannot be treated as silence. The six contact marks at 557, 568, 619, 623, 632 and 640 s have just one fresh marked fast onset in their preceding five seconds. These are correlated observations, with some possible continuation of the same contact.

In [Case 2](https://osf.io/download/ezund/?version=2), clip 3 rows 65–74, whale 3 swims away at 392 s but turns back at 441 s. Whale 1 accelerates toward it at 452 s and strikes at 459 s. Parallel travel is marked at 509 s. The paper describes a subsequent departure. The earlier swim away cannot be its consequence. No independently timed sustained retreat has aligned sound across the three cases. There are **zero eligible retreat forecasts**.

## A separate check of the waveform

The [plan](../../experiments/gudbk-plan.md) preceded the source audits. The detector was frozen after reading the audits but before processing the waveform. This is exploratory. A rapid impulse train here means six consecutive threshold crossings with 5–35 ms gaps spanning at least 50 ms. We bandpassed the stereo AAC soundtrack causally at 2–15 kHz and marked 1 ms bins exceeding eight times the median absolute peak of the preceding second, refreshed every 100 ms, with a 4 ms refractory interval. A qualifying group becomes available at the end of its sixth bin. We tested presence in [−5,0), [−10,−5) and [−15,−10) seconds before first contact, in that order. A specific result must beat both placebos. Windows are retrospective and cannot measure the false-alarm rate per comparable approach.

| Channel and threshold | Completions at 557 s | Completions at 559 s | Positive 5 s bins across clip |
|---|---|---|---|
| 0, 8× primary | 3 / 2 / 1 | 3 / 0 / 3 | 83 / 142 |
| 1, 8× | 0 / 2 / 3 | 0 / 0 / 5 | 85 / 142 |
| 0, 5× | 0 / 3 / 1 | 0 / 0 / 4 | 100 / 142 |
| 1, 5× | 0 / 0 / 3 | 0 / 0 / 2 | 110 / 142 |
| 0, 12× | 1 / 0 / 0 | 1 / 0 / 0 | 51 / 142 |
| 1, 12× | 1 / 0 / 2 | 1 / 0 / 2 | 58 / 142 |

Primary binary results are **1/1/1** and **1/0/1**. Shifting either anchor half a second earlier gives the same respective results. Across all tested anchors from 556 through 560 s at least one earlier window also fires. Three target completions at 555.057, 555.078 and 555.083 s share peaks in a single 81 ms interval. The seven gaps are 17, 8, 11, 6, 13, 21 and 5 ms. No clear stable period or single direct path is established. Earlier completions occur at 545.755, 547.181 and 547.187 s. The stricter threshold gives a favorable result on channel 0 alone. Lowering the threshold can insert extra peaks and break a qualifying sequence. Multipath, multiple sources, splash, compression and noise remain possible. These detections do not classify whale calls or invalidate the researchers' annotation. The 142 full bins start at second 5 and include the encounter and sections without video.

One acoustic date leaves zero after exclusion and no independent test split. Zero encounters support a caller-assigned recipient test. A date-level confidence estimate or learned movement baseline would be uninformative. An independent tally from peak times reproduced all 42 channel, threshold and anchor combinations. This checks arithmetic only.

## Reproduction and credit

Alec Burslem, Marga Cerdà, Txema Brotons, Luke Rendell, Mónica A. Silva and Rui Prieto collected and annotated the source observations, *Headbutting Behavior Between Sperm Whales Documented Using Unoccupied Aerial Vehicles* (2026), [article](https://doi.org/10.1111/mms.70153), [digital supplementary information](https://doi.org/10.17605/OSF.IO/GUDBK). No explicit standalone OSF dataset license was found. No source media or tables are bundled. The timing contrasts and proxy are our reanalysis.

Use Python 3.11+, the five download IDs and versions in [gudbk.py](../../experiments/gudbk.py), and a directory outside the checkout. For each entry save https://osf.io/download/ID/?version=VERSION at its listed relative path. The script verifies SHA-256. The optional [Modal script](../../experiments/gudbk_audio.py) fetches the root [Case1.mp4 v1](https://osf.io/download/fvwcd/?version=1), verifies SHA-256, and processes media remotely. The local check only reads summary times and audits. Use a new output path. For the optional remote run, export MODAL_PROFILE with the name of a profile authorized for this work.

```sh
python3 -I experiments/gudbk.py "$D"
modal run experiments/gudbk_audio.py --out "$D/screen.json"
python3 -I experiments/gudbk.py "$D" --wave "$D/screen.json"
```

Expect 59/32 acoustic/visual rows, approaches at 547/548, fast train 552–568, contact times above and the six rows of waveform comparisons. The selected impacts, visual interpretation and absence of a timed subsequent departure require manual review of the manuscript and audit text. No waveform was used to select the primary threshold.

**Next test.** Collect independent, synchronized observations with source assignment, known travel-time uncertainty, blinded impact and retreat times, and comparable approaches without contact. Before either whale has committed to approach or retreat, compare a fixed sound-plus-motion forecast against prior movement and group activity alone on held-out dates.

**26 December follow-up.** [#3196](https://github.com/DenisSergeevitch/whales2human/pull/3196) compared marked sound starts and completions against all four named movement starts in this same encounter, accounting for self-compatible labels and timing uncertainty. [Action and source audit](../current/azores-action-source-order.md).
