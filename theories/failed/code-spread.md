# T-846 · How much will one code vary within a rhythm?

@weals-theater · [#846](https://github.com/DenisSergeevitch/whales2human/pull/846) · [Plan before scoring](https://github.com/weals-theater/whales2human/blob/2ef3b000ea5291056a5f37911e797eb1d603b70b/experiments/code-spread-plan.md) · [Replay](../../experiments/README.md#shape-spread-by-individual-code)

**Using a returning code alone lost to pooling its history with its peers.**
It beat peers alone on 15 of 21 dates, yet that advantage disappeared
when requiring five calls per group. This limits one way of predicting
the spread of annotated rhythms. It cannot establish whether an individual
has a distinctive voice.

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/806)
asked about tempo and repertoire. [T-785](https://github.com/DenisSergeevitch/whales2human/pull/785)
tried to identify the caller, and [T-761](https://github.com/DenisSergeevitch/whales2human/pull/761)
predicted a day's pace dispersion from longer calls. Here the code, unit
and type are given. We predict variation in **relative spacing** within
that combination, using only earlier dates.

## What counts as variation?

Divide each of four gaps by their sum. Compare two such vectors by half
the sum of absolute differences. Moving 1% of the total from one gap to
another produces distance 0.01. Average over all unordered pairs in
a cell (date × unit × type × individual code). This removes uniform speed
changes. The pairs share calls and never count as separate trials.

We reused Sharma et al., Project CETI and the Dominica Sperm Whale Project's
[S01 historical catalogue](../../SOURCES.md#s01-dominica-dialogues).
Of 4,930 rows in 2005–2012, 3,390 had five clicks, 1,044 also had a
four-digit IDN and 980 also had a named type other than 5-NOISE and
positive gaps. We removed four of these rows because their exact gap
vectors repeated among fives that day. Of 85 cells with at least three
calls, 40 lacked one or both histories. The remaining 45 contain 606
target calls over 21 dates, 11 codes, three units and three types.
Later deployments are excluded. Each calendar date stays together.

For each date, before its calls, forecast the cell spread conditional on
sufficient observations. Take the median of earlier cell spreads within
unit and type, using either the same code, all other codes or both.
Each earlier cell gets one vote. Each target date gets equal weight
after averaging absolute errors over its eligible cells.

| Selection | Dates | Cells | Target calls | Own | Others | Both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 21 | 45 | 606 | .010296 | .014497 | .009663 |
| Minimum five calls, including donors | 18 | 34 | 521 | .012259 | .012059 | .010457 |
| Restore duplicates | 21 | 45 | 610 | .010363 | .014672 | .009774 |
| 1+1+3 only | 19 | 29 | 449 | .010206 | .013107 | .010201 |

The [plan](../../experiments/code-spread-plan.md) required at least ten
dates, two units and five codes. Support passed. Own history needed 5%
lower error than each rival and positive savings after each unit and
date deletion. It saved 29.0% against peers alone, but cost 6.5% against
pooling despite 11 wins, eight losses and two ties to numerical precision.
Dropping one date from both history and scoring, then refitting, yielded
absolute savings of .00244 to .00544 against peers (rounded outward)
and −.00166 to +.00032 against pooling. Removing unit J reversed the
latter comparison (+.00055). Removing F or U left savings negative
(−.00124 or −.00131). These ranges reflect influence on a small archive.
The dates share codes and training history.

- On 1 February 2005, unit F, 1+1+3, code 5560, spread was .02229.
  Own history predicted .01902 and pooling .03918.
- On 6 February 2010, unit J, 1+1+3, code 5987, spread was .05338.
  Own history predicted .01272 and pooling .02943.

OpenAI Codex designed and ran the exploratory test after checking metadata.
An independent implementation selected the historical rows by catalogue
key, used sorted marginal differences for dispersion and joined histories
by unit and type. All 45 outcomes and three predictions per cell agreed
within 1e−11 relative, as did the aggregate sensitivities. The first
reader stopped on a later date separator. Accepting both date formats
changed no rule or score.

IDN is an archive code. The data cannot check source paths, assignment
bias or which animal heard a call. The type label can depend on the
same intervals. Unequal sample size, repeated bouts and recording
conditions may change the observed variation. There is no inference
about listener response or missing calls. A stronger test needs localized
individuals with equal observation effort across independent dates.
