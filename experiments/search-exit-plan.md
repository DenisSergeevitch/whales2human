# How does B leave a regular click train after A stops one?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

Follow [T01](../theories/current/dive-intention.md) and [#350](https://github.com/DenisSergeevitch/whales2human/pull/350). A search ending might predict B switching directly to a feeding buzz instead of another kind of ending. Shared dive phase or the marking rules could explain this. [#360](https://github.com/DenisSergeevitch/whales2human/pull/360), [#385](https://github.com/DenisSergeevitch/whales2human/pull/385) and [#396](https://github.com/DenisSergeevitch/whales2human/pull/396) studied buzzing and search. Here A's **regular train ending** is the cue regardless of what follows. Transfer probability between two competing B endings, holding total exit risk fixed. Neither a long silence nor a successful hunt can be inferred. This tests annotated boundaries.

## Data and clock

Use Isojunno et al. and the 3S teams, [S299R](../SOURCES.md#s299r-regular-search-trains) Supplement_data.csv (6727f0d7). Use [S101C](../SOURCES.md#s101c-clock-comparison) corrected elapsed clocks, [S101T](../SOURCES.md#s101t-paired-tag-times) attachment and session times and [S385P](../SOURCES.md#s385p-paired-search-comparisons) for the delay choices. For Norway July 1–2 and 5–6 2017 use only 182a/b and 186a/b respectively. One whole pair trains, the other tests, then exchange. Both directions and all overnight portions stay together. Same encounters as S101B and S148M. I saw earlier results and checked the file, feature availability and grid support. A rough screen requiring a previous mark gave 127 and 67 A endings against 603 and 123 continuations before motion checks. No B exit counts, scores or examples examined for this rule.

From midnight UTC on the first day add sfromtot to 60953 and 62236 s on 182a/b or 61431 and 83338 s on 186a/b. Round starts and durations to milliseconds. Drop zero-duration and duplicate intervals, stop on overlap. Use joint windows [62236,108052] and [83338,128792]. Use reviewed wearer labels. Assignment is independent of the forecast. Audits can use later sound. No direct arrival or live detector is available. Prior range estimates imply tens of seconds of travel and possible lack of acoustic contact.

## Risk and outcome

On a UTC 15 s grid s, require A and B each in a regular train (RC) that started in the joint window at least 5 s earlier. Intervals include start and exclude end. Require finite depth_first and pitch_first for both. The cue is A's current RC ending in (s,s+15]. Control is the same train continuing. Decide at t = s+15+D, where D is 30 s on 182 and 38 s on 186, fixed lags from #385. Require B still in that very RC at t. Record earlier losses and censor decisions without joint coverage through t+91 s. Never use current train averages, final detection counts or nextLabel as predictors.

Three outcomes use the first end of that B train. If it ends by t+90 s and the next positive mark is BUZZ starting within 1 s of its end, score a direct switch. Otherwise an end by then counts as another exit, including restarts and uncertain gaps. If the train continues beyond t+90 s retain it as continuing. Reconstruct adjacent marks. Report separately which other exits have no new mark for ten seconds where follow-up permits.

## Forecast and retirement

Use 25 nearest windows from the other pair by Manhattan distance. Break ties by B tag then s. For B use age at t capped at 300 s /120, initial depth /500, initial pitch in radians, and recent exit mix. For this mix use the last five earlier RCs starting in joint coverage and ending at least 1 s before the current RC began. Enter (1 + direct switches)/(2 + number) and number /5. Shared history adds those same features for A at s, plus an indicator for s at or after the first scheduled transmission (89640 and 117120 s). The histories use only prior marks. No continuous noise measure is available. Estimate each outcome as (1 + count)/28.

On an A ending move five probability points from other exit to direct switch, capped by available mass. Compare unmodified shared history, B alone and the reverse move capped likewise. Primary score is the sum of three squared probability errors averaged over **cue-positive** decisions per date. Also report all decisions, distinct B trains and counterexamples.

Require at least 30 cues, 30 controls, 20 distinct warned B trains and five distinct warned B trains for each exit type per date. Otherwise inconclusive. Retire on any supported date with nonpositive gain against shared history. A candidate must improve by at least 0.002 over shared on each date, beat both other rivals and retain positive shared gain omitting any UTC decision hour. Otherwise inconclusive. No revisions after scoring.

Check the earliest warning per B train, A endings without an immediate buzz and the pre-transmission windows with t+91 before exposure. Separately rebuild with tag b shifted ±2 s in each pair and with both lags increased by 30 s. Report the measured sensitivity, without upgrading a failed prediction. Check independently from raw rows and keep all locators reproducible.
