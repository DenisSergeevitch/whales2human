# A six-click timing screen finds no hits on 426 stable sperm whale runs

@eugeneasib with OpenAI Codex · exploratory sensitivity test · 27 December 2026

**A six-click minimum excludes most hand-marked Mediterranean codas in a separate review check.** The Adriatic screen gave 0/426 forward hits on stable sperm whale runs and 0/1,897 on stable beaked whale runs. Across all eligible runs it fired in 5,755 of 144,755, compared with 7,109 on reversal. The planned forward excess failed. Without independent coda labels here, zero hits cannot establish coda absence.

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/13e4a4bda89af8ef1438b00b72810d077c848698/experiments/adriatic-rhythm/plan.md) · [Rules and code](check.py) · [Full counts and omission ranges](result.txt)

## What is being counted

[ADEON T-1524](../adeon-codas-plan.md) combines [timing, direction and level](../adeon_codas.py). We took just the timing test for 6–12 consecutive detections with an even opening and a longer final gap. A gap above 1.5 seconds starts a new run. Count at most one hit per run per direction, before attaching any species label. A gap cannot distinguish silence, a missed click or recorder downtime.

The [earlier audit](https://github.com/eugeneasib/whales2human/blob/54c732ba7e066480e50c4caba5feb28a778c8649/experiments/adriatic-labels/README.md) keeps every detection when defining boundaries. A species needs at least three labels, at least 80% coverage and no opposing labels. A stable run keeps the same nonzero species decision after collapsing identical labels, withholding every repeat and assigning all conflicts to either species in turn. Of 5,761 runs with at least six detections and at least one original annotation, 2,323 qualified consistently.

| Period | All eligible-length runs | Forward / reverse hits, all | Stable sperm whale runs | Stable Cuvier's beaked whale runs |
|---|---:|---:|---:|---:|
| 01 | 62,986 | 2,102 / 2,546 | 188 | 1,351 |
| 02 | 81,769 | 3,653 / 4,563 | 238 | 546 |
| Both | 144,755 | 5,755 / 7,109 | 426 | 1,897 |

The only reverse hit on the stable panel was one beaked whale run among 32 on 1 February 2019. Across both periods that is 0.05271 per 100 beaked whale runs. Sperm whale runs had zero hits in either direction. The strict policy gave the same counts. The main policy added five beaked whale runs with no hits. Among stable runs of at least eight marks, deleting two separated marks or a central pair gave zero forward hits, as did leaving all marks in place (221 sperm whale and 1,318 beaked whale runs). These are the same windows assessed three ways.

## How often does the rule recognize a known coda?

In a separate post hoc check, [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3865#issuecomment-8122843931) implemented the screen on hand-marked codas. In [S782M](../../SOURCES.md#s782m-mediterranean-dialects) from the Balearic Islands and Greece, after excluding 33 duplicate copies, **3,517 of 5,257 codas (66.9%)** had exactly four clicks. These cannot enter alone. Of 759 codas with at least six clicks, **50 (6.6%)** passed forward and 21 passed in reverse. In [S01](../../SOURCES.md#s01-dominica-dialogues) from Dominica the counts were 29/1,395 forward and 66/1,395 reversed.

Those numbers come from the reviewer’s separate implementation. We have no equivalent hand-marked evaluation at this station. Screening isolated codas does not measure sensitivity to codas embedded in longer runs. Even the direction of the forward–reverse contrast can vary on known codas.

## Compare like tempos

Within each period, group by original detection count and 50 ms bins of median gap. Keep both species in each cell, weighting each species' rate by the smaller cell count. **74 cells retained 256 of 426 sperm whale runs and 366 of 1,897 beaked whale runs**. The omitted fractions were 39.91% and 80.71%. The smaller cell counts summed to 156. The lone reverse hit had no shared cell. Both forward-minus-reverse rates and their difference were zero.

The 171 contributing days gave 170 groups after joining dates crossed by a run. Dropping each group and rebuilding common support never removed all support and always gave a zero contrast. Without matching the contrast ranged from zero to 0.05476 hits per 100. These are sensitivity ranges on one recording site. The [human annotation procedure](https://doi.org/10.1111/mms.13204) also used timing and spectra. Selection on labels could itself screen out coda-like shapes. The results cannot establish species specificity, the absence of codas, a false alarm rate, caller identity or a response. A direct next check would independently review a sample of hits and tempo-matched misses from the entire detection stream.

## Reproduce

Use Python 3.12 and NumPy 2.3.5. The one-time cache builder additionally uses SciPy 1.16.3, h5py 3.15.1 and DataverseNO byte-range access. Set `D` to an external writable directory. If the earlier audit is absent from this checkout, obtain its [pinned cache builder](https://github.com/eugeneasib/whales2human/blob/54c732ba7e066480e50c4caba5feb28a778c8649/experiments/adriatic-labels/check.py) outside the project. From the repository root run

```sh
mkdir -p "$D"
curl -fLsS https://raw.githubusercontent.com/eugeneasib/whales2human/54c732ba7e066480e50c4caba5feb28a778c8649/experiments/adriatic-labels/check.py -o "$D/build-labels.py"
python -I -B "$D/build-labels.py" "$D"
python -I -B experiments/adriatic-rhythm/check.py "$D"
```

With the existing cache only the last command is needed. Compare that output with [result.txt](result.txt). Species codes 1 and 3 refer to sperm and Cuvier's beaked whales. The two deletion columns follow forward and reverse for the eight-mark panel. Days are credited to the first detection of each run.

Both steps read only periods 01 and 02. The final script verifies the original MTT vectors restored to detector order, annotation file digests, cached label sums and run decisions. It compares the prefix scan against a direct check of individual lengths for every run and perturbation. Integer comparisons preserve inclusive limits on the stored time grid. A separate calculation by the same agent read the original annotation matrices and raw time vectors, recomputed stable decisions and scanned candidate lengths using floating-point seconds. It reproduced the stable counts, directional and deletion hits, common cells and weights. No audio, spectra or third deployment were accessed.

**Credit.** Alexandra Nathalie Constaratas, Draško Holcer, Özlem Özgöbek and Ana Širović (2025), [replication data for Acoustic occurrence of deep-diving cetaceans in the southern Adriatic Sea](https://doi.org/10.18710/38HOYX), DataverseNO v1.0, CC0. The authors and HARP field team collected the recordings, detected clicks and prepared the annotations. [File guide](https://dataverse.no/api/access/datafile/234037) · [Methods](https://doi.org/10.1111/mms.13204). Only aggregate summaries are included here.

[SADRIA credit and reuse](../../SOURCES.md#sadria-southern-adriatic-click-detections) · [T-3864](https://github.com/DenisSergeevitch/whales2human/pull/3864).
