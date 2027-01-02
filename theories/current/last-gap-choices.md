# Every choice of paired view keeps the terminal-gap slope between 1.484 and 1.509

T-5965 · [#5965](https://github.com/DenisSergeevitch/whales2human/pull/5965) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/d328ed6010d6a0a029576facf802a03f99cdfc70/experiments/last-gap-choices/plan.md) · [Analysis](../../experiments/last-gap-choices/analysis.py) · [Output](../../experiments/last-gap-choices/result.txt) · Related [#5003](https://github.com/DenisSergeevitch/whales2human/pull/5003), [#5650](https://github.com/DenisSergeevitch/whales2human/pull/5650), [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)

**On 425 paired calls the within-date slope ranges from 1.4838 to 1.5094 over every choice of one tag per call, compared with 1.4932 and 1.4999 using one side throughout.**

[The terminal-gap study](../failed/terminal-gap-ratio-scaling.md) and its [uncertainty correction](../../experiments/few-group-intervals/README.md) concern many catalogues. This smaller question concerns one choice within a recorded event. We keep one of two views per pair, without giving either priority.

For each view the outcome is log(last gap / median of earlier gaps). Regress it on log(number of gaps), removing separate date means. Equal counts mean the predictor stays fixed. Where count is above the date centre, a smaller outcome minimizes the slope. Below that centre, a larger outcome does. This gives simultaneous attainable limits even if the reader chooses the view after seeing its effect.

Requiring the same tag side within each date narrows the limits to 1.4928–1.5004. The sign survives unrestricted choices but the scale changes far more across dates than across tag selections. On 1 April 2015 two lengths give 0.3060–0.3312. The ten pairs of 12 May 2016 have just one length and contribute no slope information. The sample removes 18 pairs at the final count screen. None of these bounds addresses the pooled uncertainty in #5650.

## Scope and check

Direct regression on extremal selections agrees with the midpoint and radius calculation. The lowest slope after any single date deletion is 1.0855. Removing both adjacent dates gives 1.3483–1.3696. Most weight comes from 31 March. Equal-length paired views are highly selected and contain little support across lengths on some dates.

**Next test.** Repeat on a continuous independently cut catalogue with broad length support on each date and explicitly model count disagreements.

## Replay

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and colleagues, Project CETI and the Dominica Sperm Whale Project. Bounded the within-date log terminal ratio slope over all choices of one eligible tag recording per call. Used @lemonleks’s [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) paired rows. Related work [#5003](https://github.com/DenisSergeevitch/whales2human/pull/5003) · [#5650](https://github.com/DenisSergeevitch/whales2human/pull/5650) · [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074).

Run `python3 -I experiments/last-gap-choices/analysis.py sperm-whale-dialogues.csv` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/last-gap-choices/result.txt) and [the plan](../../experiments/last-gap-choices/plan.md). Use the [versioned dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) as the argument. The script checks both hashes. Of 3,840 dialogue rows, 909 lines are in 462 links. We drop 15 links involving complex components, three with short gaps or counts and one with a flagged line, leaving 443 two-view pairs before the study-specific rules. The same five Dominica dates recur in other studies. No raw audio, source assignment or inference about listeners.
