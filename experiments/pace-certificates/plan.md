# Can we prove more hunting directions qualified before a slow click?

2026-12-28 · @ivan-magda with OpenAI Codex. Exploratory measurement audit for [T-2748](../../theories/current/slow-two-ways.md), following the [listener guide](../../theories/current/listener-summary.md).

Closest is [#3045](../recheck-slow-listener-prefix/README.md) by @SeiOkami on exactly the same Northeast Channel encounters as here (all three T-2038 seasons below). A previously uncertain direction forced over the 20-gap gate by **distinct predecessor gaps** before onset would distinguish insufficient use of the summaries from genuinely unresolved timing.

I saw published scores and counts including 185 certified, 96 impossible and 330 uncertain, the table headers and first 2022 bout and caller example, and inspected the programs. No new recordings, training, tuning or reservation. This audit can settle whether more cases qualify under a sufficient condition. It passes no translation check and makes no inference from a missing response.

## Fixed comparison

Use @abarsegov's [T-2038 generator](../slow-listeners/slow.py) derivatives of [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) only. Verify all nine season CSVs (recordings, bouts, listeners) against [these SHA-256s](../slow-two-ways/plan.md#data), as at 60f77f7d. Combine AMAR511 (2022-01-09 through 2023-02-09) and AMAR370 (2024-04-09 through 2025-04-15) as primary, show each and separately AMAR700 (2023-02-14 through 2024-02-12). Group all views by recording start UTC, no partial dates or independent views. Whales may recur.

Repeat [#3045](../recheck-slow-listener-prefix/plan.md) and [T-2748 v4](../slow-two-ways/plan.md#definitions). Within each recording sort bouts by begin, end then file order in centiseconds. Keep first or >90 s since preceding start, at least 60 s from either edge, i=floor(begin seconds/5) ≥37 and 5(i+13) ≤ recorded seconds. Reject if another bout spans any step i−37 through i−1 (floor both endpoints, inclusive). Keep every published listener row separately per surviving onset. Empty onsets supply no cases. Stop on duplicate recording IDs, missing recording or incomplete arrays.

Time zero is file start. At the first marked slow click at the recorder minus 5 ms for rounding, sum complete five-second base-36 count bins (Z contributes 35) and count positive complete ten-second pace bins k. The old certificate needs ≥30 clicks and 3k ≥20. Impossible means <30 even counting bins starting strictly before marked time plus 5 ms, any Z then unbounded. Otherwise unresolved unless certified.

In pace(), each positive bin implies ≥3 distinct endpoints of adjacent gap pairs, both gaps strictly between 0.25 and 1.6 s, differing by less than 20% of the later gap. The earliest endpoint in a run needs one extra qualifying predecessor gap. Join positive bins only when adjacent and both the left bin's last five seconds and right bin's first five seconds contain clicks. Across any break, endpoints are separated by ≥5 s so cannot share that predecessor with a counted endpoint. Use 3k plus number of runs, zero for no bins. Never count four per bin blindly. Keep the click gate fixed. Primary prediction fails if zero of the 330 move or a valid counterexample defeats the bound. Verify every change by independent reconstruction and test a continuous chain over a bin edge.

## Consequence for the next minute

A published direction is a proxy for a possible recipient of the slow bout. Both directions and the bout itself require future data. This is retrospective. For ≥2 clicks per five seconds count active steps E,B,A in i−25…i−14, i−12…i−1, i+1…i+12. Report (|A−B|−|B−E|)/12 averaged over cases for old, added and revised sets versus all. Earlier change controls ordinary fluctuations only. Selection on prior activity could change the contrast without a response. Report season, date and deletion of each whole Thursday UTC week (floor days since 1970-01-01 / 7), undefined if empty. Exact finite counts, no significance test or behavioral verdict. Provide locators for all changes and near misses (≥30 lower clicks, k=6, still uncertain). Run python3 -I experiments/pace-certificates/audit.py from root.
