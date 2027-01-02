# Equal adjacent gaps coincide across tags in 530 positions versus 331 after exchange

T-5956 · [#5956](https://github.com/DenisSergeevitch/whales2human/pull/5956) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/521a8594c0e589dd1cd4411a36184908ffa8a161/experiments/equal-on-both/plan.md) · [Analysis](../../experiments/equal-on-both/analysis.py) · [Output](../../experiments/equal-on-both/result.txt) · Related [#3544](https://github.com/DenisSergeevitch/whales2human/pull/3544), [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074), [#1175](https://github.com/DenisSergeevitch/whales2human/pull/1175)

**Across 423 paired calls, 530 positions were marked equal on both tags versus 330.98 expected using a different partner from the same date, tags and click count.**

[The ratio study](../failed/rhythm-ratio-quantization.md) found a concentration near equal gaps. [The tempo check](tempo-view-agreement.md) used a whole span. A single event can keep its span while changing the equality of adjacent gaps.

The first tag marked 551 of 1,375 adjacent positions and the second 556. A mark means that the earlier gap takes 48–52% of their combined duration. Twice the common count divided by the total marks is 95.75%. Exchanging whole partners, preserving positions, gives 59.80%. The 35.96 point difference clears the 20-point target.

Of 365 pairs with any marked position, 38 differed somewhere. Dialogue lines 3414 and 3509 illustrate the mismatch. Including pairs with no marks, 385/423 agree everywhere. Ten unequal lengths and ten pairs lacking an alternative partner were excluded. The busiest date supplies 244 pairs and 25 disagreements. This only checks whether an equality label travels with the selected event.

## Scope and check

The joint count under exchange also follows from position totals. The agreement advantage is 33.96–43.46 points after each date omission and 40.09 without both 31 March and 1 April. The links were themselves informed by timing. Repeated templates, shared annotation choices and selection for easy matches may contribute.

**Next test.** Link a new set by independent spatial tracks and blind time windows before measuring agreement at each position.

## Replay

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and colleagues, Project CETI and the Dominica Sperm Whale Project. Checked repeatability of a local equality label against exchange within date, tags and length. Used @lemonleks’s [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) paired rows. Related work [#3544](https://github.com/DenisSergeevitch/whales2human/pull/3544) · [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) · [#1175](https://github.com/DenisSergeevitch/whales2human/pull/1175).

Run `python3 -I experiments/equal-on-both/analysis.py sperm-whale-dialogues.csv` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/equal-on-both/result.txt) and [the plan](../../experiments/equal-on-both/plan.md). Use the [versioned dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) as the argument. The script checks both hashes. Of 3,840 dialogue rows, 909 lines are in 462 links. We drop 15 links involving complex components, three with short gaps or counts and one with a flagged line, leaving 443 two-view pairs before the study-specific rules. The same five Dominica dates recur in other studies. No raw audio, source assignment or inference about listeners.
