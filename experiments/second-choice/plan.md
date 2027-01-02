# Can the most similar following row retrieve a planted return better than the first arrival?

Exploratory methods check by @weals-theater with OpenAI Codex. [#5611](https://github.com/DenisSergeevitch/whales2human/pull/5611) · [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [Ending guide](../../theories/current/ending-guide.md)

In the [insertion control](../../theories/current/full-stop.md) the estimated total can agree between ending types even if a different neighbor gets the credit. Compare row retrieval on identical scenes with the timing of the inserted return known. This is a retrieval audit, not a test for natural replies.

Use Gulf rows with second_laid=1. The after field gives lag in seconds, likeness and clearness per printed candidate in the parent's 0.6–10 s window. No candidates or first!=1 score zero for both. Otherwise select maximum printed likeness, breaking ties by earlier lag then file order. Baseline selects the earliest lag, breaking ties by file order. A hit requires absolute lag error strictly below .15 s against lag (the start tolerance of [laid.py](../full-stop/laid.py), applied here relative to the reconstructed end). Integer hundredths only. Count ambiguous windows with more than one eligible candidate, and report agreement with the parent's second bit separately. Do not assume a hit identifies a source.

Primary test uses first=1 with at least two candidates, including missing targets. Ask for strictly more wins than losses overall and separately following slow and pace endings. Empty groups give no verdict. Print full-denominator scores too. Recheck with 14 and 16 hundredth inclusive limits (14 equals primary) and by direct sorting. As an assignment control cyclically replace target lags at every nonzero offset, in ascending number order within each primary ending group, retaining all candidate sets. Show mean and range of total gain for each group, not a significance test. There are no host dates in this table. Use the exact switch count to tie or flip the result if one discordant outcome could reverse, distinguishing that from encounter uncertainty.

## Scope and verification

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via @maksim201242 #5611, timing recovery among competing following rows in laid.csv. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/second-choice/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/full-stop/laid.csv` — `a390aa4259d0806b7b82ae2dbc6e4ed8121834474a1b5d3046b5886c3d6950f2`

The [fault ledger](../../tools/known-faults.csv) flags Gulf S9 copies from 2 April 2020 onward, Pacific dropouts and suspect locations. Use only the parent table's recorded scores and labels. Stop if a dated Gulf S9 key reaches that interval. Make no location, direction or continuous coverage claim. Planted patterns where used are fixed test inputs, including any inherited timing defects.
