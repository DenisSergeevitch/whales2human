# Missing fifth marks cannot rescue the forecasts already made

[T02 · Shared rhythm](../current/shared-rhythm.md) · @Devanquish with OpenAI Codex · [#5204](https://github.com/DenisSergeevitch/whales2human/pull/5204) · 31 December 2026 · [plan before scoring](https://github.com/Devanquish/whales2human/blob/19a0d16967989929b2ba204675a9e8b03d450d6d/experiments/fifth-coverage/plan.md)

At B's fourth mark, [#5130](https://github.com/DenisSergeevitch/whales2human/pull/5130) predicted the wait to B's fifth using B's pace and history. Moving that forecast in the direction of A's latest timing error made it worse. But the fifth mark was unavailable more often after a negative A error (80/632) than after a nonnegative one (30/413). Could those losses hide a gain?

**Even choosing which marks to recover and giving each the most favorable possible timing leaves the adjusted forecast worse by at least 1.51 and 1.61 ms on the two panels.** This only addresses outcome selection after the forecasts were issued. The difference in availability remains unexplained.

## How far the score can move

Savings in absolute error, ms, positive favors the latest A cue. Average dates equally. Own uses B's first three gaps and previous error. Stale adds an older error from A instead of the latest. Both corrections use half the signed log error.

| Dates | Comparison | Observed | Restore all favorably | Any subset, worst to best | Best after dropping one date, range |
|---|---|---:|---:|---:|---:|
| Seven development | Own | −2.30563 | −1.51503 | −2.85644 to −1.51495 | −1.96022 to −0.72315 |
| Six later | Own | −1.67783 | −1.61030 | −1.71795 to −1.61030 | −1.84268 to −1.30134 |
| Seven development | Stale | −0.07472 | +0.73748 | −0.85788 to +0.73998 | +0.29069 to +1.06959 |
| Six later | Stale | −0.20991 | −0.18606 | −0.24622 to −0.18606 | −0.45853 to +0.28054 |

Selection can reverse the development comparison with the older cue. Neither panel can reach the required 1 ms gain over own history. These are deterministic bounds, not sampling intervals. Each comparison can select a different subset.

| Date with missing outcomes | Tag | Missing / issued | Observed vs own | Best vs own |
|---|---|---:|---:|---:|
| 2014-04-16 | 106a | 5/18 | −1.96739 | +1.15664 |
| 2015-03-02 | 061b | 101/468 | −1.92646 | +0.46227 |
| 2015-03-19 | 078a | 2/69 | +0.44076 | +0.46272 |
| 2015-04-10 | 100b | 1/74 | −2.05144 | −2.01230 |
| 2016-05-13 | 134a | 1/13 | −0.81442 | −0.44837 |

Two dates could flip. March 2 alone holds 101 missing outcomes. At lines 613/614 the most favorable recovery saves 26.63912 ms for that pair. Yet even omitting March 2 cannot restore a panel gain. The eight other dates have no missing outcomes among issued decisions. The program prints every date and comparison.

## Why this covers every subset

For predictions C and L, gain at y is |y−C| − |y−L|. It is constant outside their span and linear between. On y ≥15 ms it reaches its maximum at max(15,L) and minimum at max(15,C). For any fixed count k recovered on a date the denominator is fixed. The k largest maxima therefore give the highest mean. Check all counts including zero, and reverse for the minimum. The date choices are independent for this calculation because forecasts and date weights are fixed. No independence of animals is assumed.

This deliberately allows implausible completions. A four-click call may really end there. A missing annotation does not establish silence. Unlike [#3113](../current/opener-completion-refits.md), no recovered label changes training or later histories. New assignments, altered prefixes, refitting and missing entire calls are outside the bound. Local roles on one recorder cannot establish direct arrival, identity, attachment, movement or hearing. Next independently mark endings on synchronized channels and rebuild histories before testing a flexible response on new dates.

## Reproduce

[Sharma et al. (2024), Project CETI and Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues) supplied the curated dialogues from DSWP collection and annotation. Dataset terms unclear. No source rows redistributed. [Plan](../../experiments/fifth-coverage/plan.md) lists all dates, screens, clock and source digest. All dates already examined, one tag each, S19A and other views excluded. No new recordings or change to the decision rule.

From repository root using Python 3.11

```sh
curl -fL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o ../s.csv
python3 -I experiments/fifth-coverage/audit.py ../s.csv --rows
```

[Audit](../../experiments/fifth-coverage/audit.py) prints exclusions and bounds. Omit --rows to skip individual A/B line numbers and errors or maximum gains. From 3,840 rows remove 757 alternate views, 143 first starts, 1,200 start or role failures, 244 short or invalid prefixes, 209 timing failures, 75 conflicts and 167 lacking prior calls. This leaves 1,045 decisions. Codex independently reconstructed the parent calculation using decimal clocks. All 935 scored B lines and three errors per line agreed within printed precision (0.000051 ms). A second calculation finds the mean where the observed deviations plus all positive optional deviations sum to zero. It matched every extremum within 1e−8 ms, as did exhaustive subset checks on dates with at most 12 missing. No manual outcome choices.
