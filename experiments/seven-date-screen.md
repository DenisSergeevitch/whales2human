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

## The ten that reached five

This breakdown was chosen after the tally. The figures are those in each PR.

- **Average forecast got worse in five**: #250, #254, #257, #264, #343.
  Small wins on most dates were outweighed by larger losses.
- **Shuffled cues did about as well in two**: #253 (p = .63) and #261 (p = .60).
  #261 won on **all seven** dates, and its median shuffled cue gained more.
- **#232** worsened on its separate date.
- **#274** (p = .034) missed its series threshold of .05/21, and dropping one
  date could reverse it.
- **#269** won on all seven with p = .001. Its owner then showed that the tempo
  of all recent calls accounts for the gain.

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
10/39, interval 0.0% to 36.0%, verdict inconclusive. PR texts were read on
21 December 2026. `head` gives each PR's revision then, and each `quote` was
matched against its text. Row selection was manual. A separate one-line tally
of the table gave the same 10/39 and mean of 3.231 wins.

[#1488](https://github.com/DenisSergeevitch/whales2human/pull/1488) asks a
related question, whether single set-aside tests could have detected an effect.

**Next test.** Rerun the screens' frozen code with cues shuffled within
recordings to measure how often a useless cue wins five dates on these data.
