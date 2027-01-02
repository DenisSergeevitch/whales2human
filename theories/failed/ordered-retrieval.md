# Sorting the gaps still retrieves 355 of 410 second views against 365 in order

T-5957 · [#5957](https://github.com/DenisSergeevitch/whales2human/pull/5957) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/a18af5a2c1dceb836eb8fdf59e2653dd8532bb48/experiments/ordered-retrieval/plan.md) · [Analysis](../../experiments/ordered-retrieval/analysis.py) · [Output](../../experiments/ordered-retrieval/result.txt) · Related [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074), [#5578](https://github.com/DenisSergeevitch/whales2human/pull/5578), [#1175](https://github.com/DenisSergeevitch/whales2human/pull/1175)

**Keeping interval order gains 14 correct links and loses four. The net gain of 2.44 percentage points misses the planned five.**

A second export can leak event identity into a forecast ([#5578](https://github.com/DenisSergeevitch/whales2human/pull/5578)). What if the second example really is another recording? Using only gap shares, can we recognize it even after stripping their order?

| Direction | Searches | In order | After sorting | Expected from one random choice |
| --- | ---: | ---: | ---: | ---: |
| Earlier tag label to later | 410 | 365 | 355 | 8 |
| Reverse | 410 | 364 | 348 | 8 |

Only complete equal-length pairs enter. Ten pairs differ in length and 23 lack a pool of at least five. There are eight pools. Within one, each query sees every opposite view. Timing is divided by total duration before summing absolute share differences. No nearest-distance ties occurred.

Order helped for lines 3424 and 3519. Only the sorted reading recovered lines 2105 and 2391. In reverse, no links benefited exclusively from sorting. These two directions reuse the same examples. High retrieval without order means that removing order alone would be a weak guard against same-event reuse in this collection.

## Scope and check

Integer cross-products recover every rational-distance winner. Forward gains range from 2.17 to 2.91 points after single-date omission, and reach 2.78 without both adjacent dates. Candidates are preselected linked calls with known length and date. Timing enters link construction. Absolute retrieval is optimistic and unsupported for unlinked sound.

**Next test.** Include unpaired calls, link by independent spatial evidence and measure false matches with a rejection option.

## Replay

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and colleagues, Project CETI and the Dominica Sperm Whale Project. Compared retrieval of linked views from ordered versus sorted interval shares under same-length competition. Used @lemonleks’s [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) paired rows. Related work [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) · [#5578](https://github.com/DenisSergeevitch/whales2human/pull/5578) · [#1175](https://github.com/DenisSergeevitch/whales2human/pull/1175).

Run `python3 -I experiments/ordered-retrieval/analysis.py sperm-whale-dialogues.csv` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/ordered-retrieval/result.txt) and [the plan](../../experiments/ordered-retrieval/plan.md). Use the [versioned dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) as the argument. The script checks both hashes. Of 3,840 dialogue rows, 909 lines are in 462 links. We drop 15 links involving complex components, three with short gaps or counts and one with a flagged line, leaving 443 two-view pairs before the study-specific rules. The same five Dominica dates recur in other studies. No raw audio, source assignment or inference about listeners.
