# T03 plan · Can the 2005-2012 Dominica catalogue test W01?

Owner @morethanshtern. Written by an agent (Claude Code) before the W01 rule was run on this file.

**Status: exploratory data-coverage check, not a test of W01.** I had already counted rows by `nClicks` in `DominicaCodas.csv` (8,719 rows, longest 10 clicks) before writing this plan. No W01 score had been computed.

## Question

[W01](../discoveries/closing.md) forecasts at most two further clicks after a slowdown at click nine or later. [S01](../SOURCES.md#s01-dominica-dialogues) also lists `DominicaCodas.csv`, the older 2005-2012 catalogue used in [W04](../discoveries/fourth-click.md). It covers different years from the seven development dates. Could it serve as independent W01 evidence?

## Prediction

No, if the catalogue stops at ten clicks. After click nine at most one click can follow, so "within two" is true for every forecast it could issue. A raw hit rate there would measure the catalogue's length limit and not the slowdown.

## Unit and eligibility

- Unit: one catalogue row (a coda). Rows are not independent encounters. `Date` groups them.
- Gaps: `ICI1`..`ICI(nClicks-1)` in seconds. `closing.opening` decides eligibility unchanged (first eight gaps at least 15 ms, first two at most 230 ms, pace 30-60 ms).
- Trigger: first gap from the ninth on of at least 100 ms, as in [closing.py](closing.py).

## Score

Report rows by `nClicks`, eligible rows, forecasts issued, the distribution of clicks remaining after the trigger, the largest value it can take, and forecasts whose success is forced by length. No score against matched peers is computed.

## Decision

- **Cannot test W01:** every forecast issued is correct for any outcome, or fewer than 10 forecasts on at least three dates.
- **Can test W01:** otherwise, and then a matched comparison needs its own plan.

## Command

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/catalogue_ceiling.py "$D/S01/DominicaCodas.csv"
```
