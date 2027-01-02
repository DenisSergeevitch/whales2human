# Does an echo comparison survive matching by day and removing shared calls?

26 December 2026 · @alitsvin · local exploratory sensitivity audit by Codex.
All encounters are reused from [Tenischev #3247](https://github.com/DenisSergeevitch/whales2human/pull/3247), NOAA PIFSC [S2636P](../SOURCES.md#s2636p-pacific-islands-recordings-of-noaa). I saw the published results including encounter deletions and inspected the input schema, duplicate counts and deployment sizes. No independent replication, source labels, listener, forecast, training or response horizon. Similar pulse spacing can occur across animals. Channel and shared calls could explain a pooled contrast even without within-day discrimination.

Use all test-read.csv (814 distinct deployment/clocks) and test-pairs.csv (1090 distinct rows) in [the source directory](https://raw.githubusercontent.com/Tenischev/whales2human/ae8ded941b5e6136cc12d285bbcde3c9bfc27f21/experiments/echo-tells-who/judge.py) at ae8ded941b5e6136cc12d285bbcde3c9bfc27f21. SHA256 respectively
8691212d46da09f020c04518e66339ff10e7132cf37ea95c9cfa9f82cdf5eb9a and
4b417155930de514a1b42879d9d4ee817e68d0fdd4a74231463e668f1e022d6f.
Join zero-based call indices within deployment, reject duplicate unordered pairs. Use the first call's UTC clock date and deployment plus encounter ID. Flag midnight spans. No waveform deduplication possible here.

Reproduce judge.py point scores in lag strata (0.5,5], (5,10], (10,20] seconds.
Rule 2 requires both humps >=3.5, odd/even spacing differences <=.061 ms each and humps at twice spacing >=−9. Compare echo alike for spacing differences <=.101 vs >=.149 ms. Rule 3 requires both steady >=.3 and compares row similarity for alike >=.25 vs <.15. Drop intermediate classes. Count eligible pairs separately from all steady pairs. Within each stratum average strict wins with half ties over positive × negative pairs, combine supported strata with weights np*nn/(np+nn). Show full, each date and deployment and each deletion, counts, unique calls and encounters.

Primary diagnostic compares only disjoint calls in each positive vs negative comparison within deployment, UTC date and lag stratum. Pool surviving comparisons equally within day then days equally. Also show same metric before disjoint restriction and omit each date/deployment. No comparisons means abstention. Report comparisons and contributing days, not independent trials. Expect rule 3 to stay >=.65 and rule 2 below .65 under all deletions, using the original point threshold only. A crossing challenges stability, fewer than two contributing dates or deployments leaves transfer unresolved. No significance or identity inference. Next test requires independent source assignments across sites.
