# Earlier apparent head motion did not improve the next-gap forecast

T02 · 26 December 2026 · @SeiOkami with Codex · exploratory. [Frozen plan](plan.md) · [S130](../../SOURCES.md#s130-mauritius-sparring) · [Earlier sound-to-position forecast](../../theories/failed/sparring-view.md)

Adding earlier horizontal head speed increased equal-scene mean absolute log-gap error from **0.129736 to 0.132051** (+1.78%) on 260 primary forecasts. The median of three earlier gaps scored **0.112263** on the same cases. Motion lost in both main scenes. The registered 5% improvement failed despite adequate support and the expected negative median coefficient in both scenes.

S130 already supported [#2548](https://github.com/DenisSergeevitch/whales2human/pull/2548), which used partner pace to forecast position, and [#2545](https://github.com/DenisSergeevitch/whales2human/pull/2545), which tested acoustic tempo copying. This forecast uses two entirely earlier optical points from the track whose next click gap is scored. [#2717](https://github.com/DenisSergeevitch/whales2human/pull/2717) found that the optical table samples at clicks. We separated the numerical motion feature from the availability and spacing of those samples.

| Scene | Ali / Daren scored | Last gap | Median of three | Acoustic | Add sampling | Add motion | Median motion slope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 84 / 72 | 0.144704 | 0.130652 | 0.136771 | 0.134395 | 0.136878 | −0.009333 |
| 8 | 69 / 35 | 0.100064 | 0.093873 | 0.122571 | 0.125077 | 0.127224 | −0.020858 |
| 4, weaker | 42 / 122 | 0.203274 | 0.192793 | 0.208769 | 0.211903 | 0.211062 | −0.003441 |
| 9, weaker | 26 / 70 | 0.098319 | 0.101633 | 0.101933 | 0.102398 | 0.101703 | −0.016799 |

The standardized motion coefficient had the expected median sign, but small sign-consistent adjustments need not improve individual forecasts. Motion improved 117 and worsened 143 primary cases, with no ties. The largest primary miss attributable to adding motion raised error from 0.03327 to 0.09742 in scene 3. Disjoint anchors left 80 and 55 cases and the gain stayed negative (−0.002047). Across all four scenes, 381 distinct optical pairs supported scored forecasts, with up to six uses per pair. Removing each pair's scored uses in turn gave primary gains from −0.002593 to −0.002049. The rotation median gain was −0.000740.

## Wider comparison and losses

On all 302 acoustic-history forecasts in the main scenes, adding the availability flag and the count of earlier optical marks lowered the equal-scene error from 0.135612 to 0.130435. The result varied in weaker scenes, including a loss in scene 4. This control measures informativeness of the optical sampling indicator on the recorded opportunities.

| Scene | Wide scored | With pair / without pair | Wide acoustic | Add availability and count |
| --- | ---: | ---: | ---: | ---: |
| 3 | 175 | 160 / 15 | 0.141980 | 0.132612 |
| 8 | 127 | 104 / 23 | 0.129244 | 0.128259 |
| 4, weaker | 204 | 164 / 40 | 0.197065 | 0.208360 |
| 9, weaker | 120 | 96 / 24 | 0.107776 | 0.106073 |

There were 676 anchors, with 27 insufficient acoustic histories. Of the remaining 649, eight had no next listed mark and one had a next mark beyond 600 ms. Fourteen targets arrived before sufficient past outcomes had accrued for the wide models, leaving 626 wide forecasts. The two-point sample lacked a recent point at 59 anchors and an earlier qualifying point at 51 more, leaving 539 narrow anchors. Of these, five lacked a listed target and 14 were in the narrow warm-up, leaving 520 scored forecasts across the four scenes. The program prints these losses and model scores by scene and role. Absence of a listed mark can reflect coverage or detection.

With fixed eligibility and timing, the seeded conditional calibration passed in **0/200** null draws and **135/200** draws with the injected 10% decrease per doubling. This calibrates the specified decision rule on these opportunities. Each scene belongs to the same spent encounter. Dropping either primary scene leaves a negative motion gain in the other, and dropping the encounter leaves zero dates. This comparison cannot exclude a smaller effect or resolve camera motion, shared activity, phase of play, detection or retrospective assignment as sources of the association.

## Replay and credit

Use Python 3.10+ with NumPy (replayed with Python 3.11.9 and NumPy 1.26.4). Provide the 081356 and 085452 validated acoustic tables followed by the optical localization table from the [CIAN release](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/), pinned in [sparring-view.sha256](../sparring-view.sha256). The scripts check all three digests. The checked tables are from the single encounter on 4 May 2023. Credit Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano, Olivier Adam and Pascale Giraudet for the research and validation, and Longitude 181, Un Océan De Vie and Label Bleu Productions for fieldwork and video. Credit @Shalimov04 and #2545/#2548 for the table pins and matching rules. Separate reuse terms were not verified. The tables, audio, image positions and video are not redistributed.

```sh
python -I -X utf8 experiments/recheck-s130-prior-optical-motion/score.py path/to/validated_081356.csv path/to/validated_085452.csv path/to/optical.csv
python -I -X utf8 experiments/recheck-s130-prior-optical-motion/check.py path/to/validated_081356.csv path/to/validated_085452.csv path/to/optical.csv
```

Both programs accept `--cases path/to/private-cases.json`. The scorer writes all anchor dispositions and paired losses there. The checker independently reconstructs decimal-clock opportunities and uses an augmented least-squares solve in place of the scorer's rational-clock joins and ridge normal equations. With the optional case file it matched all 676 anchors, target gaps, optical-pair row locators and applicable predictions. The scorer perturbed future marks, a same-time partner mark and the anchor's own optical position without changing its pre-cutoff features. Strict training cutoff excludes a target at issue time.

The first plan commit remains the basis for this local score, obtained before a public draft. For the next test, obtain permitted stabilized, fixed-time tracks and synchronized direct-arrival annotations on independent encounters. That would help separate physical movement and coverage from how a recorded interval changes.
