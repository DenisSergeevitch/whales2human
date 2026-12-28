# T-63 · Are the seven W04 transfer hits real seven-click codas?

**Status: open. Two of the seven hits are placed and counted, and only one has an agreed count of seven; at least five placed hits are needed.** The [frozen plan](../../experiments/w04-blind-recount-plan.md) is unchanged. Under its identification rule, none of the four matched cases on tapes with public cuts was located, and five of the seven hits were not identified in the public audio checked. On the museum's whole-tape masters of all 11 Watkins tapes ([#1818](https://github.com/DenisSergeevitch/whales2human/pull/1818)), the same rule again located none of the 19 matched cases. [Coda order](#placed-by-order-on-the-tape-and-counted-blind) then placed one hit, 19810347. Two blind counters both gave it seven clicks, but disagreed on its status label, so its frozen verdict is AMBIGUOUS ([#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095)). [With the channel clocks aligned](#with-the-channel-clocks-aligned), a post hoc search placed a second hit, 19900668, but the two counters gave it six and seven clicks ([#3947](https://github.com/DenisSergeevitch/whales2human/pull/3947)). Owner [@vsem-azamat](https://github.com/vsem-azamat) · [#63](https://github.com/DenisSergeevitch/whales2human/pull/63), [#1818](https://github.com/DenisSergeevitch/whales2human/pull/1818), [#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095).

**Question.** [#28](https://github.com/DenisSergeevitch/whales2human/pull/28) scored the frozen [W04](../../discoveries/fourth-click.md) rule on Caribbean encounters outside the published W04 comparison ([Vachon et al. 2022](../../SOURCES.md#s28v-caribbean-repertoires)). **7 of 19** matched sharp openings reached seven clicks, against **0.33 expected** from mild peers. Each of those seven is a row in an annotation table, with 7–10 annotated clicks. Are they single codas of at least seven clicks from one caller? A row could also be two codas run together, a coda plus another whale's clicks, or a coda plus echoes. If the hits are boundary artefacts, the transfer measures where an annotator closed a coda ([T03](endings.md)). This audits the annotation of #28's encounters. Any novelty belongs to the published W04 comparison, not to this check.

## On the museum's master tapes

*[#1818](https://github.com/DenisSergeevitch/whales2human/pull/1818), 2026-12-23. [Plan](../../experiments/w04-master-recount-plan.md) committed at `9efd2e7` before any coda was located, with dated notes before and after the run. [Full output](../../experiments/w04-master-recount-locate.txt).*

On 22 December @ponikarovskii [found](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7968125548) that the New Bedford Whaling Museum's catalogue holds digitised master files of the Watkins tapes ([S1818M](../../SOURCES.md#s1818m-watkins-master-tapes)). Each is a whole tape of 25–30 minutes per hydrophone channel, not a short cut. The museum has masters for all 11 tapes in #28's design, including the five with no public cut (81031, 81032, 84015, 90036, 90040). We searched 39 channel files, one digitisation per tape, with #63's frozen rule: the same detector, the annotated interval pattern within 3 ms, exactly one fitting event, and the 5 % decoy gate. Reading A used the annotated gaps as given. Reading B used one time scale per tape, chosen on ordinary codas only.

**Result: none of the 7 hits and none of the 19 matched cases was located under either reading. No clip was cut and nothing was counted.** The plan had named this outcome as uninformative.

| Hit (coda#) | Tape | Reading A | Reading B |
| --- | --- | --- | --- |
| 19810347 | 81032 | Fits once; unreliable | Fits once; unreliable |
| 19900339 | 90009 | No fit | Fits once; unreliable |
| 19900668 | 90040 | Ambiguous, 2 events | Ambiguous, 3 events |
| 19900686 | 90033 | No fit | No fit |
| 20180873, 20181060, 20181071 | `DSWP18_` files | No master | No master |

"Unreliable" means that codas with the same click count from other years, which cannot be on the tape, were also located once on that tape in 5 % of searches or more. The six matched non-hits on Watkins tapes were ambiguous (2–12 events) or fit once but unreliably. The 20 peers on Watkins tapes and the one unmatched sharp case there were ambiguous, unreliable or without a fit. Of the 788 annotated codas of these 11 tapes, 7 were located under reading A and 11 under reading B; six of them, under either reading, are on tape 81032.

**Two separate failures.** Lack of specificity explains the ambiguous and the unreliable hits (19810347 and 19900668, and 19900339 under reading B). It does not explain why 19900339 and 19900686 have no fit under reading A. **The cause of those two is unknown.** The tape and the annotation may run on different time bases, the detector may have missed a click, or the file may not cover the part of the tape that holds the coda.

**The choice of digitisation matters.** For each tape we searched the files with the highest sample rate. A later exploratory test, kept out of this result ([#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095)), found that the codas of 90033 line up in number order at scale 1 on the museum's 60.6 kHz file of channel 4, which we had set aside, but not on the 192 kHz files searched here. The 192 kHz files of 90033 therefore probably run on another time base than the annotation. The same may hold for 90007, 90008, 90009 and 90011.

**Why the rule is not specific on whole tapes.** The detector finds 2.8–10.1 peaks per second on each channel. Over 25–30 minutes and 2–4 channels, a 3 ms match to a pattern of five to eight clicks is no longer specific. Under reading A, codas from other years fit exactly once in **14–35 %** of searches at 6 clicks and **8.5–35 %** at 7 clicks. At 9–12 clicks the rate is below 5 % on 9 of the 11 tapes (0.4–7.3 % overall), and at 8 clicks on three: 81031 (30/603), 81032 (16/603) and 90011 (23/627). It is also below 5 % at 5 clicks on 90007, 90033, 90036 and 90040 (0.04–2.2 %), but not because the search is selective there: nearly every such search fits at two or more places and is ambiguous. The public cuts failed the same way on a smaller scale ([below](#which-audio-we-could-not-obtain-or-align)).

**Reading B carries no information about the time base.** On every tape, 92–100 % of ordinary own codas fit somewhere, but so did 72–100 % of 5-click codas from other years. The chosen scales (0.9225–1.1175) do not agree with those fitted on the public cuts of the same tapes: 90007 1.045 against 1.070, 90009 0.9225 against 1.075, 90033 1.1175 against 1.095, 90039 0.9875 against 1.055. As the maintainer noted in review, the plan's 60 % rule needs a margin over the foreign rate. Any margin above 0.07 makes reading B equal to reading A on all 11 tapes, so the outcome stays the same.

**What the masters do and do not give.** They are a new copy of the four tapes that hold 4 of the 7 hits: 81032, 90009, 90033 and 90040. The 1984 tape, the April 1990 tapes and 90033 are at 192 kHz, the others at 60.6 kHz. Whether each file covers its whole tape is not known. Even with all four located, the hits would stay below #63's guard of 5 of 7, so no verdict on #28 can come from these tapes alone. A per-hit count needs a time anchor: the start or click times of the annotated codas on their tapes. With those, a coda could be searched within a few seconds instead of half an hour.

**Not tried here.** Two exploratory routes remained, each needing its own plan and decoy test. If S28V coda numbers follow tape time, the tape's codas could be aligned in order; [#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095) takes this up. On 90009 and 90033, the search could be limited to the spans covered by the public cuts.

## Placed by order on the tape, and counted blind

*[#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095), 2026-12-23, exploratory. [Plan](../../experiments/w04-order-align-plan.md) committed at `300cbc6` before the method was run on a real tape, with dated notes before each later step. [Output](../../experiments/w04-order-align.txt), [scores](../../experiments/w04-order-align-scores.csv).*

**S28V coda numbers follow tape time on 8 of the 11 Watkins tapes.** S28V gives no times, but codas with higher numbers start later on the tape. For each tape we took the heaviest chain of pattern fits whose start times rise with coda number, and compared it with 199 shuffles of the numbers. Each shuffle could pick its own best time scale. The cases and peers of #28 were left out of the chains.

| Tape | File searched | Chain score | Best of 199 shuffles | Best scale | Anchored codas |
| --- | --- | ---: | ---: | ---: | ---: |
| 81031 | 60.6 kHz | 245.5 | 87.3 | 1.000 | 38 |
| 81032 | 60.6 kHz | 343.1 | 121.5 | 1.000 | 50 |
| 84015 | 192 kHz | 482.3 | 141.1 | 1.000 | 70 |
| 90009 | 60.6 kHz | 216.0 | 101.9 | 1.000 | 32 |
| 90033 | 60.6 kHz | 215.3 | 110.7 | 1.000 | 32 |
| 90036 | 60.6 kHz | 70.6 | 57.1 | 1.000 | 12 |
| 90039 | 60.6 kHz | 78.3 | 52.9 | 1.000 | 9 |
| 90040 | 60.6 kHz | 449.2 | 132.4 | 1.000 | 68 |

Each has p = 0.005, the smallest value 199 shuffles allow. The scale was free to take any of 45 values from 0.900 to 1.120. Tapes 90007, 90008 and 90011 did not pass in the files we have (p = 0.02 to 0.83).

**The digitisation decides.** Tapes 90009 and 90033 failed on the museum's 192 kHz files (p = 0.28 and 0.05) and passed on its 60.6 kHz files. The rule for each new set of files was committed before it was searched. S28V was therefore probably measured on the 60.6 kHz digitisation of these tapes. 90007 also failed on two of its 44.1 kHz files. Files at 60.6 kHz may exist for 90007, 90008 and 90011 too; none of these tapes holds a hit, and we did not search them.

**One hit is placed.** A case is placed if exactly one fit lies between its anchored neighbours and fewer than 5 % of codas from other years fit there.

| Hit (coda#) | Tape | Window | Foreign codas with a fit there | Outcome |
| --- | --- | ---: | ---: | --- |
| 19810347 | 81032 | 16.5 s | 0 % | **Placed.** Largest gap error 0.09 ms |
| 19900668 | 90040 | 94.6 s | 4.0 % | Two fits, probably one coda on two clocks |
| 19900339 | 90009 | 741.7 s | 9.3 % | Two fits, probably one coda on two clocks |
| 19900686 | 90033 | 203.8 s | 1.0 % | No fit on any of the four channels |

Three matched non-hits (19810260, 19810343, 19840161) and six peers were placed too. The search of 90009 and 90033 at 60.6 kHz came after the count below. It placed no hit, so no second set of clips was cut.

**Two clocks on one tape.** The files of channels 1–2 and of channels 3–4 do not run together. The maintainer found this in [review](https://github.com/DenisSergeevitch/whales2human/pull/2095), and codas that fit on both pairs confirm it ([offsets](../../experiments/w04-order-align-clocks.txt)):

| Tape | Channels 3–4 start later than 1–2 by | Codas on both |
| --- | --- | ---: |
| 90009 | 2.03 s at 425 s, 2.40 s at 502 s | 15 |
| 90033 | 0.66 s at 1234 s, 0.84 s at 1432 s | 18 |
| 90040 | 0.14 s at 308 s, 0.61 s at 1462 s | 52 |

These rows compare channel 1 with channel 3 (90040: with channel 4). Within a pair the offset stays within 0.03 s. On 84015 all four channels share one clock. On 90036 and 90039 the anchored codas fit on one pair only, so the offset is not measured. Our event rule joins fits within 0.1 s, so it counts one coda twice when it is found on both clocks. Hit 19900668 fits at 1412.71 s on channels 1–2 and at 1413.31 s on channel 4. Hit 19900339 fits at 502.80 s on channels 1–2 and at 505.23 s on channels 3–4. Both distances match the offset of their tape at that moment. The frozen rule was not changed, so neither hit is placed here. The order test does not depend on this: the maintainer recomputed it with the same result.

**Blind count.** We cut 42 clips: the hit, the three non-hits, five of the peers, 11 ordinary long codas and 22 ordinary short ones. Two separate agent sessions counted them with only the [protocol](../../experiments/w04-master-recount-protocol.md) and the clips. The key's hash and the scoring script were committed before the counts were read.

- **Both counters gave the annotated number of clicks in all 42 clips,** including 22 of 22 ordinary short codas (the accuracy check, which needed 80 %) and 11 of 11 ordinary long ones.
- **Hit 19810347: both counted seven clicks from one caller. The frozen verdict is AMBIGUOUS.** One counter filed SPLIT with seven clicks kept, the other AMBIGUOUS. Both reacted to one weak click at 2.980 s in the clip, just before the seventh coda click. Both left it out, because its waveform differs. The rule asks for the same status from both.
- **The status labels are not reliable here.** The counters agreed on status in only 24 of 42 clips. Of the 11 ordinary long codas, 4 were CONFIRMED and 7 AMBIGUOUS, so the hit's label is what an ordinary long coda gets.

**What this shows.** In the codas we could place, two counters found the annotated **number** of clicks. That is all the count supports. It does not show that each coda comes from one caller or is one series: SPLIT means a split series or mixed callers, and the counters agreed on status in only 24 of 42 clips. For one hit, the number seven is confirmed and its source is not. The other six hits are not counted, and #63's guard of 5 located hits is far from met. No verdict on #28 follows.

**Count sheets.** Both are [published](../../experiments/w04-order-align-counts/) as filed, with click times, other clicks, IPI and notes, and each counter's description of its method. SHA-256: `a.csv` `20f747799960b21a89ca34681e7e2c2538ac6df9db34e61c50cbbdb5d58165e5`, `b.csv` `78222c4ed2edf1ab928089e8685e9d9f2fabc688c97e2eb4ee5d834db111382d`. The column `clip` of the [scores](../../experiments/w04-order-align-scores.csv) links each row to its coda.

**Limits.** A coda is placed only if the detector found every annotated click, so a count below the annotation was unlikely from the start. A count above it was possible and did not occur. Some clips overlap, since neighbouring codas are seconds apart, so the 42 are not independent. Both counters are sessions of one AI model, set their thresholds on these clips, and had this repository's instructions and memory notes loaded, which they report not using. No person has counted the clips.

**New: start times.** [`w04-order-align-anchors.csv`](../../experiments/w04-order-align-anchors.csv) gives the start time of 311 S28V codas on the museum's files of the eight tapes. S28V itself has none. The column `file` names the channel each time was read from, and `clock` the channels that share its clock. **Compare times only within one clock.** The table mixes both on three tapes: 90009 (31 codas on channels 1–2, 1 on 3–4), 90033 (7 and 25) and 90040 (35 and 33). Of the 311 codas, 100 also fit on the other clock, and `other_start_s` gives that time. An earlier version of this page took five starts on 90033 that differed by 0.70–0.78 s between two runs for a coda and its echo. That was wrong: they are the two clocks. [#2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) placed 78 of these codas independently, and all agree in time.

**Next.** A search with the clocks aligned, under its own rule and labelled post hoc, is [below](#with-the-channel-clocks-aligned). The masters can still give at most four of the seven hits, below the guard of five. A verdict needs the audio of the three `DSWP18_` hits, and the annotators' tape time for 19900686.

## With the channel clocks aligned

*[#3947](https://github.com/DenisSergeevitch/whales2human/pull/3947), 2026-12-27, **post hoc**. [Plan](../../experiments/w04-clock-align-plan.md) committed at `1f681c1` before the search, but after the fits of the two hits were seen. [Output](../../experiments/w04-clock-align.txt), [scores](../../experiments/w04-clock-align-scores.csv), [count sheets](../../experiments/w04-clock-align-counts/).*

On 90009, 90033 and 90040 we fitted the offset between the two channel pairs as a line in time, on anchored ordinary codas only, and moved the fits on channels 3–4 to the clock of channels 1–2. Everything else in the order method stayed the same.

| Hit (coda#) | Tape | Window | Foreign codas with a fit there | Outcome |
| --- | --- | ---: | ---: | --- |
| 19900668 | 90040 | 94.0 s | 4.0 % | **Placed** |
| 19900339 | 90009 | 741.7 s | 9.7 % | One fit, but the 5 % gate fails |
| 19900686 | 90033 | 204.6 s | 1.0 % | No fit |

The plan predicted the first two outcomes. With the offset reversed in sign, both hits have two fits again. Two peers, 19900594 and 19900103, are newly placed.

**Blind count: the two counters do not agree on 19900668.** One gave it 6 clicks and the other 7, both with the label AMBIGUOUS. The clip is weak: the candidate clicks stand only about 10 dB above the noise, and the counters differ on the last one. Seven clicks are therefore neither confirmed nor refuted for this hit. In the other nine clips both gave the annotated number, including 7 of 7 ordinary short codas (the accuracy check) and peer 19900103 with seven clicks. The set has no ordinary long coda, so accuracy on long, weak codas is not measured. Both counters are sessions of one AI model, and no person has counted the clips.

**Limits.** Two of seven hits are placed, below #63's guard of five. The masters can give four at most. No verdict on #28 follows. On 90009 the offset was measured at 425–502 s only and is wrong by 0.15 s or more after 1243 s, so codas there still count twice. The plan had accepted this, because it can only prevent a placement: peer 19900356, placed before, is not placed here.

## Which audio we could not obtain or align

On 2026-12-20, five of the seven hits were not identified in the public audio we checked. No holder has confirmed whether those recordings were released. For the other two hits, the public cuts could not be aligned with the annotation under the frozen rule. The [plan](../../experiments/w04-blind-recount-plan.md#locating-targets-in-the-public-watkins-cuts-review-revision) explains how each was checked.

| Hit (coda#) | Recording in S28V | Public audio | Located by the frozen rule? |
| --- | --- | --- | --- |
| 19810347 | Watkins tape 81032 | No cut from this tape in the [`wmmsdb`](../../SOURCES.md#s63w-watkins-database) copy of the 15,245 public cuts or its search index | Not attempted |
| 19900339 | Watkins tape 90009 | 2 segments (7:31.8–10:42.2 and 20:44.0–24:23.2), 4 channel cuts each, including 90009007 | **No.** No fit within 3 ms |
| 19900668 | Watkins tape 90040 | No cut from this tape | Not attempted |
| 19900686 | Watkins tape 90033 | 1 segment (20:40.0–26:03.0), 4 channel cuts, including 90033002 | **No.** No fit within 3 ms |
| 20180873 | `DSWP18_20180321_175626_478_ds48kHz` | Not identified in the public [`orrp/DSWP` snippets](../../SOURCES.md#s07-wham-clips) checked (0/23 cases and peers found). Release status not confirmed by the holder | Not attempted |
| 20181060 | `DSWP18_20180516_193406_652_ds48kHz` | As above | Not attempted |
| 20181071 | `DSWP18_20180516_194325_671_ds48kHz` | As above | Not attempted |

The WHOI site still redirected to a maintenance page on 2026-12-20. That alone does not show that a recording is unreleased. The table therefore rests on the checked copies of the public cuts. The Wayback Machine holds one cut from these tapes (90039006, a decoy tape). The Hugging Face mirror `ivangtorre/watkins-marine-mammal-full-cuts` holds none from 1990. The three 2018 hits are absent from the `orrp/DSWP` snippets by click pattern: 0 of 23 cases and peers were found. Ordinary codas from the target days were found at the background rate, 6/96 and 2/51, against 36/599 for 1990 codas that cannot be in the set.

*Dated note, 25 December 2026* ([#3257](https://github.com/DenisSergeevitch/whales2human/pull/3257)): the mirror does hold 1990 cuts, 55 of them on the six tapes searched here. See the [correction in S63W](../../SOURCES.md#s63w-watkins-database), from the [caller-located papers screen](../../experiments/caller-located-papers.md#post-hoc-after-the-second-review-25-december-2026). The table above used the archive.org copy and does not change.

**All matched cases.** Of the 19 matched cases, 4 are on tapes with public cuts: hits 19900339 and 19900686, and non-hits 19900296 (90007) and 19900153 (90033). **None was located: 0 of 4, so 0 of 7 hits and 0 of 19 matched cases.** The other 15 are on recordings with no cut in the public copies checked: tapes 81031, 81032, 84015 and 90040, the `DSWP18_` and `ST_` files, and the 2020 survey files. Of the 41 peers, 31 have no cut in the copies checked. Eight of the other ten had no fit, 19900036 fit twice (ambiguous) and 19900041 fit once. That last fit is unreliable, because 29 % of impossible 5-click decoys were also located on tape 90008. None of the 5 unmatched sharp cases has a cut in the copies checked.

**Why the cuts did not align (decoy check).** S28V codas from 1981, 1984 and 2019–2020 cannot be on 1990 tapes. Searched with the same rule, impossible 5-click decoys were located on 3.7–32 % of searches per tape. Each tape's own 5-click codas were located at similar rates, at most 1.7 times the decoy rate. On tape 90009, 10 of 47 own 5-click codas were located, against 899 of 4,389 impossible decoys (20 %). At 7 or more clicks the rule is selective, with at most 11 of 294 decoys located on any tape. Even so, none of the 8 own codas with 7–12 clicks on tape 90033 was located. With a per-file threshold instead of 10 s blocks, again 0 of 4 targets were located.

**Exploratory, after that outcome.** We scaled every annotated gap by one factor per tape. The factor was chosen on the tape's ordinary codas only, and cases and peers played no part in choosing it. The cuts then matched the annotation well:

| Tape | Scale | Ordinary own codas with a fit | 5-click decoys with a fit |
| --- | --- | --- | --- |
| 90007 | 1.070 | 73/78 | 8/400 |
| 90009 | 1.075 | 46/46 | 87/400 |
| 90033 | 1.095 | 57/77 | 65/400 |
| 90039 | 1.055 | 27/30 | 58/400 |

At scale 1 the same counts were 5/78 against 25/400, 12/46 against 99/400, 15/77 against 59/400 and 6/30 against 55/400. The public cuts therefore probably hold most of these tapes' annotated codas, on a time base about 5–10 % longer than the annotation's. At those scales the hit 19900339 and the non-hits 19900296 and 19900153 fit once each. The hit 19900686 still had no fit. This is not the frozen rule, so no clip was cut from it. Even if it were adopted, at most 1 of 7 hits would be located, well below the frozen guard of 5. The count would be descriptive only. Tapes 90008 and 90011 gave a weaker separation (47/81 against 140/400 and 73/82 against 254/400).

**Sensitivity: 90039 sample rate (after @vezmenov).** *Exploratory, added after the freeze and after the outcome above. The frozen score is unchanged.* [@vezmenov found](https://github.com/DenisSergeevitch/whales2human/pull/63#issuecomment-7901122632) that the FLAC header of cut 90039002 says 43,900 Hz, while 90039003/4/5 say 40,000 Hz. All four have 3,306,175 frames, the archive's `raw-source.csv` lists 40 kHz, and each channel equals the multiplexed 90039001 sample for sample. The true common rate is therefore 40 kHz; the other 43 cuts already read 40,000 Hz. We re-ran the locate script with that cut read at 40 kHz (`--force-rate 90039002=40000`) and with it left out (`--omit 90039002`). On 90039, own codas located stay at **6/33** in both. Impossible 5-click decoys located go from 599 to **604** (40 kHz) and **602** (omitted) of 4,389 searches, and 4-click decoys from 147 to 147 and 150 of 485. The three 90039 peers still have no fit. The exploratory scale for 90039 stays 1.055 with 27/30 ordinary codas against 58/400 decoys. With one threshold per file (`--whole-file`), 90039's own codas go from 11/33 located (15 ambiguous) to 8/33 (12) at 40 kHz and 5/33 (0) with the cut omitted. The decoys go from 1,655 to 1,638 and 460 of 4,389, and two 90039 peers go from ambiguous to no fit. **None of the 19 matched cases is on 90039, so the targets stay at 0/4 on tapes with public cuts, 0/7 hits and 0/19 matched cases in every variant.** The mislabelled rate does not explain the per-tape time-scale differences.

**Sensitivity: S07 clip classes (after @egbred, #1011).** *Exploratory, added after the freeze and after the outcome above. The frozen positive control, 144/1,200, is unchanged.* [@egbred pointed out](https://github.com/DenisSergeevitch/whales2human/pull/63#issuecomment-7922474161) that the [S07 clip-crop audit](https://github.com/DenisSergeevitch/whales2human/pull/1011) ([`experiments/s07-join-audit/`](../../experiments/s07-join-audit/README.md)) found the joined DominicaCodas coda in 328/348 readable 44.1 kHz mono clips and 181/199 120 kHz clips, but in only 1/695 48 kHz clips (2008–2010) and 0/21 44.1 kHz stereo clips. A pooled control that includes rows whose clip does not hold them therefore understates how often the search finds a coda in correctly cut audio. We grouped the same 1,200 control codas by the block of the clip each row is joined to in #1011's per-clip classes (`classes.csv` from its replay, SHA-256 `ac5e3f10…`). No new search was run. Rows joined to a 44.1 kHz mono or 120 kHz clip were found in **43/69** (62 %, Wilson 95 % 50–73 %): **24/49** at 44.1 kHz mono (8 dates in January–March 2005, 22 rows from 23 January) and **19/20** at 120 kHz (one date, 2 March 2015). The other 1,131 rows were found in 101 (8.9 %): 9/92 joined to 48 kHz clips, 0/2 to 44.1 kHz stereo, 1/2 to 96 kHz and 91/1,035 with no S07 clip. 1990 codas that cannot be in the set were found in 36/599 (6.0 %). A coda counts as found if its pattern appears in any snippet, not only its joined clip, so some of these finds may be chance matches. The search's detector and 1.5 ms tolerance differ from #1011's, which probably explains why 44.1 kHz mono reaches 49 % here against 94 % there (inferred). The 69 rows are not independent trials, because clips share audio and most rows come from two dates. **The 0/23 for the 2018 cases and peers is unchanged, and it now sits below a control of 43/69 rather than 144/1,200. The Watkins counts (0/7 hits, 0/19 matched cases) do not use S07 and are unchanged.**

**Data request.** On 2026-12-20 the owner asked the holders for the audio and per-click times behind the S28V annotation. No data have been received yet. Please coordinate on [#63](https://github.com/DenisSergeevitch/whales2human/pull/63) rather than sending duplicate requests.

| Still needed | Why | Holder |
| --- | --- | --- |
| ~~Tapes 81032 and 90040 (hits), and 81031, 84015, 90036 for the full design~~ | Obtained on 2026-12-23 as museum masters ([above](#on-the-museums-master-tapes), [S1818M](../../SOURCES.md#s1818m-watkins-master-tapes)) | — |
| The start or click times of the S28V codas on the Watkins tapes, or the time base behind them | Neither the public cuts nor the whole-tape masters let the frozen rule locate the targets by pattern alone | S28V authors |
| The three `DSWP18_` files of the hits, the `ST_` and 2019–2020 files for the full design | Not identified in the public snippets checked | Dominica Sperm Whale Project; the 2019–2020 surveys are the S28V authors' own |

A verdict needs at least **5 of the 7 hits** located. The request is for local analysis only. Clips would stay outside the repository, and only per-case verdicts and aggregate counts would be published, with credit.

## The test that runs when the audio arrives

All of this was fixed before any audio was heard. See the [plan](../../experiments/w04-blind-recount-plan.md), commit `b48a188`.

**Inputs.** The 19 matched cases, their peers and the 7 hits come from `experiments/w04-transfer-cases.csv`, as last changed in commit `421478dcbdbd654063467a243d5aa24dbabfb4f0` on [#28](https://github.com/DenisSergeevitch/whales2human/pull/28) (merged), SHA-256 `71aa89c761d3f69995dafb7bbffcacdb37212b0186289ee23790bb9ee556ac60`. The codas and their intervals come from the [S28V](../../SOURCES.md#s28v-caribbean-repertoires) workbook, and the audio checked is listed in the table above ([commands](../../experiments/README.md#w04-blind-recount)).

1. Locate each coda by its annotated interval pattern (2 ms tolerance, 3 ms for 1981–1990 tapes), or by the supplied click times. Cut a 6.00 s window starting 1.50 s before the first click. Give every clip a random ID, mix the 19 targets with decoys (5 unmatched sharp cases, 41 peers, ordinary long and short codas from the same recordings) and seal the key.
2. Two counting agents who know only a neutral protocol count the clicks of the anchored coda using rhythm, amplitude, spectrum and inter-pulse interval (Gero et al. 2016 caller rule). They flag echoes and other callers, then file each clip as CLEAN, SPLIT, ECHO, AMBIGUOUS or NO CODA. A clip they disagree on is AMBIGUOUS.
3. Unblind. Each hit is CONFIRMED, NOT CONFIRMED, AMBIGUOUS or NOT LOCATED. Count O_c (confirmed among the 19) and O_a (plus ambiguous). Judge both with #28's frozen rule against E = 0.333 and against E′ from the blind-counted peers.
4. **Decision for #28.** Its support **stands** if O_c holds and fewer than 3 of the 7 hits fail confirmation. It is **qualified** if O_c holds but 3 or more hits fail. It is **withdrawn to inconclusive** if only O_a holds, and **reversed** if O_a fails. Guards: at least 5 of 7 hits located, counter agreement with the annotation on at least 80 % of ordinary short codas, a split base rate from ordinary long codas, and the results reported without the dominant date groups.

A time-base correction for the public Watkins cuts would be an amendment. It would be frozen before any clip is cut, with the factor chosen on ordinary codas only as above. It cannot lift the located hits to 5 of 7.

**What would change our minds?** If three or more hits turn out to be split, echo-inflated or ambiguous, the annotation rival is partly supported and the transfer count shrinks. If the hits are confirmed at the rate of ordinary long codas, that rival is answered for these encounters. Either way this checks the annotation of existing encounters. It is not a replication on new ones.

[Plan](../../experiments/w04-blind-recount-plan.md) · [Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
