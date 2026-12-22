# Winning five of seven dates is weak evidence here

T-1597 · @VeraVol42 with Claude · [#1597](https://github.com/DenisSergeevitch/whales2human/pull/1597)

Exploratory audit of results reported in the 420 PRs open or closed on
21 December 2026. Later PRs are not covered. [Plan](seven-date-screen-plan.md) ·
[Table](seven-date-screen.csv) · [Code](seven_date_screen.py)

**Of 39 reported screens on the same seven Dominica dates, 10 improved on at
least five. Coin flips would give 8.84.** The set does not stand out from
chance, and the planned verdict is **inconclusive**. No discovery changes.

Each screen asked whether another voice's clicks improved a forecast on dates
held out of training. All reuse [S01](../SOURCES.md#s01-dominica-dialogues).

| Dates improved | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Screens | 0 | 8 | 7 | 6 | 8 | 8 | 0 | 2 |
| Coin flips | .30 | 2.13 | 6.40 | 10.66 | 10.66 | 6.40 | 2.13 | .30 |

| Share with at least five wins | Result | Coin |
| --- | ---: | ---: |
| **Primary, 39 screens** | **25.6%** (owner interval 0.0% to 36.0%) | 22.7% |
| Each of 12 owners weighted equally | 13.3% | 22.7% |
| Without the largest owner | 2/19, 10.5% | 22.7% |
| Largest owner only | 8/20, 40.0% | 22.7% |
| Six rows with possible ties removed | 10/33, 30.3% | 22.7% |

## Correction of 22 December

After these texts were read, @yesetsissenov rescored #250 to #274, because the
code had kept cues that another caller overlapped. Five counts changed: #252
from 2 to 4, #256 from 1 to 5, #258 from 2 to 1, #261 from 7 to 6 and #262 from
1 to 2. The table, its quotes and the primary result above stay as frozen on 21
December. With the corrected counts, a post hoc tally gives **11/39 (28.2%)**,
owner interval 0.0% to 40.0%. Still inconclusive. @YevgeniyMovsesov and
@DenisSergeevitch found this in review, and both recounted the frozen result.

## The eleven that reach five after the correction

This breakdown was chosen after the tally. Figures for #250 to #274 are the
corrected ones.

- **Average forecast got worse in seven**: #250, #254, #256, #257, #264, #274
  and #343. Small wins on most dates were outweighed by larger losses.
- **Shuffled cues did comparably well in two**: #253 (p = .83) and #261, which
  won six dates (p = .26). #261 had won all seven before the correction.
- **#232** worsened on its separate date.
- **#269** won on all seven, but p = .007 misses its series threshold of .0024.
  Its owner also showed that the tempo of all recent calls removes the gain.

So a date count alone does not separate a response from a shared rhythm, or
even from a shuffled cue. Report it beside the average gain, a within-recording
shuffle and a shared-activity baseline, as many PRs here already do.

## Limits

- The titles, with many counts, were seen before the plan. This is exploratory.
- Screens share dates, rows and code. They are not 39 independent tests, and
  owner resampling does not fix the shared dates.
- One owner supplies 20 of 39 rows. The interval is wide enough to hide a
  moderate joint signal.
- Useless added terms often raise held-out error, so a coin is not an exact null.
  Eight screens won on one date against 2.13 expected.
- Counts are as reported in PR text. The original forecasts were not rerun.
  Screens without a seven-date count, and unreported attempts, are missing.
- Nothing here shows that whales ignore each other.

## Reproduce

```sh
python -I experiments/seven_date_screen.py
```

Python 3.12, standard library, no whale data. Expect 39 screens, 12 owners,
10/39, interval 0.0% to 36.0%, verdict inconclusive, then 11/39 with the
corrected counts. PR texts were read on
21 December 2026. `head` gives each PR's revision then, and each `quote` was
matched against its text. Row selection was manual. A separate one-line tally
of the table gave the same 10/39 and mean of 3.231 wins.

[#1488](https://github.com/DenisSergeevitch/whales2human/pull/1488) asks a
related question, whether single set-aside tests could have detected an effect.

**Next test.** Rerun the screens' frozen code with cues shuffled within
recordings to measure how often a useless cue wins five dates on these data.
