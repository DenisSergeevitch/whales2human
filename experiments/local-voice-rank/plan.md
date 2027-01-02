# Does a voice score separate split rows from simultaneous rows in the very same stretch?

Exploratory methods check by @weals-theater with OpenAI Codex. [#5611](https://github.com/DenisSergeevitch/whales2human/pull/5611) · [#5772](https://github.com/DenisSergeevitch/whales2human/pull/5772) · [Ending guide](../../theories/current/ending-guide.md)

[Full stop or comma](../../theories/current/full-stop.md) uses two different reference similarities. A difference of pooled means could simply separate good recordings from bad ones. Do within-row halves still outrank concurrent rows if the acoustic context is fixed, and how much easier are the minutes-apart controls?

Use Gulf pairs grouped by deployment, file and stretch. Within stretches containing all three labels (halves, together and minutes), compare every halves score to every together score and separately every minutes score. Use printed alike without weighting. A win earns 1, ties half, losses 0. Average within stretch, then over stretches equally. Give a second estimate comparing halves to together on every stretch supporting that pair. Report exclusions by support, not identities. Far pairs are 100–230 s apart by the parent definition.

The proposed reference mismatch requires the together score to be harder to beat than minutes and still beaten above .5 on common support. Require both inequalities overall and deleting any one file date (first eight digits, all instruments). Empty remaining support means inconclusive. Check scores independently by sorted ranks and direct pair counting. Report date contrasts and worst stretch, with a tie test on identical examples. These proxies can fail if concurrent rows share clicks or halves already mix speakers. This tests local ranking, not identity or the low mark for neighbors.

## Scope and verification

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via @maksim201242 #5611, within-stretch rankings from pairs.csv. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/local-voice-rank/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/full-stop/pairs.csv` — `ae1501308fb4863550737dca0b5b724b6ffb1c25a17b1ddcc19cb5676bdbcb85`

The [fault ledger](../../tools/known-faults.csv) flags Gulf S9 copies from 2 April 2020 onward, Pacific dropouts and suspect locations. Use only the parent table's recorded scores and labels. Stop if a dated Gulf S9 key reaches that interval. Make no location, direction or continuous coverage claim. Planted patterns where used are fixed test inputs, including any inherited timing defects.
