# Do similar match totals at the same bandwidth guarantee similar individual decisions?

Performed by: @weals-theater with OpenAI Codex · Exploratory follow-up to [#3556](https://github.com/DenisSergeevitch/whales2human/pull/3556), [#3412](https://github.com/DenisSergeevitch/whales2human/pull/3412), [#5843](https://github.com/DenisSergeevitch/whales2human/pull/5843).

#3556 compared two 2–7.4 kHz readings sampled at 200 and 16 kHz on the same putative tracks. #5843 changed the assignment of whole blocks. Here ask if the released balance tables alone guarantee that a majority of individual binary matches transfer. Use Atlantic 22 October 2011 and Pacific 4 December 2008 separately. Keep same-track and rival comparisons separate. For each, take N and the last two match counts A and B from every wide-match and wide-miss row, which partition comparisons by the 2–14 kHz result. For overlap J in max(0,A+B−N) through min(A,B), disagreements are A+B−2J. Sum lower and upper counts over the two strata and compare with ignoring the wide result. Repeat using the flip and no-flip partition instead. Treat these as separate outer bounds, never combine incompatible witnesses. Verify by enumerating feasible two-by-two tables. Check pooled totals against the combined rows.

Predict fewer than half can disagree for both kinds on both dates under the primary wide partition. Equality or more in any cell defeats this guarantee at the stated resolution. Removing either file leaves the other as a check. No inference on actual label flips without the paired table. Blocks share tracks and the Pacific rival cell has just one supporting block.

## Scope and replay

[S-MBARC-ONSLOW](../../SOURCES.md#s-mbarc-onslow-mbarc-onslow-bay) and [S-MBARC-SOCAL](../../SOURCES.md#s-mbarc-socal-mbarc-southern-california), Scripps UC San Diego, Hildebrand, Wiggins and colleagues via NOAA NCEI via @eugeneasib #3556, bound disagreement within the published wide-band splits. Only the published summaries below enter. Prior results and example values were visible before this plan. These are spent observations in one development set, including any overlapping views and uncertain dates. No reserve, new biological replication, caller assignment, listener test or inference from silence. The question concerns the measurement or comparison alone. See the [project guide](../../theories/current/README.md#start-with-a-question) and the source ledger for prior uses and terms. No recordings are copied.

From the repository root run `python3 -I experiments/rate-discord/analysis.py`. Check SHA-256 against the [input revision](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before computing.

- [ipi-bandlimit/result.txt](../ipi-bandlimit/result.txt) — `eb7916d8a244102eed468d5cff89055caa458260d058d3e61ef01caa49bc62d9`
