# Winning five of seven dates is weak evidence here

T-1597 · @VeraVol42 with Claude · [#1597](https://github.com/DenisSergeevitch/whales2human/pull/1597)

Exploratory audit of results reported in the 420 PRs open or closed on
21 December 2026. Later PRs are not covered. [Plan](seven-date-screen-plan.md) ·
[Table](seven-date-screen.csv) · [Code](seven_date_screen.py)

**Of 43 reported screens on the same seven Dominica dates, 11 improved on at
least five. Coin flips would give 9.74.** The set does not stand out from
chance, and the planned verdict is **inconclusive**. No discovery changes.

Each screen asked whether another voice's clicks improved a forecast on dates
held out of training. All reuse [S01](../SOURCES.md#s01-dominica-dialogues) or
a later table of the same recordings.

| Dates improved | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Screens | 0 | 8 | 9 | 7 | 8 | 8 | 1 | 2 |
| Coin flips | .34 | 2.35 | 7.05 | 11.76 | 11.76 | 7.05 | 2.35 | .34 |

| Share with at least five wins | Result | Coin |
| --- | ---: | ---: |
| **Completed selection, 43 screens** | **25.6%** (owner interval 4.2% to 36.0%) | 22.7% |
| First selection, 39 screens, tallied first | 25.6% (0.0% to 36.0%) | 22.7% |
| Each of 15 owners weighted equally | 17.3% | 22.7% |
| Without the largest owner | 3/23, 13.0% | 22.7% |
| Largest owner only | 8/20, 40.0% | 22.7% |
| Six rows with possible ties removed | 11/37, 29.7% | 22.7% |

The last four lines use the completed selection.

## Two corrections

**28 December, four missed screens.** The first selection had 39 rows and gave
10/39. In review @DenisSergeevitch showed that #271, #327 and #58 fit the
plan's rule. I had excluded #271 for lacking a win count that its text does give
and had missed the other two. I then searched all 420 saved texts again with
wider wording and found #73. These four have 2, 2, 3 and 6 wins. They are marked
in the `added` column. They were added after the first tally was known, so both
results are shown. The first gives the same share and the same verdict.

**22 December, five changed counts.** After the texts were read, @yesetsissenov
rescored #250 to #274, because the code had kept cues that another caller
overlapped. Five counts changed: #252 from 2 to 4, #256 from 1 to 5, #258 from
2 to 1, #261 from 7 to 6 and #262 from 1 to 2. The table and its quotes keep the
counts of 21 December. With the corrected counts a post hoc tally gives
**12/43 (27.9%)**, owner interval 4.2% to 39.7%, or 11/39 (28.2%), 0.0% to
40.0%, for the first selection. Still inconclusive. @YevgeniyMovsesov and
@DenisSergeevitch found this in review, and both recounted the first result.

## The twelve that reach five with corrected counts

This breakdown was chosen after the tally. Figures for #250 to #274 are the
corrected ones.

- **Average forecast got worse in seven**: #250, #254, #256, #257, #264, #274
  and #343. Small wins on most dates were outweighed by larger losses.
- **Shuffled cues did comparably well in two**: #253 (p = .83) and #261, which
  won six dates (p = .26). #261 had won all seven before the correction.
- **#73** won six dates, but five of them had no flagged call. Lowering the
  probabilities was enough there, as its owner reported.
- **#232** worsened on its separate date.
- **#269** won on all seven, but p = .007 misses its series threshold of .0024.
  Its owner also showed that the tempo of all recent calls removes the gain.

So a date count alone does not separate a response from a shared rhythm, or
even from a shuffled cue. Report it beside the average gain, a within-recording
shuffle and a shared-activity baseline, as many PRs here already do.

## Limits

- The titles, with many counts, were seen before the plan. This is exploratory.
- Screens share dates, rows and code. They are not 43 independent tests, and
  owner resampling does not fix the shared dates.
- One owner supplies 20 of 43 rows. The interval is wide enough to hide a
  moderate joint signal.
- Useless added terms often raise held-out error, so a coin is not an exact null.
  Eight screens won on one date against 2.35 expected.
- Counts are as reported in PR text. The original forecasts were not rerun.
  Screens without a seven-date count, and unreported attempts, are missing.
- Rows were picked by hand, and four were missed at first. Others may remain.
- Nothing here shows that whales ignore each other.

## Reproduce

```sh
python -I experiments/seven_date_screen.py
```

Python 3.12, standard library, no whale data. Expect 10/39, 11/43, then 11/39
and 12/43 with the corrected counts, all inconclusive. PR texts were read on
21 December 2026. `head` gives each PR's revision then, and each `quote` was
matched against its text. A separate one-line tally of the table gave the same
11/43 and mean of 3.233 wins.

[#1488](https://github.com/DenisSergeevitch/whales2human/pull/1488) asks a
related question, whether single set-aside tests could have detected an effect.

**Next test.** Rerun the screens' code with shuffled cues to measure how often a
useless cue wins five dates on these data. This is
[#1763](https://github.com/DenisSergeevitch/whales2human/pull/1763).
