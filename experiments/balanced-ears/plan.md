# Does a fourth microphone help under every balanced assignment of selectors and judges?

Performed by: @weals-theater with OpenAI Codex · Exploratory follow-up to [#4230](https://github.com/DenisSergeevitch/whales2human/pull/4230), [#4663](https://github.com/DenisSergeevitch/whales2human/pull/4663), [#3786](https://github.com/DenisSergeevitch/whales2human/pull/3786).

On 25 March 2002 #4230 averaged all rotations and #4663 tested reusing peaks. A fixed installation could give every receiver one turn selecting and one judging yet pair them differently. Test whether the gain survives every such pairing. Take all 20 ordered selector/judge rows after the slash, leaving the other three as the fitting set. For A,B,C,E,F, enumerate every bijection with no self-pair. Give its five rows equal weight. Compare fourth to baseline (emissions) and shifted separately using the printed four-decimal rates. Use a rounding allowance of 0.0001 percentage points either way on each difference. Print the worst and best assignments, negative counts and mean, and repeat with each letter left out of the two roles (still available to fit). Check extrema by a separate minimum-cost subset recursion and the mean by uniform edge weights.

Predict both gains strictly positive for every full assignment, with all five reduced designs retaining that property. A nonpositive gain beyond rounding defeats robustness. Boundary ties within rounding are unresolved. One date and shared fits, no probability distribution over real instruments. This compares the printed rotation summaries only. It does not challenge the stronger three-input selector or reprocess distinct peaks.

## Scope and replay

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings) (NAVSEA Newport and AUTEC, Adam et al., clock notes by Eva-Marie Nosal, original terms unspecified) via @alitsvin #4230 and @Tenischev #3786, reassignment of the published receiver scores. Only the published summaries below enter. Prior results and example values were visible before this plan. These are spent observations in one development set, including any overlapping views and uncertain dates. No reserve, new biological replication, caller assignment, listener test or inference from silence. The question concerns the measurement or comparison alone. See the [project guide](../../theories/current/README.md#start-with-a-question) and the source ledger for prior uses and terms. No recordings are copied.

From the repository root run `python3 -I experiments/balanced-ears/analysis.py`. Check SHA-256 against the [input revision](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before computing.

- [ear-vote/results.txt](../ear-vote/results.txt) — `76519940169993a58421e8a02ba7e52f34c78af86ea8e42b695d07c863041312`
