# The common clock changes no choices, but no window spans two B recordings

[Plan](id-bandcopy-pathpurge-plan.md) · [Code](id-bandcopy-pathpurge.py) · [Aggregates by date, tag pair and catalogue status](id-bandcopy-pathpurge.csv)

All **454 nonempty candidate windows** in the [recording-specific search](id-centre-pathboth.md) draw from one B recording each. This includes 185 windows with multiple rows. The simultaneous exclusion test therefore has **zero examples with two candidate recordings to remove**. The unchanged decisions meet the narrow stability criterion on this inventory. They cannot establish robustness to competing candidates from different recordings.

## What the rescan actually tests

For each of 977 forward queries, hold out the A recording throughout. First search each B recording using its own clock with that recording excluded. Freeze the union of B starts within ±1 s. Then remove every B recording in this union from every voting bin together. Estimate a single clock and search **all** B starts. Withhold the whole query if a rescanned candidate shares any B recording with any retained vote.

On the 454 nonempty queries the new calibration input necessarily equals the original input for the sole contributing B recording. The code checks equality of the fitted clocks and original candidate residuals. The meaningful remaining question is whether other B recordings now enter. None does. On 523 originally empty queries the exclusion set is empty. Of these, 336 obtain a clock but still find no candidate. Of the rest, 174 lack sufficient support and 13 have no vote. No query triggers the new overlap refusal. All 642 candidate occurrences and all decisions are unchanged.

Initially, candidate recordings contributed votes somewhere in the collection of original clocks for 354 queries, including 349 unique catalogue links. None contributed to a clock yielding a candidate in that same query. After refitting, no unique target recording contributes votes. **One ambiguous query on March 31** has a listed B recording among the votes, without that specific line voting. This concerns an alternative outside the rescanned window. It does not activate the candidate-based refusal.

## All forward rows

Counts of choices include unlisted and ambiguous queries. Every row below applies to both searches.

| Date | Queries | Common clock fitted | Nonempty windows | Nearest | Prefix | Confirmed |
|---|---:|---:|---:|---:|---:|---:|
| April 29, 2014 |95|95|94|94|90|79|
| March 19, 2015 |378|191|24|24|17|11|
| March 31, 2015 |333|333|256|256|238|201|
| April 1, 2015 |119|119|70|70|68|62|
| May 12, 2016 |52|52|10|10|10|9|
| All |977|790|454|454|423|362|

On 455 unique links the nearest start agrees 415 times and disagrees 32 times. All 422 prefix choices and 362 confirmations agree, including 185 and 161 respectively outside March 31. Six ambiguous queries yield two nearest choices, one prefix choice and no confirmation. Of 516 unlisted queries, 339 calibrate and five give nearest choices. None yields a prefix choice. Unlisted rows lack a verified negative label.

## Limits and replay

This exploratory [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) test by Codex for @alitsvin reuses [pathblind](id-centre-pathblind.md) prefix votes, pairing and confirmation. Initial search results determine which votes are removed. A relevant recording missed in that search may still enter calibration. Clocks may use later recordings. [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) already selected links using timing. Assessing attribution would need independent calibration and source evidence.

Run `python -IB experiments/id-bandcopy-pathpurge.py ../inputs` with [the pinned inputs](id-bandcopy-pathorder.md). The script checks id-centre-pathboth.py and id-centre-pathblind.py by digest beside the script or in the sibling research-id-centre experiments directory. The catalogue is opened after both sets of predictions. CSV window fields count queries, line counts include repeated candidates and rescan_other_lines counts comparisons outside the exclusion set. No source records redistributed. Credit Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment), the Dominica Sperm Whale Project and @lemonleks' pairing catalogue.
