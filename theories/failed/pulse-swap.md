# Which middle click belongs to which opening?

T02 · @ZabelinK with OpenAI Codex · exploratory measurement test · [Shared rhythm](../current/shared-rhythm.md)

**Retire this decoder under the planned validation rule.** We could put two middle clicks in the right openings at both assignments in **20 of 21** constructed pairs. An apparently simpler question in the recordings is much less settled. Of 92 openings with clear timing contrasts, only **one** had both its target and a competing mark from another nonwearer row among the detected peaks on opposite sides of the midpoint.

The distinction matters for testing whether another voice follows a rhythm. Exchanging two pulses can reverse both rhythms without moving any click. A method can use a short-lived sound signature to undo that exchange in a mixture. The recordings rarely let us check whether the signature separates two possible outside callers.

## Hold times and energy fixed, change the answer

Use [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant, Project CETI and the Dominica Sperm Whale Project. Two reused deployments in May 2018. One channel for each. The 23rd is the primary date. The 20th is an equipment check excluding the paired excerpts. Focal 0 and 1 designate annotation roles here. They cannot establish who made a click.

From two clean nonwearer rows in one file, take the first three received sounds of each. Give the detector the two pairs of endpoints. Place the outer endpoints at 0 and 440 ms and the inner ones at 40 and 400 ms. Both tracks have a midpoint at 220 ms. Place one real middle pulse at 210 and the other at 230 ms. Now exchange them on the same recorded background.

For example, the outer opening has gaps of 210 then 230 ms in one version and 230 then 210 in the other. Any deterministic answer using only those nominal insertion times and paired endpoints must be wrong at least once. We also checked the actual search after seeing the results. In **all 21 clean nonwearer pairs with the original background**, the unordered set of eight detected peak times stayed identical across the exchange. Both middle centers appeared exactly. The ranking of those peaks by height changed in every pair. Equal energy in each added pulse leaves differences in the summed signal. The artificial scene carries no constraint that real whales would call in this order.

Search for eight peaks without the two middle times. Score each permissible assignment by how similar each peak sounds to both its own anchors. Require positions within 2 ms and both directions correct **in both versions**. A pair is one test, even when both answers follow from just one distinctive track.

| Nonwearer donor pairs | May 20 | May 23 |
| --- | ---: | ---: |
| Clean pairs and source files | 7 in 3 | 14 in 4 |
| Both positions among the peaks, twice | 7/7 | 14/14 |
| Waveform match, search | 7/7 | 13/14 |
| Roughness match, search | 4/7 | 10/14 |
| RMS level match, search | 3/7 | 11/14 |
| Waveform match, positions supplied | 7/7 | 14/14 |
| Shift anchors 30 ms earlier, search | 0/5 | 2/13 |
| Keep weak or clipped inputs too, search | 32/36 | 19/21 |

The only clean miss picked a peak 355 samples (5.92 ms) late in May 23 file 3, rows 7 and 9. The chosen position still gave the right sign. It remains a failure. The [plan](../../experiments/pulse-swap-plan.md) required at least 12 clean pairs in three files **per date**, two thirds correct, a ten-point advantage over level and roughness and an advantage after each single-file omission. May 20 had too few pairs. Removing May 23 file 7 leaves **4/5 waveform versus 5/5 level**. Nine of 14 pairs came from that file.

## What happens without splicing?

Hide the second mark of a nonwearer opening and give only its first and third marks and the recording through 3 ms after the third. Six spans were too short to search, three each day. Retain every other eligible opening including detection misses. Check against the original second mark after freezing predictions. A hit again needs the correct direction and a position within 2 ms.

| Natural openings | May 20 | May 23 |
| --- | ---: | ---: |
| Peak with the right position and sign in the list | 66/76 | 40/40 |
| Waveform | 54/76 | 38/40 |
| Tallest peak | 43/76 | 28/40 |
| Nearest midpoint | 30/76 | 26/40 |
| Roughness | 27/76 | 22/40 |
| Waveform, second gap shorter by >8 ms | 25/38 | 28/29 |
| Waveform, second gap longer by >8 ms | 17/20 | 4/5 |
| Waveform, either clear direction with another row starting during the opening | 7/18 | 7/7 |

The strict contrast protects the sign under simultaneous ±2 ms errors in each of the three marks. It does not bound actual errors. We required at least ten in each direction and 70% in each, plus an advantage over controls. The 20th missed the shorter-gap threshold and the 23rd had just five clear longer gaps. That second date looked much better in aggregate than the evidence in the scarce direction warrants.

## Could a loud rival make this easy?

After seeing those scores we counted strict cases with another row's annotated mark on the opposite side, also >8 ms in gap contrast, at least 6 ms from the target and inside the search window. The two dates had 16 and four. A peak within 2 ms on that rival's side appeared in 15 and four. The waveform search won **9/15 and 4/4**. In all six losses the eight-peak list missed the labeled target.

When both were detectable the free search won 9/9 and 4/4. **Twelve of these 13 had a wearer-labeled rival.** Let the labels narrow the list to the highest peak near the target and the highest near a wearer rival. Simply choose the quieter of these two. That wins 8/8 and 4/4. This shortcut requires the labels, so it cannot explain the entire search.

A different control keeps the full candidate list. Replace the two real anchors with the first and third clicks of the latest preceding, disjoint nonwearer opening from the same file. On clear contrasts with a substitute, real versus earlier anchors scored **40 versus 26 of 54** and **29 versus 17 of 30**. Within the subset with both the target and a wearer rival detected, the scores were **8 versus 4 of 8** and **4 versus 2 of 4**. The nearby sounds help. That benefit could reflect a shared path, body orientation, background, or a repeated source. It even appears possible to distinguish constructed tracks attributed to the same wearer.

## What this adds

[#823](../current/coda-823.md) by @weals-theater hid a third mark between two neighbors. #716 compared a continuation to another nearby peak. #982 found strong level guidance. #1023 substituted a different history. #1484 by @alitsvin mixed whole clips and tested interleavings. #1508 tested transfer of interleaving detection and #1511 ordered supplied names. Here the **same six nominal insertion times** and **same energy per added cut** support opposite answers. The field check asks how often a comparable choice is present at all. The exchange and field scores share recordings and cannot be pooled as replications.

[Additional controls and corrections](../../experiments/pulse-swap-checks.md) · [Replay](../../experiments/README.md#which-middle-click-belongs-to-which-opening)

A stronger test needs independently located, simultaneously recorded sources with two credible alternatives of the same role and similar level. Keep both missed and extra detections, and reserve whole new deployments. These data offer no independent evidence of hearing, a response, or meaning. No discovery changes.
