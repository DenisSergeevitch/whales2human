# At a buzz start, will another follow within 30 seconds?

@Oyshoboy · 2026-12-21 · exploratory [shared rhythm](../theories/current/shared-rhythm.md).
Seen reports including individual T-127 gaps and clock corrections, schemas and code,
no new aligned outcomes. Same spent Norwegian groups. Unlike
[#368](https://github.com/DenisSergeevitch/whales2human/pull/368) after a gap,
[#127](https://github.com/DenisSergeevitch/whales2human/pull/127) at an end and
[#175](https://github.com/DenisSergeevitch/whales2human/pull/175) and
[#363](https://github.com/DenisSergeevitch/whales2human/pull/363) after a minute,
start the clock at the first B onset t after >30 s without a start.
Predict any further audited B start in (t,t+30], including within-minute repeats.
No duration available at t. Count same-bin hits separately.

Use [S101B](../SOURCES.md#s101b-buzz-tables) btab all audited starts and
[S148M](../SOURCES.md#s148m-norwegian-minute-records) mtab at ledger hashes.
Verify T-127 origins by UTC minus elapsed and exact counts in every used minute.
Train on 199a/b/c (A next cyclic letter), test once on 182 and 186 separately,
both directions, full deployments. Require known matched minutes B [−180,+30],
A [−330,0), previous complete minute depths and fluke rates both. Coverage
is retrospective QC only. Require >30 s between retained anchors across roles
per deployment (earliest first). Screen identical onsets and audit overlaps,
short gaps and cross-tag near ties. Assume focal labels and instantaneous start
recognition, no proof of arrival. Shared prey and phase may mimic coupling.

Baseline probability = (hits+1)/32 among 30 nearest training anchors by L1
distance on B start count last 180 s, last lag capped at 180 /60, both depths
/200 m and fluke rates /10, A presence in [−150,−30). Break ties chronologically.
Add .10 capped at one only for >=2 A starts there. Compare Brier savings
by date with identical boosts using A windows shifted earlier 60,120,180 s,
and clock perturbations ±10 s (same rows, require A coverage to −340).
Support per test date >=30 anchors, >=8 clusters and >=8 nonclusters,
>=5 hits and misses overall. Below support inconclusive. Otherwise require
>=.002 saving both days, positive under both perturbations and beating
every earlier shift each day. Primary shortfall retires rule, control failure
alone inconclusive. Report date range and each alone, no event-level inference.
Run python -I experiments/doublets.py buzz.zip minute.Rd for exclusions,
counts, scores and all predictions. Independently recount hits and clusters.
