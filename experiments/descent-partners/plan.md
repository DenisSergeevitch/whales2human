# How often could a matched partner reveal a cue on descent?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit, before calculation

[Strangers (T-1930)](../../theories/current/strangers.md) kept the first hunting clock and its two replays share Dominica days 119, 061, 078, 090 and 091 with our [closest forecast (#3380)](../../theories/failed/descent-click-forecast.md), whose eight dates we reuse in full. If the **recent** minute carries a signal beyond a shared dive schedule, a positive association planted within the same group, depth class and **preceding** activity should be detectable after exchanging recent cues among those dives.

[Common rest endings](../../theories/failed/stay-in-step.md) and [shared starts](../../theories/current/shared-start-bounds.md) motivate preserving phase and challenging copies. The [chance guide](../../theories/current/chance-summary.md) asks how many scores a shuffle can change. [#4217](https://github.com/DenisSergeevitch/whales2human/pull/4217) moves slow bouts among passive recordings. Here the control exchanges binary partner observations at a fixed descent landmark. This checks an exact test on catalogue entries, separate from the ridge forecasts of #3380. It uses no lone-date tags of T-1930, new animals, split, fit or reserved sample.

## Fixed roster

I read the published outcomes, depth support and five changes of activity. Use only [output.txt](../descent-click-forecast/output.txt) at 5c92d365ae, SHA-256 d297c804d39ca7e93aab8a299db50e08d1d9be8d2f0d2b7ced1237de0991c4f0. Read active and zero success fractions from the first (shift 0) raw and deleted tables separately. Take shallow zero, shallow active (always 0), deep zero, deep active and the number differing from the earlier flag from the final table. Stop on any mismatch. No individual row reconstruction from recordings.

Use the [original roster, clocks, wear intervals, exclusions and matching rule](../descent-click-forecast/plan.md) unchanged. Groups are 2014-04-16 (106ab), 04-24 (114ab), 04-29 (119ab), 2015-03-02 (061abc), 03-19 (078abc), 03-31 with 04-01 (090abc and 091ab across midnight), 04-10 (100ab). All S01/S19A views stay with these dates. Some wearers recur. Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2 pressure (CC BY 4.0) with skips censored on 091a and 078c and pressure faults masked. Marques et al., DSWP and tag teams [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists (terms unclear, aggregates only). Keep the original counts including possible rapid runs to audit the listed indicator. No buzz classification. No sonar tags from the fault list here.

B is descending at its first whole second t at ≥50 m since ≤10 m, deeper than 30 s earlier and with no B mark in [t−130,t). A is the deepest eligible other tag at t−10. Deep means >50 m then. Recent means ≥20 A marks in [t−70,t−10) versus zero, earlier means ≥20 in [t−130,t−70) versus fewer. The endpoint is 11 consecutive B marks spanning ≤30 s in [t,t+180), also scored with matching quartets removed. Of 120 crossings, 4 lacked history, 2 had prior marks, 26 lacked A, 1 had intermediate activity and 1 lacked follow-up. Keep all 86 scored opportunities. The 10 s buffer assumes at most 5 s each for clock and travel. No proof of direct paths, separate sources, hearing, silence or attachment beyond the wear card. Echoes and missed marks could reverse apparent order. No identified listener claim.

## Exact comparison

For each group and list enumerate every integer allocation compatible with those count margins alone. If s shallow and d deep zero rows have z successes together, deep successes run from max(0,z−s) to min(z,d). In each of four deep cells (active success, active miss, zero success, zero miss) choose 0 through its count to disagree with the recent flag. The remaining disagreements must fit the s shallow rows. Their outcome split is immaterial as no shallow recent flag can move under depth matching. Take the Cartesian product across groups. Report extrema, never an average over completions. No assumption that the two lists attain their extrema together or that other published statistics allow every completion.

At each fixed B trigger, assign A's recent indicator without replacement among slots sharing

1. group, A depth class and earlier flag (primary),
2. group and A depth class (break preceding activity),
3. group only (break depth too).

Include unchanged assignments for exact ranks. Only discordant exchanges create a different cue. Keep every B outcome in place. These preserve the relative clock of the windows and group, not exact hour, tag, speed or continuous depth. Within each primary stratum assume uniform assignments independently across strata under no link. This is a declared world. Shared prey, repeated tags or unmeasured phase could violate it.

Score T = number of active successes, one vote per descent. In a block with n rows, a active and h successes, k active successes have C(h,k) C(n−h,a−k) assignments over all feasible k. Multiply across blocks and add counts at equal T. Reject for a positive link when the inclusive upper tail at observed T under the chosen comparison is ≤1/20. Keep ties and constant scores, including groups with no exchange. Count groups and rows in blocks with both cues and separately those also having both outcomes. Show the observed tail range, per-group support and an extremal example. Repeat omitting the largest group (31 March with 1 April) and the most disagreements (2 March) separately.

### What could this study detect?

Evaluate each cutoff on the **same** primary assignments, weighting by r^T and normalizing within completion. r=1 tests false alarms under the shared schedule. r=2 and 4 plant a doubling and quadrupling of conditional odds of a listed start for an active versus empty minute (at even baseline odds, 1/2 to 2/3 and 4/5 before conditioning). This is a strong positive control at the scoring stage. No detector, raw sound, causal or population power claim. Calculate exact probabilities, no Monte Carlo. Also give the best level-.05 recovery for the primary comparison by spending leftover size at the next tied T by randomization, including flat tables. Likelihood ratios increase with T, so this bounds every test of that size conditional on these margins under this plant.

I expect the primary test to control size but miss even the quadrupling. Require ≤5% false alarms and ≥80% recovery at 4 in every completion on both lists to recommend a comparison in this world. A maximum below 80% even with randomization rules out that target for the primary design. Otherwise distinguish uncertainty from failure. A false alarm above 5% in any completion defeats a guarantee for that shortcut. Check the key bounds independently by counting subsets and combining groups another way. No Listener check can change.

Replay from root with Python standard library, no manual data entry by the reader.

    python3 -I experiments/descent-partners/score.py
    python3 -I experiments/descent-partners/check.py
