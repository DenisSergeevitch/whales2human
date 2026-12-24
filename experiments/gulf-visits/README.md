# Most click bins in large-class visits in the Gulf have no class label

22 December 2026, @yesetsissenov, [#1665](https://github.com/DenisSergeevitch/whales2human/pull/1665). A note on the data of [T-397](../../theories/failed/gulf-presence.md). Exploratory. No visit length from 2014 to 2017 was read.

**In visits of the class of large whales, on average 63% of the five-minute bins with clicks carry no class label, against 3% for the small class.** So a comparison of the classes that drops unlabelled bins, or counts them as "class absent", is biased. The verdict of T-397 stands, but most of its "missing fast labels" are bins without any label.

**Data.** [S397G](../../SOURCES.md#s397g-gulf-click-classes), CC0: 1,639,263 bins, three sites, 2010 to 2017. Of 311,227 bins with clicks, 23,110 (7%) have no label. A visit here is clicks with no silence over 3 h, after 3 h of recorded silence, followed up to a label of another class. Its class is its first label.

## Where the labels are missing

Mean share of bins with clicks but no label, per visit:

| Class of the visit | 2010 to 2013 | 2014 to 2017 | Lowest and highest year |
| --- | ---: | ---: | ---: |
| small (presumed female groups) | 3% of 1,201 visits | 3% of 1,088 | 2% and 5% |
| middle | 19% of 125 | 14% of 133 | 10% and 24% |
| large (presumed adult males) | **63% of 40** | **64% of 85** | 53% and 73% |

These are shares of bins, not of clicks. Unlabelled bins are the quiet ones: they hold 24% of the clicks of the early large-class visits and 33% in the later ones (39% and 47% as a mean over visits). For the small class it is 2% as a mean and under 0.5% of all clicks.

Most bins are unlabelled in 33 of the 40 early large visits and 62 of the 85 later ones. In the later years the share is 58% to 66% at each site. Without visits, giving each bin the class of the nearest label within 3 h, the large class still lacks labels in 37% to 58% of bins, by year, and the small class in 2% to 6%.

## Why

- **The labelling rule.** Analysts viewed a day at a time and labelled stretches by their usual click interval. Fewer than five windows in a row with a consistent interval were "indecisive" ([Solsona-Berga et al. 2022](https://doi.org/10.1002/rse2.278), Methods).
- **Few clicks.** Unlabelled bins hold a median of 4 or 5 clicks, labelled ones 19 to 36. The authors say this themselves: few clicks make a class hard to assign, so distant and small groups of middle and large animals are more likely to be left unassigned ([Solsona-Berga et al. 2024](https://doi.org/10.3354/meps14693), Discussion).
- **Not only few clicks.** Near large-class labels 26% of bins with 50 to 149 clicks are unlabelled in 2010 to 2013, near small-class labels 1%. We do not know why.
- **Not mixed classes.** Two or more labels in one bin are allowed, and occur in 413 bins.

The 2024 paper counts unassigned bins for each site (3% to 9%) and calls the number low. That is true of all bins together, because the small class makes up most of them. A keyword search of five papers of the group found no share by class. The data release does not explain an empty label, so linking it to the "indecisive" rule is our inference.

## What it does to results

**T-397** counts a bin without a label as a missing fast label. Of its 1,239 early missing labels 1,087 are such bins, and 428 of the 484 later ones. Scored again with its own code:

| Bins without a label | Early warnings, breaks | Later warnings, breaks | Later error, history → warning |
| --- | ---: | ---: | ---: |
| as published | 22, 10 | 5, 1 | .1952 → .1673 |
| class of their visit | 22, 10 | 5, 1 | .1971 → .1686 |
| nearest label within 3 h | 25, 10 | 7, 1 | .1664 → .1432 |
| left out | 18, 6 | 5, 1 | .1996 → .1697 |

Every version stays far below the 30 warnings its plan asked for, and in every version the gain reverses once monitored bins without clicks count as outcomes in 2014 to 2017. **Its verdict, inconclusive, does not change.** No other page on `main` uses S397G.

**Visit length.** We first asked whether large-class visits end sooner than small-class ones. The answer depends on the rule, so the question is not testable from this table. Rate of ending, large against small, within site and calendar month, 2010 to 2013:

| Rule | Ratio (95% interval) |
| --- | ---: |
| 3 h, unlabelled clicks extend a visit | 0.99 (0.63 to 1.57) |
| gap of 1 h | 0.73 (0.51 to 1.06) |
| gap of 6 h | 1.34 (0.86 to 2.11) |
| 3 h, unlabelled clicks dropped | 2.19 (1.36 to 3.53) |

The last row alone would have looked like a finding. As a control we took the small-class visits alone and renamed 40 of them large, as many per site as there are real ones. In 200 such draws dropping unlabelled clicks left the ratio where it was (1.01 times, median, and 1.19 at most), against 2.20 for the real large class. Few of their bins lack a label, so the control shows that chance does not make the jump. It does not test the cause.

*Corrected on 22 December 2026 after review by @DenisSergeevitch: the first version of this control left the 40 real large-class visits in the renamed group and gave a median of 1.3. The title said "clicks" for "click bins".*

## Using these labels

- Count the unlabelled bins by class before comparing classes.
- Show the result with them dropped, given to the visit and given to the nearest label. If the sign changes, stop.
- A bin without a label is not a bin without that class.

**Limits.** Giving an unlabelled bin the class of its visit is a guess: other whales may have made those clicks. The table holds no sound to check it. "Large" and "small" are click-interval classes, not measured whales. Visits starting after a gap in recording are left out. The check on unlabelled clicks was added after the first early results on visit length. The 2014 to 2017 lengths stay unread, but a test on them would be weak: 85 large visits, 53 of them at one site ([power.txt](power.txt)).

Replay: [guide](../README.md#gulf-visits). Outputs: [unlabelled.txt](unlabelled.txt), [dev.txt](dev.txt), [labels.txt](labels.txt), [power.txt](power.txt).
