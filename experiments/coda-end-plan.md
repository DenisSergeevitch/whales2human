# T-1085 plan · Does it matter whether the other whale's coda has ended?

@lemonleks with omp (Claude Opus 5.6) · [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085) · 22 December 2026 · frozen before any start was scored · exploratory, because these recordings have been analysed many times

## Question

Two effects have been reported on these recordings. Whales start more often within a second after another whale's coda **begins** (hazard ratio 1.9, [#548](https://github.com/DenisSergeevitch/whales2human/pull/548)), and less often in the 2 s after it **ends** (0.73 on the same codas, [#1083](https://github.com/DenisSergeevitch/whales2human/pull/1083)).

Neither shows that the listener reacts. The caller may simply begin its codas at moments when the listener is about to call, or has just gone quiet. That story concerns only when a coda *begins*. How long the coda then lasts should not matter.

So compare moments at the **same lag after another whale's coda began**, when some codas are over and others are still running.

| Explanation | Starts while it runs, compared with after it has ended, at the same lag |
| --- | --- |
| The listener reacts to the coda | more |
| The caller picks its moment | the same |
| The other coda is really the listener's own | fewer, because one whale cannot overlap itself |
| Overlapping codas are missed by annotators | fewer |

The third and fourth rows are the usual objections to these results. Here they push the other way, so this test needs no pulse-interval check of who called.

## What was known before freezing

- The parents' results on these recordings, including both hazard ratios above.
- Silences, cue codas, durations and exposure: how often a coda was running or over at each lag, whether or not a start followed.
- The simulations below. They use the real silences, cue starts and durations, and simulated starts.

**Not computed:** any count of real starts by whether the coda was running or over.

## Data

Three cohorts, taken unchanged from open PRs. Each silence begins at the end of a listener's coda (time E) and lasts L, until its next coda (a start) or until follow-up stops.

| Cohort | Listener | Silences, starts | Cue codas |
| --- | --- | --- | --- |
| S19A wearer | the tag wearer, 2014–2016; [#465](https://github.com/DenisSergeevitch/whales2human/pull/465)'s silences with the censoring rule used in [#929](https://github.com/DenisSergeevitch/whales2human/pull/929) | 1,002, 959 | every complete coda of another whale on that tag |
| S04 wearer | the tag wearer, May 2018; [#738](https://github.com/DenisSergeevitch/whales2human/pull/738)'s sample, same rule | 244, 234 | the same |
| S19A others | each labelled voice that is not the wearer; [#548](https://github.com/DenisSergeevitch/whales2human/pull/548)'s silences | 1,774, 1,617 | the wearer's complete codas without a duplicate flag |

All labelled codas are used, near the wearer's pulse interval or not.

## Model

- **Risk sets.** Each start is compared with every silence of the same listener that lasted at least as long, all at the same time since the listener's own coda ended. The listener is the tag's wearer, or one voice (tag, recording, `Whale`).
- **Latest cue.** At time t it is the cue coda with the latest start at or before t. *Lag* is the time since that start. *Since* is lag minus the coda's duration.
- **Base terms**, everything except the coda's end:
  - lag in 13 bins with upper edges 0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4, 1.6, 2, 2.5, 3, 4 and 6 s; longer lags are the reference;
  - log(1 + number of cue codas begun in (t − 60, t − 4]);
  - log(1 + number of the listener's own codas without a duplicate flag begun in (t − 60, t]);
  - for *S19A others* only: whether a third voice began a coda in (t − 1, t], and log(1 + number of third-voice codas begun in (t − 60, t]), both without duplicate flags;
  - the mean duration of the cue's block minus the overall mean, multiplied by an indicator for each of the lags (0, 6], (0, 0.6], (0.6, 1.2] and (1.2, 2].
- **Blocks.** On each tag of a cohort, the n cue codas in time order are cut into m = max(1, round(n / 10)) runs. Coda i, counted from 0, belongs to run ⌊i·m / n⌋.
- **Fit.** Conditional likelihood of each start against its risk set, with ridge penalty 0.01/2 · Σβ².

## Statistics

A listener cannot know at once that a coda is over, because one more click might follow. So each state is tested with three notice delays s: 0, 0.15 and 0.3 s.

- **End edge (primary).** The latest cue coda is still running, or ended at most s ago (since ≤ s, lag ≤ 6 s).
- **Release edge (secondary).** It ended up to 2 s before that, at lags above 1.6 s, where almost nothing is still running (s < since ≤ s + 2, 1.6 < lag ≤ 6). It tells *holding back after the end* from *joining while it runs*. It is weaker evidence, because a whale's own pause after a misread coda looks the same.

For each edge and delay, the excess is the number of starts with that state minus the number expected from the fitted base terms.

**Null distribution.** The durations are shuffled among the cue codas of each block, 4,999 times. The starts of all codas and the base fit stay as they are. z is the excess minus its mean over the shuffles, divided by their SD (population formula). Each edge keeps the delay with the largest |z|. Its p is (1 + number of shuffles whose own largest |z| over the three delays is at least that large) / 5,000, so looking three times is paid for.

Blocks are short on purpose. Whales use long and short codas in different spells, and in trial simulations blocks of 20 or 40 codas mistook that for a reaction.

**Effect size.** The hazard ratio of each edge's term at each delay, added alone to the base terms, with a delete-one-date jackknife over the 14 dates.

## Reading, frozen

An edge *holds* in a direction if its pooled p ≤ 0.05 and z, at the delay chosen in the pooled data, has that sign in the pooled data, in each family (wearer listens; others listen) and without the busiest date.

| End edge | Release edge | Reading |
| --- | --- | --- |
| holds, more starts while running | holds, fewer just after the end | **joining and holding back follow the coda's end** |
| holds, more starts while running | otherwise | **joining follows the coda's end** |
| holds, fewer starts while running | any | **caller mix-ups or missed overlaps dominate** |
| p > 0.05 and the upper limits of its hazard ratios are below 1.9 at all three delays | any | **the coda's start is enough** |
| anything else | any | **undetermined** |

**One rival could fake the first two readings.** Annotators must give two overlapping codas two labels, but may give two consecutive codas one label. That hides starts after an end. On the 2014–2016 tags only **11** codas begin within 1.6 s of the previous coda with their own label. The score prints z after charging all 11 against the result. If that z is below 1.96, the page must say that merged labels could explain it. The S04 worksheets have no voice labels, so no such bound exists there.

## What the test can detect

Share of 200 simulated data sets per world with p ≤ 0.05 (`--power 200`, 199 shuffles each). The simulated whales start codas at the real cohorts' pace, changed only by the hazard ratios in the first column.

| Simulated world | End edge: more starts while running | End edge: fewer | Release edge: fewer just after the end |
| --- | ---: | ---: | ---: |
| Nothing matters | 4% | 1% | 3% |
| Locked to the start: 1.9 for 1 s, then 0.73 for 2 s | 3% | 3% | 1% |
| **Locked to the end: 1.9 while it runs, then 0.73 for 2 s** | **96%** | 0% | 16% |
| The same, the end noticed 0.3 s late | **93%** | 0% | 31% |
| Joining locked to the end, no holding back | 73% | 0% | 5% |
| Joining locked to the start, holding back 0.73 to the end | 14% | 0% | 19% |
| Long codas come in busy bouts | 3% | 4% | 3% |
| 25% of cue codas are the listener's own | 4% | 1% | 40% |
| 40% of overlapping starts missed | 0% | 56% | 3% |

So the test can tell whether **the two known effects together** follow the coda's end or only its start. It is fair for joining alone. It **cannot settle holding back alone**: a null result says little about that. The 40% in the release column is why that edge is only secondary.

## Reported, never in the reading

- Each cohort alone.
- Cue codas and listeners with clear pulse intervals only (more than 0.10 ms from the wearer's median; 2014–2016 tags).
- Blocks of about 20 codas (neighbouring blocks joined).
- Durations shuffled only between codas of the same block and click count.

## Limits known in advance

- The recordings and most starts are those of the parents. This is a new question, not new evidence from new whales.
- `Whale` numbers may cover several whales. That blurs the listener's own cycle and costs power.
- Durations come from the annotators' click times. If a listener's loud coda hides the last clicks of another whale's, that coda looks over too early, which works against the predicted result.
- A listener may answer the other coda's *type* rather than its end. Long and short codas differ in type. The row by click count speaks to this.
