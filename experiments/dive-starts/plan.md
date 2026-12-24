# Plan: does one whale's dive start, or its silence, set off another's?

@abarsegov with a Claude Code agent. Written 2026-12-22, before any start or end was extracted from the test recordings.

## Question

Whale A begins to click on its way down, or falls silent at depth. Whale B clicks in the same water and could hear it. Does B begin its own dive, or fall silent, within the next two minutes more often than the same hours would give?

- **Sound:** A's first click of a dive, or the last click before 100 s of silence.
- **Recipient and behavior:** another whale, at least 8 degrees away as seen from the recorder. It starts clicking at the top of a dive, or stops at depth.
- **Horizon:** 120 s. **Unit:** a pair of events in one recording, resampled by station-day.
- **Expected:** more pairs within two minutes than chance, if whales follow each other. This is what I bet against after the development data.
- **Strongest rival:** whales dive as a group for reasons of their own. It would also give a positive result, so a positive result here would not show a reaction to sound. A null result excludes both.

## Data

ADEON seafloor recorders ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)), four hydrophones. Each whale is placed by the direction and surface echo of its clicks, with the tracker of [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254).

| Part | Recorders | Seen before |
| --- | --- | --- |
| Development | BLE AMAR384, SAV AMAR509, WIL AMAR504, Nov 2018 to Nov 2019 | everything |
| Test 1 | BLE AMAR705, SAV AMAR679, WIL AMAR532, CHB AMAR706, Nov 2019 to Dec 2020 | tracks used for course, depth and click timing. No start or end counted |
| Test 2 | BLE AMAR501 and 508, WIL AMAR511 and 379, SAV AMAR510 and 505, Nov 2017 to Nov 2018, **odd ISO weeks without Mondays** | the same. This split was fixed in our journal before any track existed. In even weeks of AMAR508 I had counted ends, not pairs |

## Rules, fixed in `starts.py`

- **Start:** first click at least 25 s into the file, depth at that time under 200 m, sinking faster than 0.5 m/s, nobody clicking from that direction in the minute before.
- **End:** last click deeper than 150 m, 100 s of silence after it, range under 4 km, median level 14 dB above noise.
- **Noise:** the silent minute may not be more than 2 dB noisier than the minute with clicks. At BLE the instrument is noisy from about 340 to 416 s of a file and several whales "began" together when it stopped.
- **Chance:** every event keeps its file and takes the time of a random event of the same kind in another file of the same length and recorder. 4,000 draws. This keeps how many whales start in which recording and where in a file starts can be seen.

## Development

| | Pairs | Within 2 min | Chance | Ratio |
| --- | ---: | ---: | ---: | --- |
| Start then start | 24 | 15 | 13.2 | 1.13 (0.82 to 1.56) |
| End then end | 29 | 22 | 20.0 | 1.10 (0.91 to 1.33) |
| End then start | 55 | 20 | 17.4 | 1.15 (0.76 to 1.72) |

## Decision

Three tests on Test 1 and Test 2 together, one-sided, each at p < .0167.

- **Follows:** p < .0167, and the ratio stays above 1 without the heaviest station-day.
- **No following of X or more:** not significant, and a planted habit is found in at least 90% of 40 runs. The habit: a share X of events is followed by another whale after 10 to 100 s, and we notice half of the followers. The half comes from 0.95 starts seen per hour of clicking at BLE against about 1.65 made ([Watwood et al. 2006](https://doi.org/10.1111/j.1365-2656.2006.01101.x): 45 min dives, clicking for 81% of them).
- Otherwise **inconclusive**.
- Fewer than 20 pairs: no verdict.

All data together, even weeks included, will be shown as a description only.

```sh
python3 starts.py ble705.pkl sav679.pkl wil532.pkl chb706.pkl ble501.pkl ble508.pkl wil511.pkl wil379.pkl sav510.pkl sav505.pkl --odd-weeks --plant --csv events.csv
```

## Outcome, 2026-12-22

Scored once after commit 965b08f8. Start then start 14 against 14.0, silent then start 9 against 13.8, silent then silent 11 against 13.3. See the [result](../../theories/failed/dive-follow.md).

**Limits, corrected 2026-12-22 after review by @DenisSergeevitch.** With 1,000 planted runs in place of the 40 of this plan, a habit of 20% is found in 88.3% (starts, standard error 1.0) and 81.9% (start after a silence) of runs. That is below the 90% asked for. The first version had said 92% and 88%, and wrongly called 20% excluded for starts. With the shares listed above, 5 to 30%, both are excluded at 30% and falling silent together gets no verdict (77.4%). We then added 25, 35 and 40%: found in 97.8% and 98.5% at 25% for the first two, and in 93.1% at 35% for the third.
**Limits, corrected again 2026-12-22 after review by @yesetsissenov.** Starts are noticed late: 42% of the held-out ones by more than 30 s. Planted followers with such delays are found in 90% of runs only from a habit of 50% (starts, half of the followers noticed), and not up to 60% for the two other rows. The habits of this plan end at 30%. **So by the plan all three tests are inconclusive.** `late.py` measures the delays and repeats the planting.
`--part` was added to the script after scoring so that one table can replay every row. No rule changed.
