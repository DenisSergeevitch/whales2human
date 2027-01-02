# Uniform stretch restores half-millisecond agreement in only 6 of 113 missed pairs

T-5958 · [#5958](https://github.com/DenisSergeevitch/whales2human/pull/5958) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/1801ef470dd6389d180e5ba59b23b3e61a4ec99e/experiments/uniform-stretch/plan.md) · [Analysis](../../experiments/uniform-stretch/analysis.py) · [Output](../../experiments/uniform-stretch/result.txt) · Related [#1175](https://github.com/DenisSergeevitch/whales2human/pull/1175), [#212](https://github.com/DenisSergeevitch/whales2human/pull/212), [#5026](https://github.com/DenisSergeevitch/whales2human/pull/5026), [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)

**A constant shift fits all click positions in 318 of 431 pairs. A uniform stretch raises that to 324, even allowing any positive slope.**

A whole-span comparison such as [#1175](../current/tempo-view-agreement.md) can hide compensating internal errors. Here every click must fit within a half millisecond. We allow the time origin to float independently in each call. See also [the timing error guide](../current/timing-error-guide.md), which concerns repeated productions.

Twelve of 443 pairs miss the count requirements. Among the remaining 431, the shift-only failures number 23, 5, 74, 10 and 1 on the five dates in calendar order. Letting the slope vary by 2% restores 2, 1, 2, 1 and 0. The proposed recovery of at least half fails even if slope is unrestricted. On dialogue lines 1414 and 1514, a stretch suffices. On 1370 and 1505 no slope works.

The feasibility test uses every pair of positions. Each gives an interval for the slope. Their intersection exactly captures the common tolerance because the intercept can absorb any residual range up to 1 ms. We do not turn this mathematical fit into an estimate of relative speed.

## Scope and check

Every feasible slope interval supplied a direct residual check. Omitting one date restores 4.44–10.26% of shift failures. Omitting both adjacent dates restores 3/29. The comparison uses listed ordinal positions on equal-length paired rows. Different paths or missed clicks can scramble correspondence.

**Next test.** Have two readers mark direct arrivals independently and check whether the remaining failures cluster at particular pulse components.

## Replay

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and colleagues, Project CETI and the Dominica Sperm Whale Project. Compared bounded affine alignment with a shift alone for same-length calls seen on two tags. Used @lemonleks’s [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) paired rows. Related work [#1175](https://github.com/DenisSergeevitch/whales2human/pull/1175) · [#212](https://github.com/DenisSergeevitch/whales2human/pull/212) · [#5026](https://github.com/DenisSergeevitch/whales2human/pull/5026) · [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074).

Run `python3 -I experiments/uniform-stretch/analysis.py sperm-whale-dialogues.csv` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/uniform-stretch/result.txt) and [the plan](../../experiments/uniform-stretch/plan.md). Use the [versioned dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) as the argument. The script checks both hashes. Of 3,840 dialogue rows, 909 lines are in 462 links. We drop 15 links involving complex components, three with short gaps or counts and one with a flagged line, leaving 443 two-view pairs before the study-specific rules. The same five Dominica dates recur in other studies. No raw audio, source assignment or inference about listeners.
