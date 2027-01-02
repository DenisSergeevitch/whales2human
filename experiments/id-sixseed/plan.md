# Can both tracks keep an intact six-mark starting sequence?

2026-12-27 · @alitsvin with Codex · exploratory after #3615, aggregate forecast performance already known. Freeze before selecting any histories. Detector prerequisite only. No testing of track assignment or individual identity.

Use #3615 Hatteras outcomes and frozen forecast digests, all nine mixtures in held order. A history ending at original mark index j uses j−5 through j. For each unmixed clip choose exactly two histories sharing no indices (endpoints differ by at least six), maximizing the sum of published P values with exact decimal arithmetic. Ties choose lexicographically earliest ordered endpoint pair. Compare maximizing the sum of binary D with the same tie rule, earliest feasible pair, and top two P without the disjointness constraint. Never inspect intact flags for selection. If infeasible score failure and report.

A clip succeeds when at least one of its two histories remains intact in the mixture. Primary success requires both clips to succeed. Require at least 8/9 successful mixtures and strictly more successes than both D and earliest after every one-mixture omission. Report successes on the first choice alone (higher selected score, earlier on ties), incremental rescues and both histories intact. Also compute a hindsight ceiling over disjoint choices. Do not infer independence from non-overlap.

Independent recount, exact distribution for random disjoint choices conditional on outcomes, stricter separation and selective coverage are diagnostics. No tuning. Unmixed levels and candidate indices are unavailable in ordinary unseparated sound. These are spent clips, distinct recording weeks, one deployment. No claim about whales responding to one another.
