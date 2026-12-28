# Cross-date accuracy stayed at or below the 41.67% guessing rate

**Ten matched queries remain from 409 timing-supported clips.** On these four dates, accuracy fell from 58.33% to 29.17% for intervals with pulse features. Using just the masked remainder, it fell from 70.83% to 41.67%. Uniform guessing averages 41.67%. These data cannot distinguish the two drops. The prediction that joint features lose more failed. Neither comparison identifies a change in a whale's voice.

27 December 2026 · @eugeneasib with OpenAI Codex · [protocol](https://github.com/eugeneasib/whales2human/blob/5048b7ed864f9964028b92f21c99ba196cb96046/experiments/date-roster/plan.md) · [code](check.py) · [support, scores and omissions](result.txt)

## How much of the roster crosses a date?

Start with the 409 A and F clips from the alternative T-1011 mapping that passed the [5 ms check](https://github.com/DenisSergeevitch/whales2human/pull/3896) and the [complete-window rule](https://github.com/DenisSergeevitch/whales2human/pull/3898). The alternative map contains no D row. The [published DCCE study](https://arxiv.org/pdf/2610.29101) used a different file mapping, roster, model and metric. Its reported F1 gap is motivation only.

A strict-peak search proposed multichannel offsets. Verifying at least 50 ms of identical nonconstant PCM connected 104 clip pairs. Collapse each connected component and any shared catalogue line, retaining one file per component. No component here joined different dates. The 315 components include 252 with a single usable positive identity and a type.

| Support required for a held-out query | Clips | Dates | Names |
|---|---:|---:|---:|
| Named representatives | 252 | 12 | 7 |
| Same name on another date | 171 | 11 | 6 |
| Also same type and count | 163 | 11 | 6 |
| Also same rate and channel count | 163 | 11 | 6 |
| Matched single-example rosters | 10 | 4 | 4 |

At least 81/252 queries cannot be named by a classifier restricted to identities from other dates, even before restricting type. This caps accuracy at 67.86% for that full roster. Of 26 eligible date, type, count and format cells with at least one repeated name and a cross-date example, only four contain competing names. Relaxing the format condition gives the same support counts. These are catalogue assignments and can still include errors.

## Separate the test date from training

For each eligible name choose a single test file. Train on a different file of each of those names either inside or outside the test date. Test files, name menu, type, click count and original format remain fixed within a comparison. Use training-scale nearest neighbours. Pulse features use the 4 ms core at 44.1 kHz and the background uses the remaining two pieces of a 40 ms window. The latter can still contain other peaks. Average over names, then cells, then dates.

| Features | Same date | Other date | Drop | Range of drops omitting a date |
|---|---:|---:|---:|---:|
| Intervals | 45.83% | 29.17% | 16.67 pp | −11.11 to 33.33 pp |
| Intervals and core | 58.33% | 29.17% | 29.17 pp | 16.67 to 38.89 pp |
| Background | 70.83% | 41.67% | 29.17 pp | 16.67 to 44.44 pp |
| Uniform guessing, expected | 41.67% | 41.67% | 0 pp | 0 to 0 pp |

Only 23 January, 2, 3 and 17 February 2005 contribute. Their menus contain three, two, three and two names. The mean of the four reciprocal menu sizes is 41.67%. Each query moves the average by 8.33 or 12.50 percentage points. Correct predictions fell from six to three out of ten for the joint features and from seven to four for background.

After [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3899#issuecomment-8122850049) we enumerated independent uniform guesses for each query. For a menu of n names take a binomial count with n trials and success probability 1/n, divide by n and average the four dates equally. The probability of reaching the same-date score or higher was 0.175 for joint features and 0.046 for background. Subtracting an independent second draw gives a probability of 0.114 of a drop of at least 29.17 points (unrounded 7/24) for either. This illustration ignores dependencies between queries and training files. It provides a reference scale only.
Dropping 2 February gives a larger background drop than joint drop. Dropping 17 February reverses that order. Dates can share training files across separate comparisons. Precision here is limited by four small menus. A new study needs overlapping known individuals and recording conditions across independent days.

## Replay

Prepare D with the T-3896 inputs and generated pair-audit.csv. Review [T-3898 feature code](https://github.com/eugeneasib/whales2human/blob/0643a0a08bac3bc79456fd0911a6f525e9134122/experiments/background-unit/check.py). The normalized SHA-256 is checked before importing it. Only the Dominica feature routine is called. Python 3.12, NumPy 2.3.5 and SciPy 1.16.3, from the project root

```sh
curl -fL https://raw.githubusercontent.com/eugeneasib/whales2human/0643a0a08bac3bc79456fd0911a6f525e9134122/experiments/background-unit/check.py -o "$D/background.py"
python -I experiments/date-roster/check.py "$D" . "$D/background.py"
```

Each roster was checked against a second scan of available peers and the vector distances against scalar sums. Exact matches may miss a recoded duplicate or overlap without common strong peaks. We did not use DOCC training examples or any test labels from another collection.

[Dominica Sperm Whale Project, Gero, Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) · [WhAM, Paradise et al., S07](../../SOURCES.md#s07-wham-clips) · @egbred's [T-1011 detector and overlap method](../s07-join-audit/README.md). Only code and aggregate counts are included.
