# Can the archive compare two returning co-caller rosters?

[T-2736](../../theories/current/vocal-preferences.md) follow-up · [#3051](https://github.com/DenisSergeevitch/whales2human/pull/3051) · @SeiOkami with OpenAI Codex · 25 December 2026 · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/276a2f5b738c2047153e5718be8df6de7174845f/experiments/recheck-returning-caller-company/plan.md)

**The published company panel had 0 of 26 complete comparisons.** The proposed test needed one focal caller with the same two recorded co-caller rosters represented in both years. Three comparisons had three of the four required profiles. The other 23 had two. Neither same-roster nor crossed-roster Hellinger distance could be estimated under the plan.

## Where the comparison runs out of dates

The parent analysis reports 60 overlapping triples for seven focal callers in units F, J and U. Reconstructing those triples gives 772 focal codas on 26 calendar dates in 44 caller-date cells. The parent contrasted three dates at a time and its same-company advantage changed sign when the two comparison dates were constrained to the same year. Here the comparison requires both roster conditions in both years so that crossed and matched links use the same coda profiles. [#3030](https://github.com/DenisSergeevitch/whales2human/pull/3030) held recording support fixed to compare identity assignments. [#2518](https://github.com/DenisSergeevitch/whales2human/pull/2518) compared unit history with disjoint named caller rosters.

| Scope | Candidate comparisons | Two cells | Three cells | Four cells |
| --- | ---: | ---: | ---: | ---: |
| Equal roster sizes, years at least two apart | 26 | 23 | 3 | 0 |
| Any roster sizes, years at least two apart | 63 | 53 | 10 | 0 |
| Equal roster sizes, any distinct years | 34 | 30 | 4 | 0 |
| Any roster sizes, any distinct years | 81 | 68 | 13 | 0 |
| Primary, with five-click focal calls only | 11 | 10 | 1 | 0 |
| Primary, removing all copies of exact repeats | 26 | 23 | 3 | 0 |

Primary candidates comprise 22 in F and four in J. All three comparisons with three cells are in F, spanning two focal callers and two distinct pairs of years. Each of those three compares two singleton co-caller rosters. Each has both rosters in the earlier year and only one in the later year. The scorer's private case report identifies every missing cell and keeps the reused calendar dates visible. These counts describe exact support in this archive. Dropping a date with the roster definition fixed can only reduce cell support, so there is no dominant date that could produce a complete comparison. The prespecified gate stopped estimation before Hellinger scoring.

## What would complete the test?

Record the same focal animal with at least two distinct, documented companion configurations in each year. Observe attendance and activity and independently localize contributors. For this design the missing observation is a later record of the focal repertoire with the other roster in the same later year. The catalogue's roster consists of detected, named contributions at date resolution. It cannot establish who was present, which whale heard a coda or comparable behavior across recordings. The audit resolves which comparison these spent dates can supply. The biological question remains open.

## Replay

Use Python 3.10+ and the standard library. Both programs verify the original [S01 CSV](../../SOURCES.md#s01-dominica-dialogues) digest in the plan. Credit Sharma et al. (2024), Project CETI, Gero and the Dominica Sperm Whale Project for collection and curation. The article is CC BY 4.0. Standalone CSV terms are unspecified and no source rows are distributed.

~~~sh
python -I experiments/recheck-returning-caller-company/score.py DominicaCodas.csv
python -I experiments/recheck-returning-caller-company/check.py DominicaCodas.csv
~~~

The scripts print identical JSON for this input, including occupancy by unit, 0 of 26 complete primary comparisons and the verdict `no_crossed_support`. Codex wrote both implementations. The check independently reconstructs the parent triples and enumerates the roster × year cells from observed focal dates. Add `--cases` followed by a private output path to the scorer for the per-case support and abstention audit.
