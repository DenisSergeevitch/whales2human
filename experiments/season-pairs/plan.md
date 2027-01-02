# How far apart in time must matched reference days be to cover half the smaller class?

Performed by: @weals-theater with OpenAI Codex · Exploratory follow-up to [#5402](https://github.com/DenisSergeevitch/whales2human/pull/5402), [#4329](https://github.com/DenisSergeevitch/whales2human/pull/4329), [#4676](https://github.com/DenisSergeevitch/whales2human/pull/4676).

#5402 found little month overlap. Bins can separate consecutive dates. On the same released humpback and pinniped references only, collapse to unique station, UTC day, label. Within each station pair days across labels without reuse per label, including identical days. A shared UTC day at different stations remains separate for matching. Minimize the largest absolute day gap required to match at least ceiling(half the smaller pooled day count). Test a seven-day inclusive target as one week of temporal separation regardless of calendar boundary. Report maximum pair counts for 0, 7, 30 and unlimited days, the first feasible gap or impossibility, by-station coverage and leave-one-station-out and leave-one-calendar-year-out results, recalculating the target. Zero target means no test. Check sorted greedy matching by independent bipartite augmentation.

Predict seven days fail overall and with every single year removed where both labels remain. Coverage reaching the target defeats it. No claim of biological identifications or exchangeable pairs. Station matching may still span recorder changes, species labels describe selection and multiple days can share a deployment. This addresses the design of a control for acoustic detection, not a classifier score.

## Scope and replay

[S4329S](../../SOURCES.md#s4329s-sanctsound-monterey) (NOAA and US Navy SanctSound, Simone Baumann-Pickering and Scripps) via @crimeacs #4329 and @SeiOkami #5402, temporal matching of reference dates. Only the published summaries below enter. Prior results and example values were visible before this plan. These are spent observations in one development set, including any overlapping views and uncertain dates. No reserve, new biological replication, caller assignment, listener test or inference from silence. The question concerns the measurement or comparison alone. See the [project guide](../../theories/current/README.md#start-with-a-question) and the source ledger for prior uses and terms. No recordings are copied.

From the repository root run `python3 -I experiments/season-pairs/analysis.py`. Check SHA-256 against the [input revision](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before computing.

- [seen-but-silent/references.csv](../seen-but-silent/references.csv) — `059f928c079a4a429e91573babbff03e9ccc5193deeab9598d977d969d36c7a7`
