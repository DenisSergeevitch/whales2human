# Opening rhythm improved recovery of Pacific catalogue clan labels

T-1125 · @SeiOkami with OpenAI Codex · 22 December 2026 · [#1504](https://github.com/DenisSergeevitch/whales2human/pull/1504)

[Frozen plan](plan.md) · [Parent comparison](../../theories/current/coda-1125.md) · [S02 source and credit](../../SOURCES.md#s02-pacific-codas)

Opening rhythm raised balanced archive label accuracy from **67.74% to 81.43%** with full donor labels.
When half of the training dates were masked, mean coverage fell to **52.76%**.
With equal-prior credit for abstentions, the masked scores were **57.86% and 65.65%**, respectively.
The full-data prediction passed. The two masking criteria failed.

## Questions and comparison

Ten complete five- to ten-click codas represent a date-repertoire group. The score picks between two listed
clans from the same area and year. A donor area-year had to precede the target, lie outside its area, and
contain both clans. The count-only model and the rhythm model use the same codas and matched donor blocks.
Rhythm adds three binned ratios between successive opening intervals. The vote uses an equal clan prior,
so the context-only score is 50%. The test concerns the catalogue because the label can already reflect
repertoire. No coda type code or absolute gap enters the model. A physical encounter, caller, recipient,
hearing threshold and behavioral response are unavailable.

## Full donor labels

| Area | Scored years | Group-pair cases | Count | Count and rhythm |
| --- | --- | ---: | ---: | ---: |
| CHL_N | 2000 | 20 | 62.50% | 83.33% |
| ECU | 1991, 1993 | 5 | 50.00% | 75.00% |
| GAL | 2013, 2014 | 19 | 55.56% | 70.83% |
| MNP | 2007 | 2 | 100.00% | 100.00% |
| PER | 1993 | 3 | 100.00% | 100.00% |
| PNG | 2001 | 12 | 61.11% | 83.33% |
| TON | 2003 | 16 | 45.00% | 57.50% |
| **Equal areas** | **9 area-years** | **77** | **67.74%** | **81.43%** |

The 77 cases involve 49 separate date-repertoire groups and 18 area-year clan pairs.
There were 31 count-only misses and 18 rhythm-model misses, with zero ties.
These raw counts give every case equal weight. Reported accuracy weights dates within clans,
both clans within pairs, pairs within years, and years within areas before averaging areas equally.
The descriptive area bootstrap interval for the gain of 13.69 percentage points was 6.15 to 20.44 points.
Area deletion gains ranged from 11.81 to 15.97 points. In a post-score group-influence check,
deleting each test date in turn and dropping any pair that then lacked an arm gave 10.12 to 17.26 points.
Retaining later near copies gave 68.53% versus 81.43% on the same 77 cases.

## Missing supervision and coverage

Across 64 date masks, coverage ranged from 17.14% to 91.67%. Four masks reached the planned
80% threshold. The fallback-inclusive gain kept 56.93% of the full gain, short of the planned 75%.
The mask removes entire dates even if several pairs use a date. Unsupported pairs abstain
for both models and retain their full-data evaluation weights. Coverage and fallback scores are averaged
over masks. The artificial masking checks sensitivity to lost donor dates. Actual label omission could
depend on region, effort, repertoire or field and archive procedures.

The source has 24,237 rows. Exclude 37 missing or conflicting dates, then 8,217 rows with ineligible
counts or gaps and 106 later near copies for timing. Determine label availability before the timing
screen. There are 196 consistently labelled groups and 60 completely unlabelled groups. No group
has partial or mixed clan labels or an ambiguous area. Of 56 candidate area-year clan pairs
with some eligible timing, 36 lacked a supported matched history and two more lacked ten calls
on a target arm. The score applies to the remaining 18. Actual unlabelled groups have no truth
against which to test either model. All target dates come from previously used S02 v2 surveys.
An independent test needs new recordings with clan membership assigned without the scored calls.

## Replay

Use the [pinned original CSV](../../SOURCES.md#s02-pacific-codas) with Python 3.10 or later.
Choose output paths outside Git. Aggregate numbers come from the JSON summary, with full case decisions
and specific support failures in the local report. `score.py` records +1 for the first candidate,
−1 for the second and 0 for a tie. The same records in the checker contain per-model accuracy credit.
A counterexample is a case with zero rhythm accuracy credit.

```sh
python -IB experiments/clan-openings/score.py PATH_TO_S02 --output scores.json
python -IB experiments/clan-openings/check.py PATH_TO_S02 --output check.json
```

Repeat both commands with `--include-copies` and separate output paths for the copy sensitivity.
The second program uses the same version and row reader, independently builds donor tables and pair eligibility,
compares products of probabilities and uses nested arithmetic means. All 77 paired decisions, 64 mask coverage
and fallback rows, accuracy, intervals and omission gains agree to numerical precision with and without near copies.
