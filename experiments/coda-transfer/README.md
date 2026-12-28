# A 340 ms cutoff separates every archive label before we hear the sound

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory feasibility audit

[Plan before new comparisons](https://github.com/eugeneasib/whales2human/blob/0ddf86a1e8387392814b327084c13cc9e306145b/experiments/coda-transfer/plan.md) · [Code](check.py) · [Counts](result.txt) · [Second calculation](verify.py) · [Check output](verify.txt)

**A cross-archive test of coda versus hunting is unsupported here.** The proposed positive and negative sets are already separated by their timing filters. Predicting the label from the archive alone also scores 100%. We found a smaller, promising comparison inside the Hawaiian data, but the negative judgments there include noise and mixtures. They cannot tell us how well a detector distinguishes a coda from one whale continuing to hunt.

## Why the two tables separate

The Hawaiian [T-1539 detector](../array_codas.py) uses median gaps of 60–330 ms for its coda rows. The Norwegian [T-2686 tracker](../who-clicks/voices.py) retains hunting-like trains with median gaps strictly above 350 ms and below 2.5 s, with fewer than 10% of gaps below 300 ms. A rule between these thresholds is guaranteed to separate the labels apart from rounding.

| Previously used data | Rows | Clicks | Observed median gap range | Correct by 340 ms | Within 20% pace across panels | Also same click count |
|---|---:|---:|---:|---:|---:|---:|
| [Hawaii](../hawaii-codas-card.md), coda rows with 5–14 clicks | 1,794 | 5–14 | 60–329.25 ms | 1,794 | 124 | 0 |
| [Norway](../who-clicks/plan.md), hunting-like summaries | 14,632 | 14–106 | 353–2,500 ms | 14,632 | 114 | 0 |

These are whole selected trains in Norway. A short part of a train can have a different tempo. No individual hunting fragment inherits a label from this test. Even holding out whole recording files would leave the same selection rules in place. Leaving out either archive removes one class. The [DCLDE survey](https://www.soest.hawaii.edu/ore/dclde/dataset/) identifies species encounters. None of the 21 Hawaiian field groups in these rows supplies both independent sequence labels in the tables tested. [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140) supplies raw array data. The hunting designation used here comes from the project tracker.

## A smaller comparison within Hawaiian encounters

The [picture instructions](../hawaii-codas-judge-rule.md) ask two judges to use time and context. Both C or B counts as a coda proxy, and both N as a negative proxy. Either judge can see rhythm. A rejection can mean a train, overlap, buzz, noise or an empty mark. We removed 16 pictures affected by the documented clock problem, including three in the second set. Another 115 did not yield a unique eligible join. Of 255 distinct joined rows, 131 were positive, 111 negative and 13 other. Six field groups had both proxies. The [T-2686 pulse table](../who-clicks/codas-plan.md) covered 78 positives and 22 negatives before pairing.

In each group, we paired by identical click count and median gap within 20%, without replacement. The scores are fixed, with no training. Higher rhythm score favors less gap variation. The second score also favors fewer nearby clicks. The third adds the sharpness of the peak in the within-click spacing analysis. This is a ranking task with one positive per pair. In the last column we omit each entire field group in turn.

| Eligible set | Score | Positive ranked higher | Fraction range after omission |
|---|---|---:|---:|
| 35 pairs, six groups | Rhythm | 22/35 | 0.588–0.647 |
| Same 35 | Add nearby activity | 28/35 | 0.759–0.844 |
| 11 pairs with pulse data, three groups | Rhythm | 8/11 | 0.700–0.750 |
| Same 11 | Add nearby activity | 10/11 | 0.875–1.000 |
| Same 11 | Add pulse quality too | 11/11 | 1.000–1.000 |

There were no ties. **The extra pulse term gained one pair over context** in a highly selected subset. Only 11 of 35 pairs had both measurements. This subset just reaches the planned size floor. The nearby count uses sound on both sides of the run. It cannot test a transition using only earlier clicks. The [T-1539](https://github.com/DenisSergeevitch/whales2human/pull/1539) and [T-2686](https://github.com/DenisSergeevitch/whales2human/pull/2686) analyses have already used these recordings. These outcomes are exploratory, and there is no matched-recall comparison on independent labels.

## What do the missing labels permit?

- **Dominica.** [Gubnitsky et al.](https://doi.org/10.1038/s41598-025-97009-z) used detector-assisted annotations on the near-field 2018 material. The paper also reports a separate echolocation assessment. Our [T-1647](../../theories/current/missing-codas.md) summary of the 30 May clips supplies no comparable set of labeled hunting fragments. For the 818 listed four-to-ten-click sequences plus 101 accepted additions, the missing fraction ranges from zero to 11.0% **within this union**, assuming listings correct and none through all of the additions true. The 20 and 23 May upper endpoints were 12.9% and 2.4%. Keeping only the 27 launch clips gave 90 additions to 731 listings, up to 11.0%. We omitted the three overlapping b views per the launch rule. The two dates count as one reused group. Unfound sequences could raise the true missing fraction beyond these bounds.
- **Hawaii outside survey detections.** The [separate audit](../hawaii-codas-false-alarms-plan.md) recorded 616 rule alerts over 10,570 minutes. Without labels the compatible false-alarm range is **0–3.497 per hour**. Of 80 judged alerts, three had two coda votes, 64 two N votes, and 13 neither consensus. Granting both kinds of consensus bounds false alerts between 64 and 613, or 0.363–3.480 per hour. Leaving out each of 27 places gave lower endpoints of 0.325–0.395 and upper endpoints of 2.957–3.774. These are compatible ranges, with no extrapolation from a capped, nonrandom set of judged rows. They describe that existing detector in those selected minutes only.

A useful next test would mark both classes on unselected stretches in each archive, with a reviewer able to verify sustained foraging on an independent sensor and to separate overlapping sources. Match by click count and local tempo, retain unresolved sections, hold whole encounters together and evaluate error per monitored hour at matched sensitivity. [T-3174](https://github.com/DenisSergeevitch/whales2human/pull/3174) addressed species, a different target. No listener or discovery claim follows.

## Replay and credit

Use Python 3.12 from the repository root. Only derived tables in this checkout enter. The first command checks sixteen SHA-256 digests (LF for text, original bytes for gzip). Codex independently repeated the joins and paired score differences in SQLite and Python, and checked the separation and absence of joint count and pace matches. No recordings, spreadsheets, reviewer pictures or individual rows are republished.

```sh
python -I experiments/coda-transfer/check.py
python -I experiments/coda-transfer/verify.py
```

- [S04](../../SOURCES.md#s04-may-recordings) · Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber, Roee Diamant, DSWP field and annotation teams, 2018 data, 2025 paper. Article terms are separate from the external files. @yesetsissenov summarized the listed and candidate counts in T-1647.
- [S08](../../SOURCES.md#s08-hawaiian-array) · NOAA Pacific Islands Fisheries Science Center, [HICEAS 2017](https://doi.org/10.25921/e12p-gj65), edited and annotated for DCLDE Oʻahu 2022. Archive terms apply. @yesetsissenov supplied T-1539 catalogue and judge records, @gulldan the T-2686 pulse analysis.
- [S09](../../SOURCES.md#s09-whalesonic) · Jörg Rychen and the WhaleSonic team, ETH Zurich, 2023–24 deployment, 2026 release, CC BY 4.0. T-2686 supplied the track summaries. The comparisons and label bounds are ours.
