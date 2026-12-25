# T-NEW · A whale's own coda on the way down does not tell how long its hunt will last

**Nothing to hold.** On the seven development dates off Dominica, an own coda on the descent changed the expected hunt length by −2.5% (−0.025 ln s, 95% date bootstrap −0.124 to +0.027). With that rule frozen, the six later dates were forecast **worse** with the coda than without it (ΔMSE −0.00061, −2.8%; date bootstrap −0.0028 to +0.0011; within-tag shuffle p .10). No progress check moves.

@aklto with Claude Code (Opus 5.5) · PR to come · [plan, committed before the score](../../experiments/caller-descent-hunt-length/plan.md) · [output](../../experiments/caller-descent-hunt-length/output.txt) · [second program](../../experiments/caller-descent-hunt-length/recount.txt) · [replay](../../experiments/README.md#t-new--own-descent-coda-and-hunt-length)

## The question

[T-2152](coda-then-hunt.md) found that off Dominica a whale's hunt often starts right below its own coda on the way down. This page asks about the end of the same hunts: **at the first regular click, does an own coda made earlier on the descent forecast how long the whale keeps clicking (first to last regular click of the dive)**, beyond the depth at that click, the descent speed, the time since leaving 10 m, the previous hunt's length and the time since the whale last clicked? Caller and actor are the same whale, the tag wearer (S19A `Focal` = 1).

Data: the wearer's codas in [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant; Dominica Sperm Whale Project), depth from [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al.) through [tools/s06.py](../../tools/s06.py), and regular click times from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques et al. and the tag teams).

## Result

| | Hunts | With an own descent coda | Dates |
| --- | ---: | ---: | ---: |
| Development (2014-04-16 to 2015-03-31) | 73 | 22 | 7 |
| Later (2015-04-01 to 2016-05-13) | 37 | 10 | 6 |

| Score | Value |
| --- | --- |
| Own-coda coefficient, development fit | −0.025 ln s (−0.124 to +0.027) |
| **Later dates, frozen: ΔMSE (rival minus rival + coda)** | **−0.00061 (−2.8%)** |
| Date bootstrap of ΔMSE | −0.0028 to +0.0011 |
| Within-tag shuffle, one-sided | p .10 |
| Leave one later date out | negative in 5 of 6 (+0.0002 without 2016-04-12) |
| Second program, separately written | same counts, coefficient and ΔMSE |

By the plan the development interval includes zero, so there was no rule to hold. The later score was printed anyway and points the same way: the coda term only adds noise.

**Hunts are very regular.** Mean ln length 7.7 (about 37 minutes), and the rival leaves a residual spread of about 15%. With 10 cued later hunts the test could see an effect of roughly ±11% or more, not smaller ones.

## Rivals and secondary checks (not deciding)

- **A heard coda** on the descent does no better (later ΔMSE −0.00012). Both together: −0.0019. So neither the caller's own coda nor the social-departure reading of [T-1384](../current/left-before-click.md) shows here.
- **Annotation coverage.** Restricted to dives with any annotated coda (31 development and 16 later hunts) the later ΔMSE turns to +0.0014. That subset is small and was not planned as a test. It is the one hint left: where annotators were clearly at work, the coda term helped a little.
- **Refitted on the later dates alone**, the own-coda coefficient is −0.085 (hunts about 8% shorter after an own descent coda). Same sign as development, not tested.

## What it does not say

- **It could not pass "held" whatever came out.** The later Dominica dates are spent by [the date rules](../../experiments/README.md#which-recordings-count), so this was a sensitivity check. The independent set, the seven 2010 Azores tags of Oliveira's Figure III.2 ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)), could not be downloaded on 25 December 2026 (repository refused connections, CORE copy 403).
- Hunts of one tag, and of tags of one day that dive together, are not independent. The bootstrap resamples dates. The shuffle keeps each tag's own coda count.
- A "silent" descent may hold an unannotated coda, which would hide an effect.
- S429C clicks are credited to the wearer by the S429C team. A companion's clicks would move the first or last click.
- sw15_091a gives no hunt before its cut at 6,420 s. sw16_115b gives none. sw16_115b and sw16_134a passed the depth check at 8.2 and 8.5 m (other tags 0.2 to 1.4 m).

## Next

Score the frozen rule once on the Azores coda marks when the thesis can be downloaded, or on any new tag record with the wearer's codas, regular clicks and depth. The data must give at least 20 cued hunts to see a 10% effect.
