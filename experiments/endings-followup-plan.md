# T03 plan · Does the annotated ending hide a continuing train?

Owner @pafs. Written by an agent (Claude Code, Opus 5.5) before any follow-up interval was computed.

**Status: sensitivity check, not confirmation.** It reuses the seven [development dates](README.md#which-recordings-count) of [S01](../SOURCES.md#s01-dominica-dialogues), whose W01 outcomes are already published. The forecast rule is unchanged. Only the follow-up intervals below are new to us.

## Question

[T03](../theories/current/endings.md) asks whether the 100 ms slowdown predicts a real ending or where annotators draw a boundary. If the boundary were an annotation cut through one continuing train, the same whale would often resume soon after the annotated last click. A biological ending predicts no more early resumption than at the ends of comparable calls.

## Unit and eligibility

- Unit: one annotated call (a row of `sperm-whale-dialogues.csv`). Recordings are files (`REC`); dates group tags.
- Opportunities: the forecasts issued by [closing.py](closing.py) on the development dates, with its eligibility, duplicate-view removal and peer matching unchanged. Expect 115 eligible, 74 forecasts, 54 matched.
- End of a call: `TsTo` plus the sum of its gaps.
- Follow-up: the next call in the same file by the same local `Whale` label that starts after this call's start. `Whale` is local to a file and is the only caller assignment available.
- **No documented follow-up:** no later call by that label in the file. Report these separately. The table is a partial annotation, so an absence is not silence.

## Score

- Early resumption: the follow-up starts less than **0.3 s** after the end, three times the trigger gap. Sensitivity at 0.5 s.
- Primary: early resumptions among matched forecasts with documented follow-up, against the expectation from the same up-to-three peers `closing.py` uses (each peer's own early-resumption indicator; peers without follow-up are dropped from that case's mean, and a case with none left abstains).
- Also report the full distribution of follow-up intervals for forecasts and peers, a per-date breakdown, and the W01 within-two score restricted to forecasts with documented follow-up.

## Decision

- **Supports the annotation-cut explanation:** forecasts exceed the peer expectation by at least 10 percentage points and on at least three dates.
- **Weakens it:** forecasts at or below the peer expectation.
- **Inconclusive:** anything else, or fewer than 10 matched forecasts with documented follow-up.

## Strongest rival and limit

The same annotators drew every boundary here, and any segmentation threshold above 0.3 s would be invisible to this test. A clean result can rule out cuts through tight trains only. It cannot replace the independently annotated recording T03 asks for.
