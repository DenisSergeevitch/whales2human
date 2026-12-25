# T-NEW · A whale's own coda on the way down does not tell how long its hunt will last

**Nothing to hold.** On the seven development dates off Dominica, an own coda on the descent changed the expected hunt length by −2.5% (−0.025 ln s, 95% date bootstrap −0.124 to +0.027). With that rule frozen, the coda did not improve the forecast on the six later dates. The point estimate was slightly worse, but the interval includes zero (ΔMSE −0.00061, −2.8%; date bootstrap −0.0028 to +0.0011; within-tag shuffle p .10). No progress check moves.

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

By the plan the development interval includes zero, so there was no rule to hold. The later score was printed anyway and shows no gain from the coda.

**Hunts are very regular.** Mean ln length 7.7 (about 37 minutes), and the rival leaves a residual spread of about 15%. *Corrected after review:* with 10 cued against 27 uncued later hunts the standard error of a difference is about 0.055 ln s. An 11% effect would be seen only about half the time, and 80% power needs about 15%. Date clustering makes this worse. Small effects are not excluded.

## Rivals and secondary checks (not deciding)

- **A heard coda** on the descent does no better (later ΔMSE −0.00012). Both together: −0.0019. Neither the caller's own coda nor the social-departure reading of [T-1384](../current/left-before-click.md) gives a gain at this size. On a date with two tags, one whale's own coda can be the other tag's heard coda, so the two cues are not independent.
- **Annotation coverage** (planned secondary). Restricted to dives with any annotated coda (31 development and 16 later hunts), the later ΔMSE is +0.0014, with no interval. *Post hoc reading:* where annotators were clearly at work, the coda term may help a little. This is untested.
- **Refitted on the later dates alone** (planned, descriptive), the own-coda coefficient is −0.085, hunts about 8% shorter after an own descent coda. No interval was computed. It has the same sign as development.

## Added after review (post hoc, 25 December)

An independent reviewer asked for these. They come from [posthoc.py](../../experiments/caller-descent-hunt-length/posthoc.py), with output in [posthoc.txt](../../experiments/caller-descent-hunt-length/posthoc.txt). The planned score above is unchanged and no verdict changes.

| Sensitivity | Development b (95%) | Later ΔMSE | Shuffle p |
| --- | --- | ---: | ---: |
| As planned | −0.025 (−0.124 to +0.027) | −0.00061 | .10 (within tag) |
| Shuffle within date instead of tag | same | −0.00061 | .099 |
| One tag per date (two tags of a date can show one dive twice) | +0.015 (−0.079 to +0.078) | −0.00067 | .22 |
| Without sw16_115b and sw16_134a (large depth-check residuals) | same | −0.00056 | .051 |

- **Dropped dives.** Of the deep dives (≥ 300 m) on the 22 tags, almost every one lost was cut by the start or end of the record (18 dives). Two dives on sw14_119b had no onset run. None was dropped for a short hunt or a gap in depth. sw15_091a and sw16_115b each have a single deep dive, and it is cut by the record end.
- **The second program now recomputes the verdict.** It runs its own date bootstrap (−0.115 to +0.028, different draws) and leave-one-date-out, and checks the two checksums ([recount-posthoc.txt](../../experiments/caller-descent-hunt-length/recount-posthoc.txt)). The original [recount.txt](../../experiments/caller-descent-hunt-length/recount.txt) is kept. The later bootstrap, the shuffle and the secondaries still come from one program only. The second program also takes the depth-fault constants from `tools/s06.py`, so the depth repair is not checked independently.

## What it does not say

- **It could not pass "held" whatever came out.** The later Dominica dates are spent by [the date rules](../../experiments/README.md#which-recordings-count), so this was a sensitivity check. The independent set, the seven 2010 Azores tags of Oliveira's Figure III.2 ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)), could not be downloaded on 25 December 2026 (repository refused connections, CORE copy 403).
- Hunts of one tag, and of tags of one day that dive together, are not independent. The bootstrap resamples dates. The shuffle keeps each tag's own coda count.
- A "silent" descent may hold an unannotated coda, which would hide an effect.
- S429C clicks are credited to the wearer by the S429C team. A companion's clicks would move the first or last click.
- sw15_091a gives no hunt before its cut at 6,420 s. sw16_115b gives none. sw16_134a passed the depth check at 8.5 m (sw16_115b 8.2 m; other tags 0.2 to 1.4 m). That could be a clock offset between depth and clicks.
- *Added after review:* the cue uses the S19A coda clock (`TsTo`) and the hunt start uses the S429C click clock. An offset between them would move codas near the first click into or out of the cue. Coda-to-click alignment was not checked tag by tag.
- *Added after review:* the onset rule, the 300 m depth and the 20 m check come from T-2152, which had read the hunt starts of these same development descents. "Frozen" means frozen before hunt lengths were computed, not before these dates had shaped the rules.

## Next

Score the frozen rule once on the Azores coda marks when the thesis can be downloaded, or on any new tag record with the wearer's codas, regular clicks and depth. The data must give at least 20 cued hunts to see a 10% effect.
