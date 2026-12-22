# Plan · How many recording days does a listener test need?

Frozen before any power was computed. Owner @boris-timofeenko.

**Question.** No forecast of a listener has held. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) asks partners for new recordings and suggests two or three encounters per group. How many independent days would a simple test need to notice that a tag wearer reacts to another whale's coda, and which reaction is cheapest to detect?

This is a design calculation. It does not score the real response to any call. Its noise comes from real tags, so it answers for animals recorded like these.

## Data

- Codas: [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table, `Tag`, `TsTo`, `Duration`, `Focal`. `Focal` 1 is the wearer and 0 another voice. sw133b is left out because its flag is unusable.
- Movement: [S06](../../SOURCES.md#s06-depth-and-posture) depth and orientation at 10 Hz for the same tags.
- Unit: the calendar date. Tags on one date are pooled.
- Seen so far: counts of codas per tag and voice, and the published results of earlier tests on these tags. All dates are spent, which does not matter for a noise estimate but means nothing here is a finding about whales.

## Reactions compared

A cue is a coda of another voice. Time zero is its last click. All use 10 s after against 10 s before.

| Name | Measure |
| --- | --- |
| Voice | The wearer starts a coda within 10 s (0 or 1) |
| Dive | Mean downward speed after minus before, m/s |
| Turn | Angle between the mean body axis before and after, degrees |
| Effort | Log ratio of the mean rate of body rotation, after over before |

Each cue is compared with the mean of up to 10 moments on the same tag, within 5 minutes, at least 10 s away and at a similar depth (within 5 m or 25%, whichever is larger). A date's score is the mean difference over its cues. A date needs 5 cues. Dates count equally.

## Noise and planted reaction

- **Noise.** Shift all cues of a tag by one random offset of 30 to 600 s in either direction, which keeps their bunching and removes their link to the wearer. 200 offsets per date.
- **Reaction.** With probability `q` a cue provokes a clear reaction: its outcome becomes at least the 90th percentile of that measure on the same tag (for Voice, a coda starts). `q` is 0, 5, 10, 20 and 33%.
- **Test.** Draw `N` dates with replacement, one offset each. One-sample t test on the date scores, two-sided 5%, and the mean must have the planted sign. 4,000 draws per setting. `N80` is the smallest `N` from 4 to 200 with power of at least 80% that stays there for larger `N`.
- This favours detection. The reaction has a known direction and time, and every date reacts equally. A sensitivity run lets half of the dates react at `2q` and the other half not at all.

## Predictions

- **P1.** At `q` = 10% no reaction reaches 80% power with the dates we have. If one does, the shortage of days is not what holds these tests back.
- **P2.** At `q` = 33% at least one reaction does.
- **P3.** The best movement measure needs fewer days than Voice at `q` = 20%.
- **P4.** Days beat hours: at `q` = 20%, for the best measure, going from the first 10 cues of a date to all of them saves less than half of the days.

**Guard.** At `q` = 0 the false alarm rate, without the sign condition, must lie between 3 and 8% at the number of dates we have. A measure outside that range is reported as uncalibrated and has no `N80`.

**Amended before any result.** The 90th percentile uses the time from 10 minutes before a tag's first cue to 10 minutes after its last, because some tags keep recording after they come off. sw134a is sampled at 12.5 Hz and is read at the nearest sample on a 10 Hz grid. Windows with missing orientation are skipped.

## Changed after review

The first programs added a planted reaction to the score of each call. Calls come in bunches, so a real reaction would also reach the windows of neighboring calls. Reactions are now written into the record before the windows are computed: Effort and Dive for 10 s, Turn as a lasting step, Voice as an added coda. Everything runs on a one-second grid. Two readings were added after the review: calls that follow at least 21 s without any coda, the wearer's included, and repeated runs with other random seeds. After a second review we also score 5 or 10 random such calls per date.

## Checks

- A second program with its own reading and matching code, a different random generator and a sign-flip test in place of the t test. `N80` must agree within 25%, or within 2 days when it is below 8.
- Leave out the date with the most cues and report how `N80` moves.
- Report `N80` with fixed `q` and with half of the dates reacting.

## What a reader may conclude

A number of days for reactions of the stated size, on animals and tags like these. Not that a reaction exists or is absent. Partial annotation makes Voice look noisier or quieter than it is, in an unknown direction.
