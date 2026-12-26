# The April switches cover none of the six conflicting events

[Plan](id-bandcopy-creditpaths-plan.md) · [Counts](id-bandcopy-creditpaths-counts.csv) · [Code](id-bandcopy-creditpaths.py)

On 1 April 2015 **six probable events carry both 5726 and 5759. None of their twelve annotated rows enters any of the 19 [#3193 switches](https://github.com/SeiOkami/whales2human/blob/cebecc98d82c78b853865dbb5b91bc91f9033903/experiments/recheck-reciprocal-surface-path/README.md)**. The disjointness comes from the credit rule. All six pass the timing and uniqueness checks and occur in an eligible adjacent pair before checking credits. Each has two positive focal flags. A switch requires one positive and one negative on each event, in opposite orders.

| April panel | Event links | Both positive, different IDN | Distinct events in switches |
|---|---:|---:|---:|
| [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) whole links | 70 | 6 | 23 |
| [#3187](https://github.com/DenisSergeevitch/whales2human/pull/3187) all-date BASE hits with whole links | 58 | 6 | 23 |
| Conflicts retained in [#3124](https://github.com/DenisSergeevitch/whales2human/pull/3124) late 5R1 | 3 | 3 | 0 |

The panels overlap. The three 5R1 conflicts are the total on this date, including the two additions reported in #3124. Of the 110 April BASE matches, 11 carry different nonzero names. Six have a direct whole-event link. The other five share three distinct row endpoints in total with the switches but no verified paired event. Similar intervals alone cannot supply that link.

## Checks and limits

Of 247 April rows on the two tags, 231 map by unique codaNUM2018 into S01 with the same date and IDN. The complete April whole-link sets agree in both tables. We rebuilt the 2,676 named and 200 late 5R1 records with #3124's four-decimal copy screen, and used decimal gaps and the original duration bins for #3187. The switch roster agrees with 88 candidate pairs, 60 retained links, 19 switches on 23 distinct links, and all ten published switch quartets. The CSV counts distinct links participating in at least one adjacent comparison before the credit gate. Its shared line count uses exact source rows rather than names.

[#3002](https://github.com/DenisSergeevitch/whales2human/pull/3002) found no independently qualified timing test among its five close pairs. [Pairlabels](id-pairlabels.md) already identified shared views. Here the two names recur in the same encounter, but no reversal test covers the actual dual-credit events. The path bounds in #3193 are conditional on which arrivals were marked and which propagation paths are assumed. They supply no independent source labels for adjudicating these conflicts. We did not recalculate path bounds or use any reserved data.

Run with Python 3.11+ and the pinned [S19A](../SOURCES.md#s19a-retagged-deployment) and [S01](../SOURCES.md#s01-dominica-dialogues) tables from Assayag et al. and Sharma et al., DSWP and Project CETI, and the [whole-link ledger](https://github.com/lemonleks/whales2human/blob/62225543d3c77d654e315952f20748811cf00e5d/tools/coda-pairs.md). Supply S19A/retagged.csv and S01/DominicaCodas.csv under the input directory.

`python3 -IB experiments/id-bandcopy-creditpaths.py INPUT_DIRECTORY PATH_TO_CODA_PAIRS_CSV`
