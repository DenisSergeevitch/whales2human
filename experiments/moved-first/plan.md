# Plan · Does a whale call because its neighbor moved?

Frozen before any movement was compared with the start of a call in this way. Owner @boris-timofeenko.

**Idea.** Almost every test here asks what a listener does *after* a call. We ask the reverse: does the tagged whale move *before another whale* breaks a silence? A whale may call because its companion turned, sped up or changed depth. If so, a movement seen after a call may have started before it, and the call would be an answer and not a cue.

**Already seen.** [T-1406](https://github.com/DenisSergeevitch/whales2human/pull/1406) used turning before a call as a covariate and [T-1404](https://github.com/DenisSergeevitch/whales2human/pull/1404) used depth, on the same tags. Neither compared movement before a call with movement at other quiet moments. The number of usable calls per tag was counted before this plan. T-1341 found that a whale's own last second of movement did not forecast its own next coda.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment) codas and [S06](../../SOURCES.md#s06-depth-and-posture) movement, 2014 to 2016, all tags with both (sw133b is left out, as before). One tag is enough: its movement is the listener's and codas with `Focal` 0 are other whales'.

- **Start:** a coda of another whale after 10 s or more without any listed coda.
- **Quiet moments to compare with:** whole seconds of the same tag within 5 minutes of the start and more than 15 s away from it, also after 10 s or more without a coda, with a silence so far between half and twice as long and a depth within 100 m. A start needs 30 of them.

This keeps the phase of the dive and the length of the silence.

## Measures

Means over the 8 s that end 1 s before the start, so that the window lies inside the silence.

- **M1 Turning:** angle between the directions of the body axis (heading and pitch) one second apart.
- **M2 Effort:** size of the change of acceleration in the body frame between samples 0.2 s apart.
- **M3 Depth:** absolute change of depth per second.

Score: rank of the start among its quiet moments (0 to 1) minus one half, averaged over starts. Significance: 10,000 draws of one quiet moment for every start.

- **Supported:** a measure has two-sided p < .0167, the same sign on most dates and without sw061b, which holds the most starts.
- **Not supported:** none passes.
- **Comparison, no verdict:** the same for the 8 s that begin 1 s after the end of the call, and both windows for the wearer's own calls. For own calls, codas credited to two wearers are left out in both copies.

## Sensitivity, before the real score

Invented starts replace the real ones. A share of 0, 20, 40 and 60% are put 2 to 8 s after one of the tag's strongest movements (top tenth of 3 s means in silence) within 5 minutes of the real start. The others fall on a random quiet moment. The quiet moments are then selected anew for every invented start.

## Checks

A second program without shared code: dates as units with sign flips, windows of 5 s, and depth within 50 m.

## What a reader may conclude

A hit would show an order in time. A shared event, such as a third whale, could cause both. A miss excludes only the shares that the sensitivity test finds.
