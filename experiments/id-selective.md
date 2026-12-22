# Fewer false names on bundles, still too many to identify callers

**The planned reliability rule failed.** Of 50 comparable bundles the
selective rule issued 17 names, 10 matching the catalogue and seven
wrong. On those same opportunities the agreement baseline issued 24
names with nine matches and 15 errors. The new rule trades coverage for
precision. Its 58.8% precision misses the 90% requirement and the forced error
rate exceeds 10%. Six natural absences are descriptive only. Do not assign field identities.

@alitsvin with Codex · [Plan 7245bc941](id-selective-plan.md) ·
[Implementation](id_selective.py). Exploratory on reused dates.
[#1200](https://github.com/DenisSergeevitch/whales2human/pull/1200)
tested single calls. Here we pool multiple calls for **both** methods.
[#1201](https://github.com/DenisSergeevitch/whales2human/pull/1201)
guaranteed both names. Our library may omit the true name.
[#609](../theories/failed/pulse-passport.md) and
[#634](../theories/failed/pulse-rival.md) used pulse profiles in another era.

## What must be known

The labels supply an anonymous group of codas from one caller within
a date, type and social unit. The table cannot verify this grouping
acoustically or tell whether calls formed one bout. This is a favorable
test of ranking after grouping. It does not evaluate detection, source
separation, hearing, or what a listener does. Name agreement is only
against catalogue labels, which may themselves use acoustic cues.

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) with
[#27 older labels](role_from_voice.py) from Gero
[S27G](../SOURCES.md#s27g-gero-thesis) and Konrad
[S27K](../SOURCES.md#s27k-konrad-thesis). Of 4,388 rows in 2005–2010,
2,443 were five-click 1+1+3 or 5R1 with positive gaps. Remove four
same-day duplicate rows, 1,549 unknown and 55 without eligible labels.
The remaining 835 calls on 32 dates form 81 bundles. Eleven have fewer
than three calls. Another 20 lack two same-type, same-unit candidates
with three or more prior calls. Overall coverage is 17/81 (21%).
Use only earlier dates, updating the entire library after each day
using catalogue names. No fitting on queries or unused test set.

## Decision and controls

For each call divide four gaps by their sum and append log summed seconds.
Take coordinate medians within day, then across reference days for each
name. Distance is L1 between the four share coordinates plus half the
absolute difference of log durations. At completion require a unique
nearest candidate within .10 and at most two thirds the runner-up
distance, with at least two thirds of individual calls supporting the
same winner. Otherwise withhold. These are engineering thresholds.
The baseline uses coordinate means and requires unique agreement of
the separately nearest tempo and shape. At matched count we keep the
closest 17 baseline agreements by combined distance. This uses all
test distances for a descriptive comparison only.

| Condition | Bundles | Dates | Correct | Wrong | Withheld |
|---|---:|---:|---:|---:|---:|
| Baseline all eligible | 50 | 23 | 9 | 15 | 26 |
| Baseline matched count | 50 | 23 | 6 | 11 | 33 |
| Selective all eligible | 50 | 23 | 10 | 7 | 33 |
| Selective name enrolled | 44 | 21 | 10 | 5 | 29 |
| Selective name missing | 6 | 5 | 0 | 2 | 4 |
| Baseline force removal | 37 | 19 | 0 | 21 | 16 |
| Selective force removal | 37 | 19 | 0 | 8 | 29 |

Each panel spans three units. The last two rows reuse returns with
at least two rivals, removing the true name. Never add those rows to
the natural counts. Return coverage is 15/44 (34.1%). Missing names
were falsely assigned on 2/6 and 8/37 trials. On 4 May 2008 both
methods assigned 5987 to 5979 in unit J when 5987 was missing.
On 31 January 2009 the baseline correctly chose 5981 but the new
rule selected 5978 on 12 calls. Repeated calls need not correct a
systematic day, age or recording effect.

Leaving out each date and rebuilding gave 50.0–64.7% precision. The
planned .05 cap gave 6/9 correct and just 9/44 return coverage, below
25%. The .15 cap gave 10/19 correct. No change of the primary cutoff.
Shared callers, training days and small numbers limit interpretation.
Next require independently localized, photo-identified tracks and
unfamiliar callers on new days before assessing individual recognition.

## Review addendum, 22 December 2026

The original baseline also pools codas. The [dated addendum](id-selective-plan.md)
was written after the original results and before this extra comparison.
Here precision includes **every** wrong name on natural absences. The
forced panel remains separate. For six independent absences even zero
false names gives a one-sided 95% exact binomial upper limit of 39.3%.
For 2/6 it is 72.9%. Dependence makes this a benchmark only. This small
panel cannot verify the 10% target. The original failure stands on
precision and forced errors alone. Date deletion is a robustness check,
not a new decision threshold.

### Does bundling alone help?

Use the same 50 bundles, same median references, .10 cap and two-thirds
distance ratio. For a single random coda, enumerate every choice with
weight 1/n within its bundle. Compare the median bundle with and without
requiring two thirds of individual calls to vote for its winner.

| Query | Expected names per 50 | Precision | Precision at equal coverage |
|---|---:|---:|---:|
| One random call | 15.447 | 50.3% | 50.3% |
| Median without voting | 19 | 63.2% | 64.7% |
| Median with voting | 17 | 58.8% | 61.2% |

Match the smallest decision mass (30.9% coverage) by keeping the closest
accepted distances, prorating the last tie. Values are ratios of expected
counts. Fractional decisions describe a diagnostic across queries, not a
deployable rule. At matched coverage voting beat a single call by 1.6 to
16.6 percentage points across 32 date deletions with full refits. The
median alone scored higher on the full sample. Evidence favors pooling
on these records, with no demonstrated benefit from the extra vote.
The retrospective comparison cannot validate an operational threshold.

## Replay

Save the [pinned table](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
outside the checkout. Run from the root with Python 3.11+.

```sh
python3 -IB experiments/id_selective.py ../inputs/S01/DominicaCodas.csv
python3 -IB experiments/id_single_check.py ../inputs/S01/DominicaCodas.csv
```

The loader verifies SHA-256. Output includes every bundle, both decisions,
reasons for abstention, controls and deletion scores. A separate agent
used the #1200 selection and an independent NumPy implementation to
reproduce primary and baseline counts, matched count and deletion range.

The [additional check](id_single_check.py) reports every omission and
exact limits. An independent NumPy reconstruction from #1200 reproduced
all three matched precision estimates.
