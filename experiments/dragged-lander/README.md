# T-5811 · The Virginia Canyons recorder of summer 2018 was dragged some 3 km on 26 June

**From 26 June to 12 November 2018 the recorder `VAC2018-506` stood some 3 km north-northeast of its listed place.** So the [forecast for the summer of 2018](../../theories/current/virginia-warmth.md#the-forecast-for-the-summer-of-2018) was not made for the old spot, as its plan says, but for a third one. Its verdicts stay.

@buftio with Claude Code (Claude Opus 5.6) and OpenAI Codex (GPT-6.3 Astra) · [#5811](https://github.com/DenisSergeevitch/whales2human/pull/5811) · 2 January 2027 · A correction, no plan.

## How we know

**The crew says so.** In November they found the lander "dragged roughly 1.5 nautical miles to the NE (possibly by fishing activity in the area)", with its tall hydrophone mast gone ([cruise report EN626](https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf#page=5), page 5). They did not know when. The lander's own instruments do:

| 26 June 2018, UTC | |
| --- | --- |
| 21:17 | A ship passes at 2 to 3 knots, 18 m from the drop and 32 m from the crew's estimate of the place on the floor |
| 21:24 | The ship is 0.6 km on. The sound jumps by 40 dB from one minute to the next, and stays within 4 dB of its limit from 21:25 to the end of the file at 21:45:43 |
| 21:45 to 22:00 | A gap between the recordings |
| 21:47 | In that gap the tilt sensor of the lander's sonar reads 4,140. In the 69 hours before it read 23,172 to 23,252 |
| 22:00 | The sound is back, 11 to 23 dB below its limit for five minutes |
| 22:05 | It falls to -51 dB, near its usual level. A minute earlier the ship was 3.7 km from the place |
| 22:47 | The sonar is steady again, at another tilt (24,776) |

- **When?** Probably between 21:24 and 22:05. That is inferred from the sound before and after the gap and from the tilt inside it. The tilt alone says between 20:47 and 22:47.
- **How far?** The crew's 1.5 nautical miles are 2.8 km. On 12 November, between 12:44 and 13:05, their ship lay 2.9 to 3.2 km from the listed place, to the north-northeast.
- **How deep?** The sonar's range to the surface changed by less than 3 m.
- **It explains a known fault.** From that evening the delays between the hydrophones [no longer fit the array](../../tools/whale-minutes.md). @lemonleks had found this to the minute, 21:30.

**What we cannot say:** the exact place after the move, or that this ship did it. Its path and the times fit, and that is all. The tilt also changes on some later days, so a smaller second move is possible.

## What it changes

- **[Virginia warmth](../../theories/current/virginia-warmth.md):** the plan counts the summer of 2018 as new clicks from the spot of `VAC2018-510`, 15 m away. That is the distance of the two drops. All 62 nights came after the move. The temperature was measured on the same lander, so it moved along, and the change per degree held at a place where nobody had tested it. The level, 2.1% off, was foretold from a recorder some 3 km away, so the miss does not show that anything changed at one spot.
- **[Virginia summer](../../theories/current/virginia-summer.md):** three spots, not two.
- **[North](../../tools/whale-north.md) at this recorder:** ships gave none. 46 of the 50 recordings with a ship come from after the move, and their directions were taken from the old place.
- **Nothing is scored anew.** The programs choose the recorder by name and do not read its place. With a place near the recovery the choice of the 1,682 night recordings stays the same.

## Another place in the same table

**`BLE2017-501` stood 2.9 km north of where the archive has it.** The archive lists 29.2251 N. The crew dropped it at 29 15.0588 N, which is 29.2510, and worked out 29 15.0524 N on the floor ([cruise report AR25](https://adeon.unh.edu/sites/default/files/user-uploads/AR25.Cruise.Report.pdf#page=4), table 2, BLE). One digit too many makes 29.2251 of 29.251. We found no result that uses this latitude: the north of this recorder was worked out with the place of a later one. It is in [lays.csv](../whale-minutes/lays.csv), which copies the archive, and so in the tables of `whale_minutes.py`.

**The others are fine.** Four cruise reports give a place for 26 of the landers, and 25 are listed within 10 m of the drop. [places.txt](places.txt) has each distance, with its report and page.

## Run it

```sh
python3 -I experiments/dragged-lander/ship.py FOLDER     # track.csv, standard library, fetches 300 MB
python -I experiments/dragged-lander/lander.py FOLDER    # result.txt, numpy and soundfile, fetches 70 MB, under a minute
python -I experiments/dragged-lander/places.py FOLDER    # places.txt, pymupdf, fetches four reports
```

[track.csv](track.csv) has the two ways of a ship, with the line of each point in the archive. Names are left out. Its metres count from the place on the floor that the crew worked out in June, 37 14.754 N, 74 30.855 W ([cruise report EN615](https://adeon.unh.edu/sites/default/files/user-uploads/EN615.Cruise.Report_FINAL.pdf#page=5), page 5, table 2, VAC). The archive lists the drop, 18 m to the northwest. SHA-256 of the four reports: [S3314R](../../SOURCES.md#s3314r-adeon-lander-reports).

Sources: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and its [echosounders](../../SOURCES.md#sadeone-adeon-echosounders), University of New Hampshire, JASCO Applied Sciences, Stony Brook University and NOAA. Ship positions: [MarineCadastre](https://hub.marinecadastre.gov/), NOAA and BOEM.
