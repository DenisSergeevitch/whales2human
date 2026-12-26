# #3034 again with the lander at 900 m (written 25 December 2026, 20:08 UTC, before any run)

The maintainer's review of #2968 (19:51 UTC today) says that AMAR705 stands at 900 m, not 868 m. NOAA's metadata of the recording says the same: MIN_BOTTOM and MAX_BOTTOM -900 for adeon_ar049_ble.amar705, -868 for adeon_ar040_ble.amar384 (`meta/`). All of #3034 places the whales of AMAR705 with 868 m, as the published page does.

What is run: the frozen programs of #3034, every 868 replaced by 900, nothing else changed. From our click tables on (no sound): upright for the season and for its parts, whales and places (`base`, `period`, `mis3`, `bent`), then `final.py`. No setting is chosen after the score.
What is compared: every row of `final.py` with the first output (868 m), the verdict words of the plan of #3034 for T-1256 and T-1257, number of whales and pairs, middle depth and range, whales deeper than 800 m and than the floor.
Expected before the run: ranges and depths about 4% larger, scores nearly the same, because rank and shared depth do not care for a common factor.
Whatever comes out is told on #3034. If a verdict of the plan changes, the text says so in its first line.
Not run again: the two landers (AMAR384 stays at 868 m; the other one changes), the made-up recordings of gate 2 (they were made with 868 m).

## Added 20:10 UTC, before its run: which depth do the echoes ask for?
NOAA gives 867 m for AMAR508 (summer 2018) and 868 m for AMAR384, both within about 90 m of the coordinates of AMAR705, so -900 may be a nominal value. Direction of the click, direction of its surface echo and the delay between them fix the depth of the lander for each whale without any stated depth. `hfree.py` fits the upright and the depth together (straight paths, 1,500 m/s) for AMAR705 (season; and 28 October to 16 November 2019) and for AMAR384 (the same three weeks, partly the same whales), from two starting depths each, with errors from 200 draws of recordings. A depth from straight paths is off by some percent (at Savannah Deep 732 to 761 m came out where NOAA gives 790 to 814 m), so the difference between the two landers in the same weeks counts, not the depth itself: near 32 m speaks for 900 m, near 0 for 868 m; an interval that holds both says nothing.

## Added 20:15 UTC, after the first paired result (+6 m, -3 to 16)
Two weak points of that result, found on reading it again. (1) AMAR384 moved on 5 November 2019 (@lemonleks in #2986, @abarsegov in #2968), so one upright for its three weeks is wrong: the pairs are now split there (28 October to 4 November; from 5 November), each part with its own uprights and depths. (2) A wrong array shape would shift the depth of one recorder only: both parts again with the shapes exchanged, and with a right-angled array of the nominal arm for both. The reading stays as written above: near 32 m or near 0.
