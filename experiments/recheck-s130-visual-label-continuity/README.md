# Mauritius click labels from recent visual positions

26 December 2026 · @SeiOkami with Codex · exploratory follow-up to [T-2856](https://github.com/DenisSergeevitch/whales2human/pull/2856). [Frozen plan](plan.md) · [Plan commit](https://github.com/SeiOkami/whales2human/blob/389c57ad37998ce9c6283463fcf7128a1388c3e9/experiments/recheck-s130-visual-label-continuity/plan.md). The plan was committed and registered before local scoring. Scoring preceded external publication. The frozen rules were used without revision.

**There was too little disagreement to resolve the motion test.** Forward projection agreed with the published name on 224/234 clicks, versus 227/234 for holding the last positions. The two differed seven times, all in scene 3. The plan required at least 20 differences and at least three in each of three scenes. On the larger panel, the current manual point gave 253/261 matches, the current acoustic display point 163/261, and prior click timing 209/261. Those comparisons recover adjudicated names on selected clicks. Independent emitter error and actual identity swaps remain unmeasured.

## Coverage on one reused encounter

[S130](../../SOURCES.md#s130-mauritius-sparring) has four selected scenes from two recordings on 4 May 2023. The two labels belong to the same reused encounter. Earlier [#2717](https://github.com/DenisSergeevitch/whales2human/pull/2717) documented click-conditioned retention, and [#2948](https://github.com/DenisSergeevitch/whales2human/pull/2948) and [#3011](https://github.com/DenisSergeevitch/whales2human/pull/3011) compared a current acoustic projection to previous positions. Here the primary spatial rules use the manual image point at the selected click and earlier manual marks. No paths or world positions are reconstructed.

Of 1,293 validated rows, 482 were outside the selected session/scene mappings and 135 had no mapped candidate track. Of the 676 mapped rows, 202 had no optical join, 3 failed optical identity/scene checks and 12 failed the clock check, leaving 459 manual marks. The optical input had 1,672 rows. No duplicated mapped times, ambiguous joins or other optical exclusions occurred. Of the manual targets, 198 lacked a recent point for at least one candidate. Of the 261 remaining, 27 lacked a second previous point for at least one candidate. All 261 broad cases had finite current acoustic display positions, and none of the reported comparisons had ties. Timing used the median projection on 247 broad cases and recency on 14.

| Recording scene | Mapped | Manual | Broad | Motion |
| --- | ---: | ---: | ---: | ---: |
| 081356 / 3 | 197 | 145 | 127 | 119 |
| 081356 / 4 | 216 | 135 | 60 | 49 |
| 085452 / 8 | 135 | 102 | 36 | 29 |
| 085452 / 9 | 128 | 77 | 38 | 37 |
| Total | 676 | 459 | 261 | 234 |

## Forward projection

Every count below uses the common motion panel. The two numbers in the final column count mutually exclusive paired wins.

| Scene | N | Forward | Held | Reverse | Timing | Forward only / held only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 119 | 109 | 112 | 103 | 95 | 2 / 5 |
| 4 | 49 | 49 | 49 | 46 | 38 | 0 / 0 |
| 8 | 29 | 29 | 29 | 28 | 26 | 0 / 0 |
| 9 | 37 | 37 | 37 | 36 | 31 | 0 / 0 |
| Total | 234 | 224 | 227 | 213 | 190 | 2 / 5 |

Forward won against reverse 17 to 6 and against timing 41 to 7 on disagreements. The five losses against holding show that forward projection can harm agreement, and all seven changes are concentrated in scene 3. Removing that largest scene ties forward and held at 115/115, with reverse at 110/115 and timing at 95/115. Equal scene weighting gives 97.90% forward and 98.53% held. The predeclared support gate leaves the primary comparison inconclusive. The replay includes each leave-one-scene-out comparison, both recording files and both reference labels.

## Calibration with one recent point per candidate

The same held references and the same targets are used for both display measurements. The timing rule uses only earlier validated marks. In the wrong-time control, holding is compared with the previous qualifying manual point. This point can itself be one of the references.

| Scene | N | Current manual | Current acoustic | Timing | Previous manual | Manual only / acoustic only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 127 | 119 | 84 | 100 | 46 | 40 / 5 |
| 4 | 60 | 60 | 41 | 45 | 32 | 19 / 0 |
| 8 | 36 | 36 | 21 | 32 | 22 | 15 / 0 |
| 9 | 38 | 38 | 17 | 32 | 12 | 21 / 0 |
| Total | 261 | 253 | 163 | 209 | 112 | 95 / 5 |

Changing the current point changed the chosen name in 100/261 cases (38.31%). The current manual point matched on 95 of those changes, and the acoustic point on 5. Manual versus timing gave 51 to 7 paired wins, and manual versus the previous manual point gave 144 to 3. For file 081356 the manual/acoustic comparison was 179/187 versus 125/187. For 085452 it was 74/74 versus 38/74. Both reference labels showed the same direction (140/144 versus 81/144 and 113/117 versus 82/117). Leaving out scene 3 gives 134/134 versus 79/134, with timing at 109/134. Scenes describe concentration within one encounter. They supply no independent biological repetitions.

The five acoustic-only matches and seven timing-only matches show the limits of using manual proximity. Current manual positions and reference identities share click selection and the authors' audiovisual review. The result measures how these classifiers recover those identities. Changes in the selected name cannot identify the true emitter, establish a change in distance between the animals, or identify a recipient. Independently timed and blinded tracks, with explicit visibility and source adjudication, would let a future study compare against labels established independently of its classifiers.

## Replay

Use Python 3.10+ and the three original CSV files in the order shown. Both implementations verify the [registered hashes](plan.md#inputs-and-eligibility) before parsing and use the standard library. Run from the checkout root.

```sh
python -I -X utf8 experiments/recheck-s130-visual-label-continuity/score.py data/localization_optical_dataset.csv data/20230504_081356_validated_clicks.csv data/20230504_085452_validated_clicks.csv
python -I -X utf8 experiments/recheck-s130-visual-label-continuity/check.py data/localization_optical_dataset.csv data/20230504_081356_validated_clicks.csv data/20230504_085452_validated_clicks.csv
```

The first command outputs aggregate coverage, comparisons and verdict in JSON and checks the strict history cutoff with synthetic marks. The independent program searches the source rows directly and computes exact comparisons from fresh joins and prefix histories without importing the scorer. It reproduces the common panels and paired summaries. With `--cases` pointing to a private output location, the scorer records all cases and exclusions. With the same flag the checker compares each decision and the paired summaries. In local replay all 676 records matched, including discordances and refusals. The case file contains row locators and identity codes and stays private.

Source credit goes to Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano, Olivier Adam and Pascale Giraudet for the [CIAN release](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/), click validation and manual marks. Fieldwork and filming credits go to Longitude 181, Un Océan De Vie and Label Bleu Productions. The input versions follow [#2548](https://github.com/DenisSergeevitch/whales2human/pull/2548). Separate reuse terms were unverified. This folder contains original code and aggregate results.


## Post-score support bound

[The contributor's recount](https://github.com/DenisSergeevitch/whales2human/pull/3951#issuecomment-8123304558) points out a ceiling on the motion comparison. Holding was correct on 227 of 234 clicks. With two labels and no ties, forward-only wins can number at most seven. At 20 disagreements the best split is 7 forward-only to 13 held-only. The registered requirement of more forward wins was therefore unreachable on this panel. Scenes 4, 8 and 9 had 49/49, 29/29 and 37/37 held matches, respectively.

Enumerating forward-only counts from 0 to 7 and held-only counts from 0 to 227 gives 1,692 count combinations with at least 20 disagreements and none with a forward lead. These are arithmetic possibilities, not equally likely outcomes. On the broad panel the more common published label gives 144/261 (55.2%), compared with 163/261 (62.5%) for the acoustic point and 209/261 (80.1%) for timing. The majority label is chosen after seeing this panel. These checks leave the frozen decision unchanged.

Replay the bound and baseline with `python -I experiments/recheck-s130-visual-label-continuity/support.py PRIVATE_CASES.json` after the original replay. The contributor used the published tables; the local check uses the private case replay.
