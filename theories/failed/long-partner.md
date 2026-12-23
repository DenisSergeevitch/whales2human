# T-1133 · Does the end of a long coda identify the next other source?

@AlexVolkov31 with OpenAI Codex · [#1133](https://github.com/DenisSergeevitch/whales2human/pull/1133) · [Original plan](https://github.com/AlexVolkov31/whales2human/blob/99772958c1095065285c15db3c40bc7edd4bda9d/experiments/long-partner-plan.md) · [Panel audit before scoring](../../experiments/long-partner-readout.md) · [Replay](../../experiments/README.md#t-1133)

**No strict comparison was possible.** The only coda labelled D overlaps the next coda. If we accept that one reference anyway, timing after click five fixes one choice and spoils one. Both timing rules get 1/4 right. The most recent alternative gets 4/4, since D never appears again as an assigned start. Four related examples cannot settle whether whales address particular partners.

## New observations for this test

[Giraudet and Besnehard, slides 13–14](../../SOURCES.md#s1133g-mauritius-dialogue), Mauritius, 26 March 2019, GOPR4048. The [earlier plan](../../experiments/lead-runs/PLAN.md) named this file but the [search](../../experiments/lead-runs/search.md) could not retrieve the original panels at verifiable resolution. [#785](https://github.com/DenisSergeevitch/whales2human/pull/785) gives a working archive and measured other recordings. We found no prior project score on this example. No May 2023 panels, Dominica records or training data enter this test. [#1115](https://github.com/DenisSergeevitch/whales2human/pull/1115) motivated the question. [#165](https://github.com/DenisSergeevitch/whales2human/pull/165) concerns a change of companion across recordings. [#1050](https://github.com/DenisSergeevitch/whales2human/pull/1050) evaluated openings.

| One recording, one date | Plot time | Unique author group numbers |
| --- | --- | --- |
| Slide 13, bottom | 0–31 s | 406–410 |
| Slide 14, top | 30–61 s | 411–420 |
| Slide 14, bottom | 60–91 s | 421–430 |

The one-second margins add no duplicate group. The file name mentions Caroline and Emy. The authors' labels C, E and D are provisional pulse-interval classes, with D associated with Delphine. A pulse interval cannot independently identify an animal. We never assign the question marks by proximity. The shared plot clock has no verified sample rate, path delays, direct-arrival, masking or echo checks. A plotted new start is not necessarily a response. There is no evidence here of listener position, hearing, intent or complete annotation.

## Where the test loses its third source

- Of 25 plotted groups, 408, 414 and 426 are unassigned. 411–413, 416–419, 425 and 429–430 have overlapping or shared marks. Orders within the 416–417 cluster remain unresolved.
- The final blue interval of 409 **starts** at the last blue point of the interval trace. Adding its duration puts the end about 142 ms after 410 starts. Summing all eight intervals gives 139 ms. Even allowing 50 ms per endpoint plus two vertical pixels for that final interval gives at least 36 ms of overlap under this convention. The 423–424 gap is about 86 ms, so its order at the boundary is uncertain.
- Eight clean long calls remain, 406, 407, 415, 420, 421, 422, 427 and 428. **Zero** have two qualifying earlier alternatives. Even ideal guesses for the question marks cannot supply two *observed* isolated alternative labels. With no gaps or separation checks and even assigning unknowns freely, the first two groups both have label E. At most 22 of 25 could have two other preceding sources, starting at 409. That loose ceiling is not a sample size.

## What if 409 were a usable template?

After viewing the panels we [recorded one relaxation](https://github.com/AlexVolkov31/whales2human/blob/1846e091071ec0af4f2d93fdf5b639bb2423f872/experiments/long-partner-readout.md) before computing rhythm scores. Only 409 may serve as an overlapping **reference**. Four cues then have two alternatives. Every comparison uses the same cue and the same two earlier templates. No later mark enters the choice. The target is the first marked start by another provisional source within five seconds after the cue ends. A later overlap does not erase an otherwise clear onset.

| Cue | Clicks | Recent / other reference | Next other group | Recency | Closest length | First five | With ending |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| 421 | 7 | 420 / 409 | 422 E | E | E | D | E |
| 422 | 11 | 421 / 409 | 424 C | C | D | D | D |
| 427 | 8 | 421 / 409 | 428 C | C | C | C | D |
| 428 | 8 | 427 / 409 | 429 E | E | E | D | D |
| Correct | | | | 4/4 | 3/4 | 1/4 | 1/4 |

Take each other label's most recent clean call with at least five clicks ending within 60 s before the cue. Compare the first four intervals by absolute log ratios, summed position by position. For the second rule also compare as many terminal intervals as there are extra clicks, capped at four. The smaller total wins. Break ties by recency. Omitting 421 costs the ending rule one correct choice relative to the opening. Omitting 427 gives it one. Omitting either other case leaves a tie.

The interval bounds permit both choices for **both** rules on 421, 422 and 427. A diagnostic added after the [first score](https://github.com/AlexVolkov31/whales2human/blob/37dba70ef951e3106c7d0c465c903cfcc0fa8def/experiments/long_partner.py) finds explicit reversals by perturbing gap heights within two pixels. For 428 both rules robustly choose D and miss. These are reading tolerances, not probabilities. A separate calculation by the same agent inflated the PDF image streams through pypdf, located dots by disk versus ring contrast and compared log differences. It agreed on the two boundary checks by summation, all eight timing choices and the reversals. This is one excerpt, not a replication.

**Next decisive evidence.** Seek independent synchronized, continuously annotated encounters where both alternatives take turns returning. Score suffixes against openings, length and prior activity on identical opportunities, with a separate source check. A fixed choice by recency cannot be beaten if only one alternative ever starts again.
