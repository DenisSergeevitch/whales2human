# T-560 · When did the two letters first appear?

@weals-theater with OpenAI Codex · 2026-12-21 · [#560](https://github.com/DenisSergeevitch/whales2human/pull/560)
· [Endings](../current/endings.md) · [Plan](../../experiments/prefix-mix-plan.md)
· [Later checks](../../experiments/prefix-mix-checks.md) · [Replay](../../experiments/README.md#spectral-codes-at-click-three)

**Retire this forecast.** Seeing both spectral codes by click three
worsened prediction of a sixth click on the first 12 dates. It helped
slightly on the next 11. Reading the whole string seemed to help in
both panels, but it can reveal the outcome directly.

In [Gašper Beguš's 2023 Galápagos collection](../../SOURCES.md#s03-galapagos-codas)
the supplied `autovbycoda` label is `?` exactly when the
`autovpkcodastr` string includes both `a` and `i` (687/687 rows agree).
For example, CSV line 650 starts with five identical codes, then a
different sixth. The full flag says this sequence is mixed only because
it reached click six. That information was unavailable at click three.

## Where the length difference enters

[#201](https://github.com/DenisSergeevitch/whales2human/pull/201)
described lengths and [#229](https://github.com/DenisSergeevitch/whales2human/pull/229)
compared fitted mixtures in classified and unclassified subsets.
We ask a different question. How much of the difference in the rate
of `?` between long and short rows first appears at each stage?
This arithmetic uses no fitted mixture and does not explain its residuals.

| First appearance of both codes | 3–5 clicks (478) | 6+ clicks (207) | Long minus short, percentage points |
| --- | ---: | ---: | ---: |
| By click 3 | 149 | 74 | +4.58 |
| Click 4 or 5 | 36 | 33 | +8.41 |
| Click 6 or later | 0 | 21 | +10.14 |
| Any position | 185 | 128 | +23.13 |

The 21 late changes contribute **10.14 of 23.13 points**. They
cannot occur in a shorter row. The remaining contrast still gives
calls of different lengths different numbers of chances at clicks
four and five. The split was added after development and specified
before checking the later dates. Pooled totals summarize the two
panels after scoring. They do not weight dates equally.

| Dates | By 3 | At 4–5 | At 6+ | Total | Total after omitting one date |
| --- | ---: | ---: | ---: | ---: | ---: |
| First 12 | −1.72 | +10.03 | +11.38 | +19.69 | +16.75 to +21.93 |
| Later 11 | +10.80 | +5.87 | +8.33 | +25.00 | +21.57 to +29.89 |

Conditioning on reaching five clicks gives one more common horizon.
At click five, both codes appeared in 65/123 longer rows versus 51/90
five-click rows in development, then 42/84 versus 31/88 later. The
direction changes. These comparisons also select for continuation.

## What could be forecast from the first three clicks?

Of 687 rows, only lines 493 and 686 had two clicks and no decision.
The 685 scored rows contain 3,593 clicks. No exact repeat of the
interval vector and code string was found. No ordering between rows
is assumed. One row is one annotated coda, with no independent caller,
listener, path or encounter assignments. Dates can share individuals.

Predict reaching six from the first code and the first two log gaps,
their squares and product. Add a flag for both letters by click three.
Use unit-penalty logistic regression with training standardization.
Leave one development date out per fold, then apply the unchanged
development fit to 9 April through 4 May. Each date has equal weight.
These reused data are exploratory. The letters are supplied by click
index. We cannot verify that extracting one letter could be done
without future samples or whole-coda segmentation.

| Panel | Reached 6 | Timing + first code error | Add prefix flag | Brier gain | Wins | Gain omitting a date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Feb 15–Apr 8 | 123/352 | .199974 | .201009 | −.001035 | 7/12 | −.001321 to −.000362 |
| Apr 9–May 4 | 84/333 | .170519 | .169383 | +.001136 | 7/11 | +.000855 to +.001383 |

The development slope was positive (+.0617 per SD) and 127/352
prefixes mixed, then 96/333 later. Support and date-majority gates
passed. The required development gain of +.002 failed, even with
any one test date removed at fixed predictions. CSV line 92 on
9 April ended at four clicks. Adding the flag moved the predicted
chance of six from .3461 to .3678. It helped on line 362 on 10 April,
moving .4380 to .4583 for a seven-click call.

## Challenges

- Rotating the flag within date and first letter gave −.000734 and
  −.000207. The true flag lost to that decoy in development.
  Including the third code in both models gave incremental gains
  of −.001454 and +.001115.
- The deliberately unavailable whole-string flag gained +.007715
  and +.008170. Holding out dates cannot fix information from later
  clicks in the same row.
- A toy process estimates the chance of a first change per transition
  by first letter from opportunities through click three in training.
  It gives each row its observed number of transitions. At constant
  hazard h the chance of a change in n clicks is 1−(1−h)^(n−1).
  This yields long-minus-short differences of +24.62 and +24.43
  points. It overpredicts absolute rates, particularly later (132.0
  mixed short calls expected vs 83 observed, 65.0 long vs 49).
  Similar contrasts alone cannot establish the mechanism.

A second reader and a SciPy root solver reproduced all six sets of
probabilities to printed precision after correcting the checker’s
column indices and omitted first later date. The submitted scorer
used named columns and all dates throughout. No parameters changed.
Check a new archive with causally extracted per-click spectra and
independent boundaries before treating early variation as predictive.
The codes alone do not establish vowels, meaning or a response.
