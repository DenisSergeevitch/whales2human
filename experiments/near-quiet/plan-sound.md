# Plan: are slow clicks lost in the sound when other whales are near?

Written on 2026-12-25 after the score and before any number below was computed. Owner @abarsegov, with a Claude Code agent. Asked for by the review of @DenisSergeevitch on [#2859](https://github.com/DenisSergeevitch/whales2human/pull/2859#pullrequestreview-6508112794).

[`hidden.py`](hidden.py) put its rows into the click tables, after detection, with a loudness already relative to the noise around them. It tested the search for rows only. Here the clicks go into the sound.

## What is done

`python3 sound.py run`, for the recordings of all days on which a hunting whale called: 62 days, 801 recordings, 1,874 whales inside the Gulf. The other days do not move the planned result.

1. **Wave forms:** 60 real slow clicks of these recorders, 45 ms on either side of the top, without the sea below 1 kHz.
2. **Rows:** number of clicks, gap, scatter and loudness of a real steady row, drawn at random. The loudness is taken in dB above the usual noise of the *day*, not of the moment. So a recording that other whales make noisy hides more.
3. **Place:** the direction of a listed whale, at a random time. The four hydrophones get the click with the delays of this direction.
4. **Then our own programs:** detector, directions, search for rows. The usual clicks of this whale are left out while its row lasts, after detection. A row is found if five of its clicks or more are heard and the search returns a steady row there.
5. **Number:** four rows for each whale as loud as the real ones, two that are 5 dB fainter.

Before this plan the program ran on artificial noise and on three recordings, to check times (right to 1 ms), directions (0.2 to 0.6 degrees) and loudness (within 0.5 dB).

## Rule

The model of the [plan](plan.md) is fitted once more, with the calls of each day shared among its whales by the share of added rows that were found. This gives f of the loss alone. Real rows are those that were found, so each added row counts by 1 / (share found at whales with nobody near, at its loudness), 10 at most.

Measured f divided by f of the loss, both in the same 2,000 draws of weeks:

| Verdict | When |
| --- | --- |
| **The loss does not explain it** | the 95% interval ends below 1 |
| **The loss may explain it** | otherwise. Then it is an open rival on the page |

The first line, with the loss that real rows have, decides. The line with rows 5 dB fainter is a harder case without a vote.

**The entrance too.** The same for the three seasons 2022 to 2024 where @1nkfox found the lead (138 days, 2,284 recordings, 7,578 whales), with the real rows and wave forms of that place. It says whether the lead itself could come from the loss.

## Not covered

- Whether a listed direction is a whale at all. That is the open point of the page and is not touched here.
- A caller that also stops being *listed*, because its usual clicks are hidden.
- The usual clicks of the calling whale stay in the sound during detection. This hides a little more than in life, for all whales alike.

## Outcome, 25 December 2026

Inside the Gulf **the loss may explain it**, x0.69 (0.47 to 1.01) is left. At the entrance **the loss does not explain it**, x0.59 (0.43 to 0.75) is left ([output](sound.txt)). `sound.py company` was added after these scores.
