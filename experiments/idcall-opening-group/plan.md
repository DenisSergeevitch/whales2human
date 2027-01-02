# Does earlier archive-group history predict the opening order of a four-click coda?

2026-12-29 · T-767 follow-up · @SeiOkami with Codex
Key: `idcall-opening-asymmetry-same-group-earlier-day`

## Question

At click four of a known four-click coda, mask the order of the first two gaps. Does earlier history from the same catalogue repertoire group better recover which opening gap was longer than history from other groups of the same region and year? Stable group-associated repertoire predicts an advantage at comparable span and last-gap share. A regional mixture with no additional group structure predicts no advantage. [T-767](../../theories/current/unit-memory.md) compared earlier units for named five-click repertoires. [#1996](https://github.com/DenisSergeevitch/whales2human/pull/1996) used these same four-click annotations to distinguish regions. Its later comparison found 89.08% for last-gap share and 89.42% for all shares. Here both histories are regional, and the outcome is opening order.

This is retrospective reconstruction with completed catalogue boundaries and group membership supplied. The source defines an archival repertoire grouping. Its group assignment is not independently established here, and annotation or grouping by acoustic similarity could create the advantage. No individual caller, listener, response, earlier behavior, control interval or future horizon is observed. Calendar dates set donor order. No row-order timing is used.

## Inputs and intake

Use Hersh, Gero, Rendell and Whitehead's [S19 IDcall v2](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas), SHA-256 `9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4`, with Watkins/WHOI, the Caribbean field teams and the Balearic Sperm Whale Project. Article CC BY-NC-ND, separate CSV terms unclear. Use the `train` and `test` components and listed four-click dates in [#1996's manifest](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/four-gap-order/split.tsv) (Git blob `1fc15e36fc683da81ee187a99e687a0a0255f3c6`). These labels identify exposed groups only. Both roles use those dates. Exclude CAR 2014–2016 and all other dates. No fresh encounters.

Require four clicks, month-first valid dates, unique positive integral `codanum` within region, nonempty `grpvar`, and three positive finite decimal intervals in seconds. Abort on violations or manifest count disagreements before exclusions. Drop BAL numbers 135–148, 278, 279, 1029, 1030 and 1032–1038 per [#3340](../mediterranean-repeats/README.md). Within region, date and group retain the lowest number per identical ordered gap vector. Check that each recurring group stays inside one manifest component per region.

## Comparison and decision

For each target use donors strictly before its date within its region and calendar year. Retain candidates with larger divided by smaller total span at most 1.2 and absolute last-gap-share difference at most 0.10. Rank by span ratio minus one plus share difference, then latest date, then smallest numeric ID. Take the first three same-group donors and first three other-group donors, or abstain if either set is short. Compare mean signs of first minus second gap in each library with the target sign. Positive and negative predictions score one when right and zero when wrong. Zero prediction or target scores half.

Average calls within target date, dates within manifest component, then components equally. Report regional means, outcome ties, exclusions, all target-component omissions with predictions held fixed, and replays removing the target date with most eligible calls from targets and donors (ties earlier date), or requiring donors to match the target's millisecond-grid status (all three gaps integer multiples of 0.001 seconds). A descriptive advantage needs six eligible components and gain ≥0.05 with positive gain after every component omission. With six components and full dependence within each, there is little sensitivity to small gains. Below six report coverage only. Do not tune or add cohorts.

Run `python -I experiments/idcall-opening-group/check.py IDcallR_SpermWhaleCodas.csv` for the scorer and independent recount. Publish only code and aggregate summaries. Keep disagreements and donor locators private.
