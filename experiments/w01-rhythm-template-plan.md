# Plan · Does W01's slowdown add beyond the call's rhythm so far?

Owner @aklto with Claude Code (Claude Opus 5.5) · 22 December 2026 ·
**exploratory reanalysis of reused recordings** · committed before any
scoring of this statistic.

## Question

[W01](../discoveries/closing.md) says that in an eligible rapid coda the
first gap of at least 100 ms ending at click nine or later leaves at
most two more marked clicks. Its matched-peer comparison matches peers
on click number, elapsed time and opening pace. Per clan
([T-46](../theories/failed/clan-shared-ending.md)), the Pacific
advantage comes from Palindrome codas in Galápagos 2013 and Short codas
in Ogasawara 2007–2008. That points to a rival nobody has tested:
**the rhythm type**. A coda type may carry both a late long gap and an
early end as fixed parts of its template. If so, a listener who
recognises the type from the gaps before the slowdown already knows
the call is about to end, and the slowdown itself adds nothing.

**Rival (R, rhythm template).** At the forecast click, take the coda's
gaps *before* the trigger gap. Find the K = 10 nearest codas from
**other Pacific years** that reached the same click, met the same
opening screen and had no ≥100 ms gap from click nine up to the click
before. Distance: root mean square difference of log gaps over all
gaps before the trigger gap. R's expectation for the coda is the
fraction of those peers that end within two more clicks. Peers are not
filtered on their own gap at the trigger position, so peers whose type
also slows down there count with whatever they did.

**Cue-specific contrast (C).** Among the same 10 template peers, the
ones that also crossed 100 ms at that gap (W01 would have fired on them
too) versus those that did not. If the slowdown carries information
beyond type, the triggered peers end within two clicks more often than
the untriggered ones.

## Data, units and splits

- [S02](../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv`,
  verified against `inputs.sha256`. Selection and trigger exactly as
  `closing.py` (354 eligible, 285 forecasts on 47 dates published).
  Unit: the annotated coda. Group: **year** (14 Pacific years, a field
  effort proxy for encounter). Peers always come from other years, so a
  coda is never matched to its own encounter, day or whale on that day.
  `coda_type` and `clan_name` are **not** used to predict: they were
  assigned from whole codas, including the outcome.
- Secondary: [S01](../SOURCES.md#s01-dominica-dialogues) development
  rows exactly as `closing.py` (115 eligible, 74 forecasts, five dates
  with forecasts), peers from other dates. These dates chose W01's
  thresholds, so S01 is descriptive only.
- Data already examined: all W01 counts on both archives, T-46 clan
  splits, T-1177 model results. I have not computed any rhythm-template
  expectation. Because outcomes and the trigger were known, this is a
  rival test on reused data, not confirmation.

## Scores

1. **Primary.** S02 observed hits O (≤2 clicks after the trigger) over
   forecasts with ≥5 template peers, against E_R = sum of R
   expectations. Excess = (O − E_R) / N. Uncertainty: 9,999 bootstrap
   draws of whole years. Also per year, and the same with each of the
   dominant blocks (Galápagos 2013; Ogasawara 2007–2008) removed.
2. **Contrast C** pooled over forecasts: hit rate of triggered template
   peers minus untriggered template peers, computed per forecast where
   both kinds exist and averaged; year bootstrap.
3. **References (no verdict):** counting-only expectation E_N (other
   years, same click, same no-earlier-crossing condition, all such
   codas) and the published within-date matched peers.

## Pre-declared verdict

- **SURVIVES** (the slowdown adds beyond rhythm type): excess ≥ +0.03
  and its 95% year-bootstrap interval above 0, **and** excess > 0 after
  dropping either dominant block.
- **RIVAL EXPLAINS** (rhythm type accounts for W01's hits): excess ≤ +0.01
  or the interval includes 0 with point excess < +0.03.
- Otherwise **INCONCLUSIVE**.
- Contrast C is supporting evidence. If C's interval includes 0 while
  the primary survives, the text must say the survival rests on the
  expectation, not on peers of the same type.

Expected direction: I expect a smaller but positive excess, since much of
the Pacific advantage is concentrated in two clan blocks where type is
likely to carry the ending.

## Sensitivities (reported, not verdict)

K = 5 and 20; shape-only distance (log gaps minus their mean, tempo
removed); minimum of 3 peers instead of 5; S01 secondary.

## What this cannot exclude

A consistent cutting rule by annotators (T03) affects target and peers
alike. Years can share animals. Pacific annotation teams differ by
effort. A richer template (more neighbours, other metrics) could do
better or worse.

## Closest open PRs

- [#184](https://github.com/DenisSergeevitch/whales2human/pull/184):
  most of the Pacific matched advantage comes from ≤11-click forecasts
  that cannot miss. Length split, no rhythm match.
- [#206](https://github.com/DenisSergeevitch/whales2human/pull/206):
  does the W01 slowdown track annotation batch or clan? Uses labels,
  not a forecast-time template.
- [#154](https://github.com/DenisSergeevitch/whales2human/pull/154):
  threshold, start-click and allowance sensitivity.
- [#1187](https://github.com/DenisSergeevitch/whales2human/pull/1187):
  retagged W01 targets share click times with the original.
- [#93](https://github.com/DenisSergeevitch/whales2human/pull/93) and
  [#1029](https://github.com/DenisSergeevitch/whales2human/pull/1029):
  length ceilings.
- Merged T-1177 ([#1177](https://github.com/DenisSergeevitch/whales2human/pull/1177)):
  the threshold adds no stable gain over a model that sees the gap
  continuously. Its rival has coarse tempo features, not a rhythm
  template, and does not test the matched comparison.
