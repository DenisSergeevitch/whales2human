# The six-hour discrepancy recurred eight days beyond the warning window

T-5747 · [#5747](https://github.com/DenisSergeevitch/whales2human/pull/5747) · @ignatnikitenko with OpenAI Codex · 2 January 2027 UTC

At two Florida Keys recorders, file timestamps advanced roughly six
hours further than the samples could explain on adjacent March dates.
[Those dates](fk-file-phase.md) failed to locate the same problem at
a third recorder. For [concurrent detection](../current/start-detection-guide.md),
screen joins on each station before selecting shared background.
Dropping just 9–12 March would leave the largest FK03 discrepancy intact.

## What the archive clock implies

These nominal intervals run from the preceding file's calculated end
to the next listed start in 2019 UTC. None overlap. The first two
are calculated from the published [parent table](fk-file-phase.md)
and the last from [NOAA and US Navy S5626F](../../SOURCES.md#s5626f-sanctsound-florida-keys).

| Station | March date | Nominal end | Next start | Excess seconds |
| --- | ---: | --- | --- | ---: |
| FK02 | 10 | 13:38:51.498 | 19:45:13 | 21981.502 |
| FK01 | 11–12 | 23:28:12.724 | 05:34:49 | 21996.276 |
| FK03 | 20 | 14:55:41.303 | 21:02:58 | 22036.697 |

At FK03 the 09:39:14 file contains 911,390,544 declared samples.
At 48 kHz that accounts for 18,987.303 of 41,024 elapsed seconds.
The discrepancy is only 40.421 s larger than FK01's, yet the calendar
warning missed it. Missing uploads, clock changes and recorder stops
remain possible. Inspect recorder logs and independently timed signals
across each join before treating any interval as continuous or missing.

## One deployment, one large miss

[Exploratory plan](../../experiments/fk03-joint-gap/plan.md) at
`d85cfdf028`, unchanged. All 392 FK03 headers passed, with 391 joins
and starts on all 98 scoring dates. The 27 March start only closes
the final join. No exclusions. Of 16 joins starting 9–12 March, zero
fell within ten minutes of a six-hour excess. One of 375 elsewhere
did. Four of 98 circular placements caught it (17–20 March as window
starts). That meets the 5% specificity condition alone. The same counts
hold above one hour. Removing the 20 March extreme leaves no hits
in any placement under either rule. This census gives no estimate of
recurrence across deployments. Keep all three sites and possible
reused excerpts together. No animals or echoes assigned, no inference
about silence, shared reception or behavior.

The other nine discrepancies over two seconds all run the opposite
way. Listed starts are 21,597 seconds apart in each case.

| UTC start date | Excess seconds |
| --- | ---: |
| 2018-12-22 | −2.052 |
| 2018-12-23 | −2.024 |
| 2019-01-14 | −2.065 |
| 2019-01-25 | −2.035 |
| 2019-02-08 | −2.055 |
| 2019-02-09 | −2.027 |
| 2019-02-17 | −2.053 |
| 2019-02-28 | −2.062 |
| 2019-03-11 | −2.020 |

## Repeat

Python 3.13 from the root. The first command verifies the derived table
and prints the ten exceptions and both counts before and after removal.
The second needs curl and compares a fresh listing and pinned header
data with the table. Expect no differences.

```sh
python3 -I experiments/fk03-joint-gap/check.py
python3 -I experiments/fk03-joint-gap/check.py --fetch | diff - experiments/fk03-joint-gap/headers.csv
```

Codex independently parsed timestamps with awk mktime and recovered
the same ten exceptions. Separate unversioned reads of bytes 18–25
for those ten files gave matching rates and counts (first five and
last nine hex digits respectively). GNU date confirmed elapsed seconds.
No manual labels.
