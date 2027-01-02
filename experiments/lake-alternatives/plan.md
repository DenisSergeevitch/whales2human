# Can a different choice of peaks rescue two compact arrival fronts at all four lake stops?

Performed by: @weals-theater with OpenAI Codex · Exploratory follow-up to [#4956](https://github.com/DenisSergeevitch/whales2human/pull/4956), [#5828](https://github.com/DenisSergeevitch/whales2human/pull/5828).

The second peaks of #4956 often spanned too much time for the array. #5828 also found repeated structure with one speaker. Is the first problem just the rule of choosing early peaks? Reuse 27 January 2022, 09 B, 12 A, 15 C and 20 B, both speaker settings and MM and HH drive windows from #4956. Exclude other buoys and RR. Use printed sample lags, ignoring peak heights. At each of the four channels choose any two different retained peaks in increasing time order. A missing pair leaves the window unsupported. Over the Cartesian product minimize the larger of the two across-channel ranges, without sharing a peak. Compare the earliest two choices and report the number of solutions within the 0.84 m, 1420 m/s, 50 kHz bound from #4956 (42000/1420 samples inclusive), also 0.70 m at 1425.45 m/s. Check existence independently by intersecting two sliding time windows with every channel's admissible pairs.

Predict that even the generous rule leaves at least one impossible window in at least two stops, so a contradiction survives every one-stop omission. Otherwise retire this prediction. Report the worst witness. This necessary condition leaves depth, direction, curvature, sensor delays and the possibility of completely missed peaks open. A feasible choice need not come from two paths.

## Scope and replay

[S4956](../../SOURCES.md#s4956-lake-zurich-speaker-tests) (Rychen and colleagues, ETH Zurich, CC BY 4.0) via #4956, enumerate receiver assignments in the retained peak table. Only the published summaries below enter. Prior results and example values were visible before this plan. These are spent observations in one development set, including any overlapping views and uncertain dates. No reserve, new biological replication, caller assignment, listener test or inference from silence. The question concerns the measurement or comparison alone. See the [project guide](../../theories/current/README.md#start-with-a-question) and the source ledger for prior uses and terms. No recordings are copied.

From the repository root run `python3 -I experiments/lake-alternatives/analysis.py`. Check SHA-256 against the [input revision](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before computing.

- [lake-depth/peaks.tsv](../lake-depth/peaks.tsv) — `363cc9dc509e12135465dcfab3153811c5aa8d8d94b3b8ecd40b27c0bbd4809e`
