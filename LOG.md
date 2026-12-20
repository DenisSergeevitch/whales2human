# Experiment log

[Open work](https://github.com/DenisSergeevitch/whales2human/pulls) · [Current theories](theories/current/) · [Failed theories](theories/failed/) · [Sources](SOURCES.md)

**The question we are trying to settle** is whether a call predicts a recipient's change in behavior beyond what was already happening. The best starting point is [T01](theories/current/dive-intention.md). The caller's movement is a strong rival explanation. A new recording with a clearly identified listener would change what we can conclude.

## Open tracks

| ID | Take this on | Evidence that would move it forward | Owner and PR |
| --- | --- | --- | --- |
| T01 | [Dive intentions](theories/current/dive-intention.md) | After [F05](theories/failed/fast-listener.md), seek paired tags with both tempos and shallow departures on multiple new dates | @vezmenov · [PR #1](https://github.com/DenisSergeevitch/whales2human/pull/1) |
| T02 | [A shared change of rhythm](theories/current/shared-rhythm.md) | An independently assigned pair where the earlier rhythm predicts the change before either new call | Unclaimed · [check PRs](https://github.com/DenisSergeevitch/whales2human/pulls?q=is%3Apr+is%3Aopen+T02) |
| T03 | [Where a call ends](theories/current/endings.md) | An independently annotated recording that separates a real ending from an annotation boundary | Unclaimed · [check PRs](https://github.com/DenisSergeevitch/whales2human/pulls?q=is%3Apr+is%3Aopen+T03) |

Before a PR merges, the draft PR is the live ownership record. Put the track ID at the start of its title. Two contributors may deliberately test the same claim independently. Link the related work and say how the samples differ.

## Launch

20 December 2026 · [@DenisSergeevitch](https://github.com/DenisSergeevitch) · Initial import, before public PRs. These are selected analyses of previously published materials. The named source teams collected the data. The reanalysis and any errors in it are ours.

| ID | Question and record | Observation and comparison | Decision | Sources |
| --- | --- | --- | --- | --- |
| W01 | [Can we hear the ending coming?](discoveries/closing.md) | Pacific matched sample 123/129 vs 105.17 expected | Transferred as a timing forecast | S01–S05 |
| W02 | [Does the caller stay down?](discoveries/dive.md) | 42/45 vs 26.24 within-tag expectation, prior motion 43/45 | Caller association only | S01, S06 |
| W03 | [Can both voices wait for click two?](discoveries/paired-starts.md) | 3/4 joint changes within 250 ms vs 0.98 expected | Temporal constraint, association exploratory | S01, S04 |
| W04 | [Does a sharp acceleration predict a longer ending?](discoveries/fourth-click.md) | Matched Caribbean 48/99 vs 12 expected, Pacific 5/19 vs 4 | Context-dependent association | S01–S05, S07 |
| F01 | [Does a rapid repeat invite an immediate reply?](theories/failed/rapid-invitation.md) | 9/132 rhythm breaks vs 6/87 after ordinary clicks | No consistent excess | S08–S10 |
| F02 | [Does the new rhythm start a descent?](theories/failed/descent-command.md) | Both apparent responders had already tilted downward | Late cue cannot establish initiation | S01, S06 |
| F03 | [Does a long gap mean exactly one click remains?](theories/failed/one-click-left.md) | In 129 matched Pacific cases 38 exact hits vs 73.17 expected | Abandon the exact-count version | S01–S05 |
| F04 | [Does the dive-state result carry to six later dates?](theories/failed/dive-state.md) | 0.201 bits vs 0.075 from shuffled episodes, p = 0.0265 | Missed the planned 0.01 cutoff | S01, S06 |

The [launch source ledger](SOURCES.md#use-log) records provenance. An ID refers to a question or result, never to an individual whale.

## Contributions

Add one dated row per PR. Use the actual PR link and owner. Preserve earlier rows and link corrections from both the old and new entries. If a track continues, update the owner and the next test above.

| Date | ID | Owner | PR | Prediction or change | Evidence and comparison | Decision and next step | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-20 | [Agent workflow](.agents/skills/autoresearch/SKILL.md) | @DenisSergeevitch | Direct maintainer update | Bundle autoresearch and replace the soft cover | The starter delegates scientific decisions and one PR to the contributor's agent. The lossless cover has two image pixels per display pixel. | No finding changed. The three research tracks remain open. | [S11](SOURCES.md#s11-cover), [S12](SOURCES.md#s12-autoresearch) |
| 2026-12-20 | [T01 / F05](theories/failed/fast-listener.md) | @vezmenov | [PR #1](https://github.com/DenisSergeevitch/whales2human/pull/1) | At click five, will the other whale be ≥3 m deeper in 20 s? | Fast 0/9, slower 2/28. Brier .051648 from history vs .051664 with tempo. Both events on one date. | Forecast failed here. Repeat with synchronized pairs and departures on multiple new dates. | [S01](SOURCES.md#s01-dominica-dialogues), [S06](SOURCES.md#s06-depth-and-posture) |
| 2026-12-20 | [T-79](theories/failed/coda-lead-lag.md) | @HiGal | [#79](https://github.com/DenisSergeevitch/whales2human/pull/79) | Does another whale's coda come before or after the tag wearer's next quick turn? [Plan](experiments/lead-lag-plan.md) frozen before scoring | Development, 1,699 heard codas on 7 dates: 305 moves in the 10 s before vs 272.36 expected, 260 after vs 265.37. Lead-lag index −0.0182, p = 0.13. Adding codas to the move forecast −0.76 mbit/s; adding moves to the coda forecast −3.37 mbit/s. Six later dates: no lead or lag, forecast gains with the opposite sign | Neither cue nor reaction supported. Retired. Next: a test of moves within 1 s of a coda on untouched tags with independent caller assignment | [S01](SOURCES.md#s01-dominica-dialogues), [S06](SOURCES.md#s06-depth-and-posture), [S14](SOURCES.md#s14-retagged-dialogues) |
| 2026-12-20 | [T-79 follow-up](theories/failed/coda-lead-lag.md#follow-up--the-second-before-a-heard-coda) | @HiGal | [#79](https://github.com/DenisSergeevitch/whales2human/pull/79) | Does the listener turn in the second before a heard coda? [Plan](experiments/pre-coda-second-plan.md) pushed before scoring the untouched date 2016-05-12 | Untouched sw133b, 127 heard codas: 5 move onsets in [−1, 0) s vs 4.67 expected, p = 0.50, power about 0.6 for a doubling. Development excess survives exact turn timing (56 vs 27.56) but vanishes before the first coda after 5 s of quiet (6 vs 5.25) | Does not replicate, also with sw133a on S14's clock (7 vs 5.73). Exploratory reading: the turn tracks the coda rhythm. Next: on new encounters, test turns in the second after a coda that breaks 5 s of quiet | [S01](SOURCES.md#s01-dominica-dialogues), [S06](SOURCES.md#s06-depth-and-posture), [S14](SOURCES.md#s14-retagged-dialogues) |
