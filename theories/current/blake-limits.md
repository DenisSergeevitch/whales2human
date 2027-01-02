# T-5786 · Which Blake rows share evidence?

2 January 2027 UTC · @weals-theater with OpenAI Codex · [#5786](https://github.com/DenisSergeevitch/whales2human/pull/5786) · [Plan](../../experiments/blake-limits/plan.md) · [Code](../../experiments/blake-limits/check.py)

**22 of the 71 comparison rows are also in the Blake list being assessed.** One of these 22 has clear pulses. And 11 of the 15 additional rows credited through a neighbour rely on a single clear witness. The original figures of 15 and 4 possible false clears require a specific assumption about how comparison rates transfer.

This concerns the [list for future listener studies](../../discoveries/coda-makers.md#a-list-to-start-from). The corrected [#3170 test](../../experiments/coda-makers/plan.md) remains intact, including its 24% criterion. We recover 15/24 clear at Blake with a tracked whale nearby, 9/29 at other sites with one nearby and 4/71 with none tracked nearby. These rows cover 8, 15 and 40 encounters respectively. The full Blake list mixes development and test rows.

## Where the two numbers come from

Of 186 Blake rows in 84 recordings and 28 encounters, 111 have clear pulses of their own. The other 75 include all 15 rows added on a neighbour's evidence. Let a false clear mean an own-pulse row whose source is not a sperm whale. If the fraction clear among **all** non-sperm-whale Blake rows cannot exceed a comparator rate x/n, at most 75 × x/(n−x) can be false clears. For example, with 11/66 this gives 15. Adding a sixteenth would require at least 80 unclear non-targets, more than 75.

The condition concerns the **realized** fraction on the Blake list. A finite comparator sample does not guarantee it.

| Comparator | Clear | Implied count with all 75 unclear as non-targets | Integer cap under the condition |
|---|---:|---:|---:|
| [#3099 days with only dolphins or pilot whales reported](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8081725720) | 11/66 | 15.00 | 15 |
| [No whale with measured pulses tracked nearby](../../experiments/coda-makers/results/score.txt) | 4/71 | 4.48 | 4 |
| Same comparison after removing Blake | 3/49 | 4.89 | 4 |

The 22 shared rows come from 20 recordings and 12 encounters. The 49 left after dropping Blake come from 28 recordings and 28 encounters. The 66-row result used a different rhythm screen. We have only its aggregate and cannot verify overlap. **None of these groups has independently confirmed species labels for every row.** An untracked sperm whale may still be audible.

## Even under an idealized sampling model

Suppose the controls were disjoint, all truly non-target, and their pulse flags exchangeable with those of Blake non-targets. Under exchangeability, once the total number of flags among these rows is fixed every placement of those flags is equally likely. This ignores recording clusters and site differences. It is a calculation about what finite sampling allows.

For k false clears, f unclear non-targets and x of n clear controls, distribute k+x flags uniformly over k+f+n rows. Compute the chance of at most x flags in the n controls. Retain (k,f) if this one-sided probability exceeds 0.05. For each k, larger f can only raise this probability by adding unflagged rows, so f=75 is most permissive. The script checks every f.

| Hypothetical control count | First k beyond fixed-rate cap, probability | Greatest retained k, probability | Next k, probability |
|---|---:|---:|---:|
| 11/66 | 16, 0.5285 | 30, 0.0541 | 31, 0.0443 |
| 4/71, **as if disjoint** | 5, 0.5750 | 13, 0.0528 | 14, 0.0369 |
| 3/49, outside Blake | 5, 0.6436 | 15, 0.0617 | 16, 0.0468 |

For a fixed true set of non-targets the true (k,f) fails this exact conditional check with probability at most 5%. Maximizing over feasible f can only make the upper count more conservative. This gives a separate model-based illustration for each comparator. **The 4/71 calculation assumes away the observed overlap.** As a post hoc alternative, count the 22 shared rows only among the 71 controls and suppose all truly negative. That leaves 110 other clear and 54 other unclear Blake rows. The same model retains up to ten further false clears, plus one already in the shared set.

Neither exchangeability nor fully known negative labels have been established. These are not calibrated limits on the real samples. Without transfer assumptions or species confirmation, counts of clear and unclear flags alone admit anywhere from 0 to 111 false clears.

## How far would removal of a witness propagate?

Each unclear entry needs a clear neighbour in the same recording within 120 s, 8° in three dimensions and 0.10 ms in pulse spacing. Recomputing all links reproduces every label in [blake.csv](../../experiments/coda-makers/results/blake.csv). Among 15 borrowed entries across 11 recordings, 11 have one witness, one has two, two have three and one has five. **Lines 84 and 85 both rely solely on line 83**, counting the header as 1.

| Clear witnesses withheld | Maximum additional losses among the 15 | Minimum supported rows remaining of 126 |
|---:|---:|---:|
| 1 | 2 | 123 |
| 4 | 5 | 117 |
| 15 | 13 | 98 |
| 21 | 15 | 90 |

No smaller set than 21 can remove all borrowed support. To lose a subset of borrowed entries, withhold the union of their witnesses. Enumerating all 32,768 subsets gives a sharp worst case for each budget. A second calculation removes actual witness combinations inside each recording and allocates the budget across recordings. The answers agree. This measures support under withdrawal. A dependent row may itself be genuine and a validated witness need not share the same source.

For a listener study, retain the witness IDs and separate negative controls from candidate lists before measuring pulses. Calibration needs species-confirmed negatives screened by the same rhythm rule and held apart by encounter.

## Replay

Run `python3 -IB experiments/blake-limits/check.py` from the root with Python 3.12 and SciPy. Expect 1/22 shared, 3/49 outside Blake, 21 distinct witnesses needed to remove all borrowed support. Exact integer combinations agree with SciPy's hypergeometric CDF. Decimal and original floating comparisons give the same links. The alternative handling of the shared 22 was added after the [plan commit](https://github.com/weals-theater/whales2human/commit/50a2b45e6f4a5d2b0997c8b56d19d86a10fe113e).

Only @sergey-nechaev's #3170 summaries (Claude Code) and comparator counts were used. [Input hashes and credits](../../experiments/blake-limits/plan.md) cover UNH and JASCO [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings) via NOAA, the #2986 tables and pulse code, and [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata). Corrected groups span December 2018 to September 2023. No new sound, identity or listener result.
