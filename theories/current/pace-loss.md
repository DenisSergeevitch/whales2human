# T-4277 · Does keeping loud tracks recover the mix of paces?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4277) ·
[Data, arithmetic and proofs](../../experiments/pace-loss/README.md)

**An equally planted mix becomes 55.5% full-speed tracks after the
20 dB cut.** Even if we know exactly how frequent each source
recording is and how frequent each signal level is, changing which
sources occur at which levels can erase that imbalance. This is
a calibration of the [tracker](../../tools/whale-minutes.md).

In [@lemonleks's paired challenge](https://github.com/DenisSergeevitch/whales2human/pull/4270),
66 recordings of fast clicking were mixed into other recordings.
Each was tried intact and with every second click silenced, both
ways. The two halves each get half weight. The experiment controls
the level of the planted clicks. The tracker reports `loud`, the
middle level of the clicks it actually finds. A measured cut
therefore selects a second time.

Across six planted levels from 10 through 20 dB in steps of two,
the tracker found 306 full and 194 half-speed equivalents out of
396 each. Keeping tracks with measured `loud` ≥20 dB cut this
to **96 and 77**. The resulting full share was 55.49%, with 51.47
to 59.83% across the central 95% of donor bootstrap draws. Giving
the 11 recorders equal weight gave 53.95%. With an extra screen for
measuring pace, 95 and 68 remained, or 58.28% full.

## A limit to comparisons across recordings

Picture a table with one row per source and one column per planted
level. At the start every cell has mass 1/396. Keep the two planted
arms equally frequent **within every cell**, and use the measured
chance of retention in that cell. How much does the distribution of
cells have to change to get equal retained masses?

* Changing only the level frequencies requires moving **50%** of
  the mass. That extreme leaves very few tracks.
* Keep all row totals and all column totals fixed. Moving just
  **37/792, or 4.67%**, from some cells to others suffices. No smaller
  move works. The allocation may concentrate in a few cells.
* If instead we limit how much **each** cell can change relative
  to its starting weight, the least possible maximum change with
  both margins fixed is **19/36, or 52.78%**. These two limits use
  different allocations.

So a comparison balanced by recorder and by level can still depend
on the mix of levels **within** recordings. Calibration at each
combination matters. The [calculation](../../experiments/pace-loss/README.md#fixed-margins)
uses the same planted yields throughout. It cannot say which mix,
if any, holds in the ocean.

Recordings by the University of New Hampshire and JASCO Applied
Sciences via NOAA, [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [AEON](../../SOURCES.md#s-aeon-aeon-recordings). Only the derived
calibration table was reused. A thinned train can differ from one
naturally slow. We have no field estimate of missed whales, groups,
communication or behavior. A stronger test would vary level within
each of a new set of verified fast and slow sources in matched
backgrounds and keep independent timing and level references.

## Does the tracker also shorten retained trains?

On the same 66 calibration donors, [T-2986](../../experiments/lander-faint-span/README.md) compared the intact train at planted 14 and 20 dB. Among 57 donors with usable pace tracks at both levels, 32 spans contracted by at least 10% and two extended by the reverse ratio. The detector can shorten the visible span even when its pace screen still passes. Before interpreting a track boundary as a change in behavior, compare both edge errors against independent first and last click times across receiver levels.
