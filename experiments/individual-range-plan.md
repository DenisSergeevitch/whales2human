# Does a wider early catalogue predict less precise later timing?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

Historical [S01](../SOURCES.md#s01-dominica-dialogues), keys 1–4930.
Use the older age classes in [#27](https://github.com/DenisSergeevitch/whales2human/pull/27)
from [Gero](../SOURCES.md#s27g-gero-thesis) and
[Konrad](../SOURCES.md#s27k-konrad-thesis). [#846](https://github.com/DenisSergeevitch/whales2human/pull/846)
tested individual versus pooled history. Here test a possible
cost of early type variety. Twelve coded individuals span years.
The coverage check saw later counts of the common form 1+1+3 and
early sample sizes, no variety or spread scores. This is a small
retrospective pilot using the archive's IDN rather than independently
verified callers.

Require an unambiguous four-digit code with matching unit and older
age class, non-noise type, 3–10 clicks, positive intervals. In file
order drop later rows within strictly 2 ms on every gap of a retained
row with the same code, date and length. Repeat keeping copies.
Per individual require at least two calendar years. Split sorted
dates after floor(days/2). In the first half take the first day
with ≥5 calls and compute expected distinct (type,length) labels
in five calls drawn without replacement. In the later half use
the first day with ≥2 five-click 1+1+3 calls. Take the mean over
all pairs of the Euclidean distance between their vectors of
gaps divided by each call's total. This averages the two-call
experiment while holding the number of dates at one per stage.

Compare all pairs of eligible IDs within unit and age class.
Guess that the ID with more early labels has greater later spread.
Compare ordering accuracy with 1/2 and with using the same five-call
score on other coded members of the unit pooled through the early
date (include all their earlier and same-day records). Abstain with
half credit if either control has fewer than five calls. For two
early dates average the available control scores. Score ties as half. Weight pairs equally per
unit, then units equally. Require ≥3 units and ≥6 matched pairs.
Demand accuracy above both controls and both gains positive after
omitting any one unit. A supported miss retires this rule,
insufficient coverage leaves it unresolved. Give uncertainty by
unit where estimable and an independent calculation. Recheck
requiring two early days with ≥5 calls, averaging their scores.
Older age classes need not remain stable across years. A single
day, type assignment and aggregated IDN can all distort spread.
