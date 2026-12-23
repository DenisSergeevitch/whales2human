# T-654 · Can four intervals locate a hidden click better than two?

Hide the fourth mark of a seven-click coda. Give the observer the
position of the edit, but no time for that mark. **Using the immediately
adjacent gaps gave a mean absolute error of 9.47 ms in the Pacific.
Adding the outer gaps raised it to 11.97 ms.** A midpoint guess gave
13.75 ms. Dates receive equal weight.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/66779925046ec9808a85425733828201085c454d/experiments/hidden-time-plan.md)
· [Replay](../../experiments/README.md#hidden-click-time)
· [Code](../../experiments/hidden_time.py)

## How far to move from the midpoint

Take [S02](../../SOURCES.md#s02-pacific-codas) CSV line 24, also used
in [#635](https://github.com/DenisSergeevitch/whales2human/pull/635).
After removal we see 203, 200, **449**, 222, 225 ms. The hidden mark
was 223 ms after click three. Simply halving 449 gives 224.5 ms.
Because 200 is shorter than 222, the nearest gaps suggest moving
earlier by (222−200)/6 = 3.67 ms. Right direction, too far. Here
using all four gives 221.91 ms and beats both alternatives. On line 27
the local rule gets the direction wrong. We picked examples after scoring.

Call the visible intervals a, b, S, e, f where S spans clicks 3 to 5.
If gaps change at a constant rate, estimate the third gap by taking
half the span minus half the rate of change per gap. Clip to [0,S].

| Rule | Estimated time after click three |
| --- | --- |
| Full, least squares slope through positions 1, 2, 5, 6 | S/2 + [5(a−f) + 3(b−e)]/68 |
| Local, slope through positions 2 and 5 | S/2 + (b−e)/6 |
| Midpoint | S/2 |
| Reverse control | Full with f, e, S, b, a |

## Exact position

Average absolute error divided by S within date and then across dates.
This keeps long spans from dominating. Each cell shows that percentage
followed by mean absolute error in milliseconds.

| Catalogue | Rows / dates | Full | Local | Midpoint | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| [S02 Pacific v2](../../SOURCES.md#s02-pacific-codas) | 2,362 / 195 | 3.83% / 11.97 | 2.91% / 9.47 | 4.02% / 13.75 | 7.80% / 24.34 |
| [S01 Dominica](../../SOURCES.md#s01-dominica-dialogues) | 319 / 43 | 3.85% / 6.66 | 3.69% / 6.08 | 3.93% / 6.68 | 5.95% / 10.51 |
| [S03 Galápagos](../../SOURCES.md#s03-galapagos-codas) | 48 / 17 | 7.97% / 25.94 | 7.23% / 23.96 | 10.94% / 35.04 | 15.63% / 48.06 |

**Retire the full rule.** It saved 4.65% relative to midpoint in S02
against a required 5% and lost to local in all three archives.
Against local it had 939 wins, 13 ties and 1,410 losses in S02. Two
full, one local and two reverse estimates landed at a boundary there.

The Pacific gain over midpoint was 0.187 percentage points of S.
Omitting any one of 20 years left 0.102 to 0.331 points. Omitting the
largest date (130 rows on 7 November 2000) left 0.190 points.
But the paired date bootstrap spanned −0.283 to +0.619 points.
Draw 195 dates with replacement 10,000 times, seed 278, and take
sorted differences 250 and 9,750. The extra comparison of local to
midpoint gave +0.693 to +1.529 points in S02. Its S01 interval
included zero. Dates can share animals and recording practices.

## Can we at least tell which side?

The separate planned prediction was **later than midpoint if b > e**,
earlier if b < e. Score half for either tie. This passed 55% by date
in S02 and 50% in both other archives. The 2 ms column excludes
targets less than 2 ms from midpoint only for diagnosis.

| Source | Hit / tie / miss | By date | ≥2 ms (rows) | Always early |
| --- | ---: | ---: | ---: | ---: |
| S02 | 1,640 / 104 / 618 | 75.09% | 76.97% (1,840) | 72.06% |
| S01 | 253 / 2 / 64 | 67.26% | 71.02% (264) | 48.83% |
| S03 | 41 / 0 / 7 | 74.90% | 81.56% (43) | 72.94% |

The last column and the following checks were added after scoring.
Steady slowing favors an early mark. The gain over always early in S02
had a paired 95% date interval of −0.22 to +6.32 percentage points.
On 174 Pacific dates with multiple rows (2,341 trials), the actual
flanks scored 73.81% vs 66.68% assigning every other row's direction
on the same date and averaging within target. The high raw score alone
overstates the case for a special cue.

## Coverage and limits

Keep seven increasing marks. Require a, b, e and f ≥15 ms and S ≥30 ms.
The split inside S stays hidden. This retains three S02 rows with one
hidden interval under 15 ms. No same-date pair differed by less than
2 ms on each visible single gap and 4 ms on S. All support floors
passed. No fitting, abstentions after selection or threshold changes.

| Archive | Input | Year or date exclusion | Other length | Spacing exclusion |
| --- | ---: | ---: | ---: | ---: |
| S01 Sharma et al., DSWP and CETI, 2005–2012 only | 8,719 | 3,789 | 4,609 | 2 |
| S02 Hersh et al., Pacific teams | 24,237 | 37 | 21,831 | 7 |
| S03 Beguš | 687 | 0 | 639 | 0 |

@weals-theater with OpenAI Codex · [#654](https://github.com/DenisSergeevitch/whales2human/pull/654).
Codex designed the test and verified 21 synthetic ramps. A separate
pandas and NumPy calculation rebuilt click times, erased the fourth,
solved slopes by least squares and matched all four errors and
direction scores to printed precision for all 2,729 rows.

Exploratory reuse. [#586](https://github.com/DenisSergeevitch/whales2human/pull/586)
asks whether a mark was lost. Here both the edit and its position
are known and later clicks are visible. Catalogue cuts and timing
errors can shape this result. It cannot establish a real omission,
separate echoes or identify callers, listeners or their responses.
For [T03](../current/endings.md) test known losses on one of two
synchronized channels with independent click assignments.
