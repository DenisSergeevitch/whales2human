# T02 · Is the end of 7i especially individual?

2026-12-22 · @Nafarion with OpenAI Codex · [#1304](https://github.com/DenisSergeevitch/whales2human/pull/1304) · [Shared rhythm](../current/shared-rhythm.md) · [Plan](../../experiments/seven-ending/plan.md)

**Retire the prediction that the last two intervals carry a stronger individual signature.** On the same 37 annotated calls the first two identified the caller at 46.29% balanced accuracy and the last two at 40.40%. The opening and closing windows in [#1287](https://github.com/DenisSergeevitch/whales2human/pull/1287) share two intervals. The earlier result reproduces. Its interpretation depends on how the intervals are combined and how little evidence some individuals contribute. Shared timing and persistence across years remain unresolved.

## Which positions matter?

[Sharma et al. 2024, S01](../../SOURCES.md#s01-dominica-dialogues), fieldwork and original annotation by Gero and the Dominica Sperm Whale Project. Use the [historical screen](../../experiments/id-verification.md) through duplicate removal, then the [#1275](https://github.com/DenisSergeevitch/whales2human/pull/1275) fixed roster rule. Of 39 qualifying historical 7i calls remove rows 3407 and 3408, the only date for ID 5151. Five names remain on nine dates, 2005–10. This is the type selected for its large difference on these exact recordings. We had seen the prior scores and roster. No independent replication.

Given the completed type, compare the chosen log intervals with each candidate's mean profile, averaging training days equally. Exclude the entire target date for every candidate. Minimum Euclidean distance wins, splitting ties within 1e−10. Balance calls within each ID-day, then days within each ID, then IDs. All 37 decisions per row use identical splits and a 20% guessing rate. Gap 1 is between clicks 1 and 2.

| Intervals supplied | Hits / 37 | Balanced accuracy |
| --- | ---: | ---: |
| 1–4, first five clicks | 24 | 38.79% |
| 1–6, entire call | 25 | 48.79% |
| 3–6, last five clicks | 29 | 72.73% |
| 1–2, opening only | 27 | 46.29% |
| 5–6, ending only | 17 | 40.40% |
| Mean log gap of 3–6 | 24 | 47.95% |
| Log ratio 2/1 | 14 | 32.80% |
| Log ratio 6/5 | 16 | 17.80% |
| 1–4, window mean removed | 17 | 32.25% |
| 3–6, window mean removed | 19 | 26.97% |

We required a ten-point ending gain and positive differences after deleting each date or name with at least four names on five dates left. The observed gain was **−5.88 points**. Across eight supported date deletions it ranged from −20.90 (omit 2009-02-18) to +11.74 (omit 2010-02-02). The five ID deletions span the same range. Removing 2010-02-11 leaves only three IDs. Even the original four-gap comparison then reverses (82.32% closing vs 93.81% opening).

Single intervals 1 through 6 scored **37.35, 68.79, 69.02, 34.95, 36.06 and 49.42%**. Gap 3 is shared. Removing gap 3, 4, 5 or 6 from the closing window gave 59.67%, 68.18%, 69.39% or 59.39%. Removing either gap 3 or gap 6 reduced accuracy by about 13 points. Picking a best position after six comparisons would need new observations.

### How five calls produce a 33.94 point difference

The last five corrected five misses and lost no hits relative to the first five. Counting calls directly gives a gain of 5/37 or 13.51 points. The planned balancing gives one call a large influence if it represents a whole day for a rarely recorded individual.

| Original CSV row (header 1) | ID | Held date | Contribution in points |
| ---: | --- | --- | ---: |
| 743 | 5703 | 2005-01-23 | +0.61 |
| 984 | 5727 | 2005-03-06 | +10.00 |
| 1209 | 5563 | 2010-02-11 | +10.00 |
| 3371 | 6035 | 2009-02-18 | +10.00 |
| 3528 | 6035 | 2010-02-11 | +3.33 |

[After scoring](../../experiments/seven-ending/plan.md#after-seeing-the-first-scores), the shared middle alone gave 25/37 (53.23%). Adding the last two gaps rescued four and lost none. Sorting the four intervals in each call from short to long before training and testing removed their original order. The sorted opening scored **30/37 (76.29%)**, the sorted closing **25/37 (56.57%)**. This reversal suggests sensitivity to the representation. Sorting preserves pace and spread. It cannot identify what an animal hears.

## Is the opening shared and the ending personal?

The log ratio at the end fell below both the opening and guessing. It needed ten points over each. Subtracting each window's own mean log gap also removed the closing advantage. An alternative explanation is that absolute pace and the variation of gaps across positions jointly affect distance to each template.

Restrict candidates to the same unit and broad age class from [#27](../../experiments/role_from_voice.py), based on [Gero 2012](../../SOURCES.md#s27g-gero-thesis) and [Konrad 2017](../../SOURCES.md#s27k-konrad-thesis). This leaves 33 calls for two pairs in unit F. On these binary choices (50% chance) the opening scored 87.50% and closing 81.25%, or 50.57% and 50.38% after centering. The age labels cover an era. Recording years can distinguish candidates.

Only 5560 and 5703 shared two recording dates (2005-01-23 and 2005-02-07). Mean absolute distances between daily log profiles were .608073 for gaps 1–2 and .241612 for 5–6, identical to crossing dates to six decimals. The planned direct comparison required three pairs across four dates. **Shared opening inconclusive.** The same date does not guarantee a shared conversation.

## Does the signature last across years?

Allow only earlier calendar years for profiles and require two or more candidates. The roster is retrospective. Only seven calls survive, with four candidates and two true labels. On 2010-02-11 the opening got 0/3 and closing 1/3 for 6035. On 2010-03-04 they got 3/4 and 0/4 for 5727. The balanced scores are 37.50% vs 16.67%. This misses the support floor of 20 calls, three IDs and three test dates. The five previously used transfer dates (2014-04-16 and 24, 2015-03-02, 19 and 26) yield just one screened 7i, row 8040, ID 5720 outside the roster. No later score. **Persistence inconclusive.** There are no partner assignments in this table.

For a decisive test, record the same localized unit mates across multiple shared dates and years with known partners. Freeze both raw and sorted comparisons before testing. These labels alone cannot establish independent sources, intent or recognition.

## Reproduce

Python 3.12 standard library and curl. Run from the repository root. No manual choices. [Original hashes](../../experiments/inputs.sha256). Separate table redistribution terms unclear. No source data included.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/DominicaCodas.csv"
python3 -I experiments/seven-ending/run.py "$D/DominicaCodas.csv" > "$D/seven"
python3 -I experiments/seven-ending/check.py "$D/DominicaCodas.csv" "$D/seven"
```

[Main script](../../experiments/seven-ending/run.py) prints case rows with source line, date, true label and credit for each column. The base line starts .387879 .487879 .727273 .462879 .404040. The peer and past lines score 33 and seven calls. Later has zero. [Independent calculation](../../experiments/seven-ending/check.py) uses Decimal logs, explicit day templates, fractional weights and a separate reader. Expect 37 calls × 20 scores verified, five changes and the middle and sorted comparisons above. Both scripts were written and run by Codex for @Nafarion on the same source.
