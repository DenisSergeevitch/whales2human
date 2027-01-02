# Five dates connect the ending and dive benchmarks

[T-4525](https://github.com/DenisSergeevitch/whales2human/pull/4525) · Study 201 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**Forty of the 45 W02 trips fall on dates with a forecast in the
retagged W01 replay.** Thirty-seven also use a recording tag seen
in that replay. The overlap matters if either panel is proposed as
fresh evidence. A date or tag match alone cannot identify a shared
call. The two benchmarks predict different things.

## Which observations are shared?

Take the 70 ending forecasts in @siriusfreak's [T-78 manifest](../../experiments/retagged-closing-cases.csv)
and the 45 trips in the [W02 development table](../../experiments/dive-events.csv).
Check that each tag maps to one date. Compare the date and tag sets
separately. The two tables use different row numbering systems.

- All five T-78 dates and all seven of its recording tags occur in W02.
  These dates are 16 April 2014 and 2, 19, 26 and 31 March 2015.
  The other five W02 trips come from 24 and 29 April 2014.
- Restrict T-78 to forecasts with at least one listed control. The 51
  remaining forecasts cover the same five dates and six tags. The date
  overlap still covers 40 trips and the tag overlap now covers 35.
- On 2 March alone, sw061b accounts for 38 of 70 forecasts and 34 of
  51 matched forecasts. Removing that day leaves 32 and 17 respectively.
  The [original replay](../../discoveries/closing-retagged.md) already
  reported the change in the matched advantage after dropping that day.

These are the historical forecast lists. [Rows 2174 and 2461](../../experiments/second-view/README.md)
are two views of a call on 31 March and remain here to reproduce T-78.
We never add its counts to S01. A recording tag can pick up several
whales. Grouping by its wearer does not make the wearer the caller.

## Concentration and the two largest dates

For group sizes m and total N, use N² divided by the sum of squared
sizes. This gives the number of equally weighted groups with the same
concentration. It cannot determine statistical independence.

For the [original Caribbean W01](../../discoveries/closing.md#what-happened)
combine the [S01 day counts](../../theories/current/blind-view.md#L30-L39)
from @weals-theater, [two May days](../../theories/current/may-boundaries.md#L40-L54)
and the one birth encounter. Eight days have forecasts. The birth on
8 July 2023 and the recording of 2 March 2015 dominate both panels.

- **All forecasts.** These dates give 124 of 162 (76.5%). Counting two
  [second views](../../experiments/second-view/README.md) once and
  withholding five [birth rows sharing marks](../../theories/failed/overlap-audit.md)
  leaves 119 of 155 (76.8%). The index rises from 2.924 to 2.959.
- **Matched forecasts.** The same dates give 112 of 132 (84.8%).
  The documented exclusions reduce the March 31 count from eight to
  six and the birth count from 76 to 73. The two largest dates then
  supply 109 of 127 (85.8%). The index falls from 2.427 to 2.406.

The index and the top-two share can move in different directions. The
index incorporates the individual weights of all dates. The published
exclusions do little to spread the comparison across days.

## How many signals of agreement are left in W02?

The W02 schedule gives 6.73 equally weighted groups by tag, 4.61 by
listed wearer and 5.18 by date. If dates sharing a wearer must stay
together, the weights become 2, 3, 2, 9 and 29 (index **2.16**).
FORK contributes 16 trips on sw078a, sw085a and sw090b. The other 13
on those dates belong to different wearers. This grouping is for the
[seven development dates](https://github.com/DenisSergeevitch/whales2human/pull/4522).

Reproduce [#802](https://github.com/DenisSergeevitch/whales2human/pull/802)
at click five. Predict at least 20 minutes away from the surface using
the published fast flag. Within each tag, let p be the fraction marked
fast. Exchanging fast labels gives expected hit probability p when
`away=1` and 1 − p otherwise. Subtract it from the hit indicator and
average within each date, then average the seven date gains equally.

The mean gain over exchange is **56207/198450**, about 28.32 percentage
points. Keep the denominator seven and multiply each day's gain by
+1 or −1. Count assignments reaching or exceeding that mean.

- Separate signs for all seven days give **4 of 128**, as reported.
- With one common sign for 19, 26 and 31 March, **4 of 32** suffice.
  The two zero dates still allow either sign. The five separate positive
  contributions have become three positive units.

This changes the reference set of signs, leaving the score fixed.
Neither calculation establishes exchangeability of these units. The
ratios are descriptive and do not measure the probability of a true effect.

In an additional check after the initial count, the three linked dates
contribute **63.9%** of the summed gains. Excluding all three leaves
16 trips on four dates. With each remaining date weighted equally,
the gain over exchange is 29/162 (17.90 points), while sound trails
earlier descent by 1/36 (2.78 points). No tag straddles removed and
retained dates. This is a deletion of a whole cluster, not a comparison
of FORK alone. Movement remains a strong rival. No listener was scored.

The [W02 trips](../../experiments/dive-events.csv) use Sharma et al.
and Project CETI's [S01](../../SOURCES.md#s01-dominica-dialogues),
Jacobs et al.'s [S06](../../SOURCES.md#s06-depth-and-posture) and
the [S19A wearer information](../../SOURCES.md#s19a-retagged-deployment)
from Assayag et al. Credit to the Dominica Sperm Whale Project for fieldwork,
@aklto for the [wearer review](../../discoveries/dive.md#L122) and
@zom-2018 for the [date comparison](../../discoveries/dive-equal-date.md).
W01 also uses Gubnitsky et al.'s [S04](../../SOURCES.md#s04-may-recordings)
and Aluma et al.'s [S05](../../SOURCES.md#s05-birth-encounter).
See the [endings](../../theories/current/endings.md) and
[dive](../../theories/current/dive-intention.md) guides for the behavioral questions.

## Offline replay

Run from the project root with Python 3.11+ and Git supporting
`--no-lazy-fetch` with [the pinned commit](https://github.com/DenisSergeevitch/whales2human/tree/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9)
available locally. Or append `--snapshot PATH` to each command with the
pinned files in their original paths under PATH. The script checks the
SHA-256 of each input listed in `PINS` and prints JSON to stdout.

```sh
python3 -IB tools/shared-dates/test_dates.py
python3 -IB tools/shared-dates/dates.py
```

Expect nine tests. Codex checked every published date total and gain,
then enumerated fast-label placements independently within each tag.
The tests also count possible signs analytically. No new observations
or project progress check. To validate transfer, separate the recording
dates and listed wearers before collecting or reserving a fresh panel.
