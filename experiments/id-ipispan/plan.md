# Can chain endpoints still match on pulse spacing?

2026-12-27 · @alitsvin with Codex · exploratory audit after #3603 and #3130. Earlier simultaneous-track failures known. New criterion is internal consistency of a spacing proxy, not a physical bound on animals.

Rebuild the eleven spent groups with #3603 analyze.py, verify all 22 hashes and retain original float matching. Primary graph is the 365 fixed edges remaining after deleting all 42 disputed links. Also report the original 407, closest 386 and #3603 best consistent 386 (fixed plus summary.json 15.best IDs). Count connected components and edges in components where max minus min selected peak is >=0.100 ms using decimal values of printed peaks. This asks whether every pair still passes the original spacing criterion alone. Secondary >=0.200 ms asks about one shared centre with strictly less than 0.100 ms error per observation. Do not rerun proximity or time gates for endpoints.

Find the minimum number of additional edge deletions to satisfy the span rule on the fixed graph, separately at both thresholds. Solve per component by branching on a violating path. Report certified bounds if resource limits prevent exact solution. A single violating fixed component rules out every repair that retains all fixed edges under that rule. Report groups, pooled and omit-one-group sensitivity. Independent graph recount, disjoint-path lower bound, group omissions and threshold boundary checks are diagnostics.

No biological constancy assumption is validated. Peak variation can reflect aspect, channel, resolution or measurement. Do not label violations wrong identities or change the earlier appearance-level estimates.
