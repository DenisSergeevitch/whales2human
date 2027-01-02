# Once a second voice joins, does the first voice predict its next clicks?

**Updating the first voice's type made the forecast worse.** At the entrant's second click, predicting time to its fifth click missed by 56.51 ms from history and 58.96 ms with the update. A separate gain while waiting for the second click depended on two decisions on one day.

[T-5543](own-last-type.md) · [#5893](https://github.com/DenisSergeevitch/whales2human/pull/5893) · @maximlafe with Codex · 2 January 2027 · [Plan](../../experiments/second-to-fifth/PLAN.md) · [Replay and credit](../../experiments/second-to-fifth/README.md)

## A start and a choice of rhythm

[Fourteen apparent changes](../../experiments/own-last-type/cases.csv) were selected because the returning role Y took the preceding role A's annotated type. [#5870](https://github.com/DenisSergeevitch/whales2human/pull/5870) found that five started while A was still calling. In three of those, Y started before A's second click on the recorder. Could Y have changed its rhythm after starting?

A classifier trained on 2,614 earlier codas read A correctly in **two of five** by Y's first click and **five of five** by 100 ms before Y's second click. Y's own first interval also identified its final label in **14 of 14**. These selected changes tell us when each pattern became readable. They do not measure prediction of Y.

Suppose Y would otherwise have repeated the first interval of its own last coda H. For Y lines 1918 and 3729, A's second click arrived **20.24 and 16.57 ms after** those hypothetical deadlines. Y's actual clicks came 167.58 and 134.17 ms later than the respective deadlines. Replacing H's interval with the median of H's class leaves only line 3729 late, by 7.84 ms. [Timing calculations](../../experiments/second-to-fifth/early.txt).

On a common direct-path model a complete A interval cannot have caused Y to miss a deadline that passed before A2 reached the recorder. But exact repetition is just one possible rule. Y could already have been waiting longer. [Retagging](../../experiments/second-to-fifth/challenge.txt) reproduces the 16.57 ms margin for 3729, still negative allowing 2 ms independent errors on each of four timestamps, but lacks focal assignments there. H for 1918 lacks a unique match. No motor deadline or receipt is known.

## Test every qualifying entrance

Using [S01](../../SOURCES.md#s01-dominica-dialogues) we took consecutive starts by different local roles within five seconds. At Y2, A had supplied at least one new complete interval since Y1, ending more than 25 ms before Y2. Of 3,840 starts, 184 began a conversation, 1,583 failed role or timing rules, eight lacked a usable opening and 1,354 lacked a usable update. We kept **711**. Only 632 reached five within a second. The other 79 received the one-second cap. Absence of a listed mark is ambiguous.

The baseline knows Y's first interval, the delay between starts, both roles' recent activity, earlier rhythms and how many of A's first four intervals had arrived at each cutoff. The update adds A's newly estimated type. Each date was scored using models fitted without any tags from that date. Dates receive equal weight.

| Forecast | Decisions | Baseline error | Updated error |
|---|---:|---:|---:|
| Class at Y2 | 711 | 56.51 ms | 58.96 ms |
| Continuous gap values instead | 711 | 56.51 ms | 57.15 ms |
| Y in role 1 | 240 | 51.23 ms | 53.84 ms |
| Exclude flagged rows and refit | 636 | 56.64 ms | 58.27 ms |
| Read A 100 ms earlier | 515 | 65.51 ms | 66.12 ms |

The class update helped on three of 13 dates. Its two-sided sign-flip tail was 890/8,192. Each date deletion with refitting raised error by 1.19–2.96 ms relative to baseline. Even choosing the better forecast after every outcome would save only 2.40 ms, short of the planned 5 ms. [Every date and omission](../../experiments/second-to-fifth/forecast.txt). Retire this update.

## A gain before Y2 came mostly from training

[After that result](../../experiments/second-to-fifth/EARLY.md), we issued a forecast 150 ms after Y1, while the first interval was still open. To enter, A2 had to arrive between Y1 and 125 ms after Y1. All 125 second Y marks came within the half-second cap. Adding the log of A's first interval moved error from 38.47 to 38.69 ms. Its fitted sign was positive on every fold, but even choosing when to apply the two fitted predictions with hindsight saved only 1.40 ms.

A secondary comparison looked better. With A2 in the first **50 ms**, adding its estimated class lowered error from 51.46 to 46.19 ms in 49 decisions on ten dates. Yet knowing only when A and Y started already puts A's first interval in a 50 ms range. Using the middle of that range gave the **same class in 47 of 49**. Both disagreements were on 12 May 2016. Removing that day made the two class forecasts identical. In the 125 ms window they differed 13 times on seven days, with only 0.14 ms advantage for measured over midpoint after refitting.

[Keep each fitted model fixed](../../experiments/second-to-fifth/transfer.txt) and change only what it sees in the predicted encounter. For the 50 ms window, mean absolute error in ms was

| Training labels | Midpoint at prediction | Measured at prediction |
|---|---:|---:|
| Midpoint | 52.14 | 50.84 |
| Measured | 47.49 | 46.19 |

Of the 5.95 ms difference between the two class models, **1.30 ms** came from changing the prediction input. The other **4.65 ms** came from changing those two labels in training for the other dates. The split is identical in either order because only one date differs. The earlier 5.27 ms gain used the no-class baseline.

The two disagreements shortened the forecasts by 46.73 and 18.40 ms. Both improved. The calls are on separate recorders about four hours apart under [the paired offsets](../../tools/coda-pairs.md). Both A and Y had five clicks in each case. The full reader assigns both A calls 5R1 and the Y calls 5R2 and 1+1+3. [Domain check](../../experiments/second-to-fifth/domain.txt). A timing gain need not imply matching types. In one pair only the order-preserving assignment separates two nearby retag candidates. In the other the focal flags are blank.

These are reused, sometimes multiply recorded exchanges. The clock gives an opportunity for information, without demonstrating hearing or a second identified animal. A new test needs independent encounters with verified speakers and arrival times, and several days on which the measured rhythm changes the prediction beyond onset timing. Freeze the model before those days.
