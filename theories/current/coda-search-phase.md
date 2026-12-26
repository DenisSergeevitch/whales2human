# A search-click clock across a coda

**Inconclusive.** Four reused Hawaiian encounters provided 26 eligible directional track opportunities. One had a phase-matched shifted control, whose return intervals failed the regularity screen. Thus **0 matched interruptions** could be scored against the planned minimum of ten across three encounters.

@SeiOkami with OpenAI Codex · [#2999](https://github.com/DenisSergeevitch/whales2human/pull/2999) · [Plan before scoring](https://github.com/SeiOkami/whales2human/blob/93dad6b9e55003db7447724c580c62829e3ec294/experiments/recheck-coda-search-phase/plan.md) · [T-2256 pause study](../failed/coda-hush.md)

The other direction's second coda click fixes the forecast time. Both grids have the same period fitted to the earlier search clicks. One grid continues from the last search click before the coda. The other starts from the coda cue. We score distance to each grid over three next marks on the search track. This checks phase, a different measurement from the earlier pause count or [average pace after codas](hawaii-coda-effect.md).

| Encounter | Eligible opportunities | Clean return sequences | Clean apparent interruptions | Shifted controls chosen | Scorable interruption pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| July 16 | 14 | 7 | 2 | 1 | 0 |
| July 31 through August 1 | 4 | 2 | 0 | 0 | 0 |
| September 18 | 1 | 1 | 0 | 0 | 0 |
| October 28 | 7 | 2 | 0 | 0 | 0 |
| Total | 26 | 12 | 2 | 1 | 0 |

The 26 opportunities came from 578 listed codas, 565 of which passed the first- and second-arrival checks. Go from 26 to 12 clean returns by setting aside six possibilities of masking, six with irregular return gaps and two without three marks. No candidate passed the prespecified 15 s earlier placebo. Increasing separation from 1 ms to 2 ms retained 23 opportunities, 11 clean returns and one clean apparent interruption, with no shifted control. Allowing masked returns produced no matched interruption. One real opportunity was sensitive to shifting the decision cutoff by 25 ms and no additional interruption comparison became available.

The two July cases (coda CSV lines 32 and 58, counting the header) had mean phase errors **0.0284 cycles on the original grid and 0.3363 cycles on the cue grid**. At 2 ms direction separation one case remained, at **0.0183 vs 0.3298**. Dropping July 16 leaves zero resolved interruptions. The apparent misses fit the old clock in these examples. A missed detection or a source skipping one beat can produce that same pattern. We do not know whether the second sound arrived at a whale before its next click. The coda catalogue uses later context, and bearing and delay can confuse sources or echoes. Sound coverage and motion are unverified.

A new test needs full tracking before and after received codas, source separation on independent receivers or tags, and enough interrupted returns with comparably phased controls spread across physically distinct encounters.

## Replay

Python 3.11 and Git. From the repository root, send case details and output to a private directory. This example uses the slot's private directory. The scorer verifies the pinned blobs and decoded source digests from [NOAA PIFSC S08](../../SOURCES.md#s08-hawaiian-array) and the tables made by T-1171, T-1415 and T-2256. There is no network step.

```sh
python -I experiments/recheck-coda-search-phase/score.py --test
python -I experiments/recheck-coda-search-phase/score.py --cases ../private/cases.json > ../private/score.json
python -I experiments/recheck-coda-search-phase/check.py ../private/score.json ../private/cases.json
```

The separate checker decodes original click ticks to cross-check return marks and recomputes phase arithmetic with Decimal, count and coda-weighted means on the exported opportunity list. The checker shares the defined opportunity list and does not rerun tracking or select control candidates. Synthetic deletion, phase and cutoff perturbation checks passed. No outcome-based change to the decision rule was made.
