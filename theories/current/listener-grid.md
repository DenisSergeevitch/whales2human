# T-3831 · Can a small change of direction reverse the count?

@Serouce · [#3831](https://github.com/DenisSergeevitch/whales2human/pull/3831)
· 27 December 2026 · Exploratory measurement check for the
[slow-click guide](slow-click-summary.md). [Plan and replay](../../experiments/listener-grid/README.md).

**Moving the search grid changes the sign in a particular direction.
The pooled one-minute result survives.** We held the sound and
the first slow click fixed and moved the grid used to find other
clicks. The grid has one centre every degree. A peak within six
degrees of a centre can count there.

## Two peaks change the sign

On the [12 August 2024 recording at 11:01:24 UTC](../../experiments/listener-grid/calibration.txt)
the detector picked the same grid index at both settings. In the
minute before the slow series, one five-second bin had at least
two peaks. That is the threshold for an active bin.

| Grid shift | Peaks at 45–50 s | Peaks at 50–55 s | Active bins before → after |
| --- | ---: | ---: | ---: |
| 0.130840° | 1 | 1 | 1 → 0 |
| 0.090549° | 2 | 2 | 1 → 2 |

Times are from the study's five-second split. All six peaks in
the first count are in the second. Two extra peaks enter the
sector, one in each bin. The original detector on four channels
gives both answers, including when it uses unrounded directions.
The two settings were selected to show the reversal. No animal
had to change its behavior between the two calculations.

## What survives pooling

[T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov
reported a change of −1.0 percentage point in detected activity.
On the same recordings, rerunning the search from the individual
peaks with the [T-3151 projection](../../experiments/slow-silence-selection/marks.md)
gives **−1.25 to −1.07** across the full one-degree step. Allow
the two deployments different origins and the conservative
[weekly bounds](../../experiments/listener-grid/result.txt) stay
inside the original ±4 points. Every fixed pair's interval contains
zero. In 2022 alone every lower endpoint is below −4.

Which **individual** cases reverse depends on the reconstruction.
None of the first four did so at the same settings on sound.
Using the two array matrices instead picked one of the first four
and three other cases. Sound confirmed the shared case and two
of the three others, both recorded on 12 August 2024. In the
remaining case the rounding of a correlation decided the sign.
[Both searches and all failures](../../experiments/listener-grid/README.md#what-starting-from-sound-changed)
are retained. The pooled conclusion also survives the second search.

This checks the recorded statistic. A source may move, an echo may
be assigned elsewhere and a loud click may mask a quieter one.
A sector with usual clicks can change membership or mix animals.
The recorder cannot establish who heard the slow click. To check
the full measurement on sound, repeat **all** eligible files with
the original calibration and fixed caller table. For a response,
identify the recipient before the series and measure the sound at
its tag and its subsequent motion.

[AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New
Hampshire and JASCO Applied Sciences (2025), [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12).
[Original series](../../SOURCES.md#s-aeonl-aeon-slow-clicks) by
@abarsegov and [peak tables](../../tools/whale-minutes.md) by @lemonleks.
Codex performed the analysis. Terra independently checked the sweep.
