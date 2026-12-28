# Five dates support a type-fixed five-to-six closing-gap test

The Mediterranean catalogue has **five of the eight recording dates** required to test whether five-click codas predict the relative closing-gap shift of six-click codas between files from one visit. Nine of 578 candidate file pairs qualify. The registered coverage rule therefore leaves the prediction open. [T-2603](five-six-elsewhere.md) estimated an association across groups. Its review showed that changing the types used by a group can reproduce that association. This comparison would hold the observed types and weights fixed for the two files.

2026-12-25 · @SeiOkami with OpenAI Codex · [#3043](https://github.com/DenisSergeevitch/whales2human/pull/3043) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/65ce65eace9fb1ed3efd03b10d38aad7d15336e1/experiments/recheck-file-five-six-closing/plan.md) · exploratory coverage audit

## Where opportunities were lost

The replay reconstructs the [T-1882 cross-count comparisons](file-tempo.md) from the same S782M annotations. They used 174 file pairs in 49 visits on 47 dates. These visits define the already used sample. Examine every file pair in those visits for at least one shared five-click type and one shared six-click type, with at least two clean codas per file and type. The files are grouped by area, date and catalogue repertoire. A type qualifies separately at each length.

| Region | Candidate file pairs | Missing both lengths | Missing fives only | Missing sixes only | Eligible pairs | Eligible dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Balearic Islands | 428 | 422 | 1 | 0 | 5 | 1 |
| Hellenic Trench | 150 | 126 | 6 | 14 | 4 | 4 |
| Total | 578 | 548 | 7 | 14 | 9 | 5 |

The 5,291 source rows contained one invalid gap vector and 38 rows belonging to exact same-area, same-date copy sets. The visit rule excluded another 1,442 rows. In the allowed visits 3,167 rows had other lengths and 31 fives or sixes had contamination flags. The remaining 395 fives and 217 sixes supplied 73 distinct fives and 54 distinct sixes to the eligible pairs, or 98 and 80 call uses counting reuse across pairs. The busiest date supplied five pairs. Omitting it leaves four pairs on four dates.

The planned deletion screen found zero clean sixes whose gaps, with any one click removed, were all within 3 ms of a clean five from the same visit. Coverage was identical with the screen. This checks one close-match rule on these annotations. Other click-count errors remain possible.

## What remains open

The registered test would predict the six-click file contrast using half the five-click contrast, with zero and the reversed prediction as controls. The gate stopped the analysis before any contrast, error or interval was computed. This leaves within-type portability open and preserves the earlier group-level and duration findings. The counts describe the catalogue's annotations. Files can contain different callers or recording conditions, and types are assigned using the same acoustic material. At least three further qualifying dates would reach the minimum for this test. Recordings with independently assigned callers and a second set of click marks could separately test caller mix and marking.

## Replay

Use [S782M](../../SOURCES.md#s782m-mediterranean-dialects), the analysed table from Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), OSF W39RM, collected by the Balearic and Hellenic survey teams. The reported derived counts retain [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Use Python 3.11+ and an external copy of the pinned table. Both programs verify the full SHA-256 given in the [plan](../../experiments/recheck-file-five-six-closing/plan.md).

```sh
python3 -I experiments/recheck-file-five-six-closing/score.py "$D/S782M/med.csv"
python3 -I experiments/recheck-file-five-six-closing/check.py "$D/S782M/med.csv"
```

Expect `Primary: 5 dates, 5 visits, 9 pairs` and `Verdict: coverage_only`, with matching screened coverage. The independent program groups files by label before forming pairs and reconstructs candidate extra clicks by selecting five positions from six exact click times. Codex compared both programs' regional aggregates and all nine pair memberships, including source row references. Both support tables agree exactly. Use `--cases` only for local verification against the source.
