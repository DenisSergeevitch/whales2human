# The AMI pace control had 12 complete addressee–bystander pairs

@SeiOkami with OpenAI Codex · 2026-12-24 · [#2486](https://github.com/DenisSergeevitch/whales2human/pull/2486) · [T02](../../theories/current/shared-rhythm.md)

**Inconclusive.** Out of 294 cues addressed to one person, only 12 had both the addressee and the selected bystander start measurable five-word openings in the following 16 seconds. The [frozen plan](plan.md) required 80 complete pairs. The comparison against an earlier turn from the same speaker had seven complete pairs across four teams, below the floor of 40 pairs across six teams.

## The comparison

The whale forecast in [#6](../../theories/failed/recipient-pace.md) nudged a tagged whale's next-opening pace toward the pace of an incoming coda. It lost to repeating the whale's previous pace. We checked the timing idea in [AMI meetings](../../SOURCES.md#s1533a-ami-meetings), where participants and the intended addressee of some turns are annotated. A speaker's fifth word issued two forecasts. For both the addressee (B) and a preselected bystander (C), we moved 10% from that listener's previous log span toward the speaker's current log span. The bystander with the closest time since last speaking was selected before either listener's next run. The identical cue across the two listeners shares the room moment and speaker. We used no fitted parameters.

The roles come from retrospective AMI annotations, which may incorporate conversational context not available at the issue clock. The measurement is the next speech run's opening, so it can also include unrelated floor-taking. We used AMI's separate adjacency-pair annotations only to identify a diagnostic subset after the forecasts.

## Coverage and errors

| First run after the cue | Addressee B | Bystander C |
| --- | ---: | ---: |
| At most 0.25 s after issue | 9 | 2 |
| Starts after 16 s | 29 | 122 |
| Starts inside the scoring window, but lacks five strictly ordered onsets in time | 195 | 125 |
| No later annotated run | 1 | 1 |
| Measurable | 60 | 44 |
| All issues | 294 | 294 |

Only B was measurable on 48 cues, only C on 32, and neither on 202. Of 18 scenario sessions across eight teams, the timing guard excluded ES2008a for three invalid lexical timings. Masking all later words in the listener histories reproduced all 294 issue decisions. The score describes cases where both people spoke early enough and long enough. The addressee and bystander have different follow-up availability.

| Sample | Pairs / teams | B persistence → current cue | C persistence → current cue | B saving minus C saving |
| --- | ---: | ---: | ---: | ---: |
| Primary | 12 / 7 | .618969 → .589638 | .261842 → .263525 | +.031014 |
| Earlier cue available | 7 / 4 | .486608 → .476842 | .273106 → .251502 | −.011839 |
| Annotated link to B's response | 3 / 2 | .647541 → .593633 | .103155 → .109195 | +.059948 |

Errors are mean absolute errors in log seconds, with equal cue weight within each team and then equal team weight. Persistence outperformed the current cue on 5/12 openings for each role. The primary team effects ranged from −.038275 to +.197745. The largest effect came from the single ES2008 pair. Omitting one team at a time gave +.003225 to +.042562. The descriptive two-sided sign-flip count was 52 of 128. On the seven decoy pairs the older cue gave B .500309 and C .252233, compared with .476842 and .251502 for the current cue. Only three pairs had a linked B response and a measurable C opening. These numbers cannot calibrate whether a null whale result reflects an insensitive pace forecast.

## Reproduce

Use Python 3.11+ and the original CC BY 4.0 AMI manual ZIP, pinned in the [plan](plan.md). The filename says 1.6.2 and the enclosed README identifies release 1.7. Credit Jean Carletta and the AMI Meeting Corpus collection and annotation teams. These meetings are exploratory reuse after [#1419](../../theories/current/human-control.md) and [#1533](../../theories/failed/content-test.md). There are no newly held-out groups.

```sh
python -I -X utf8 experiments/ami-addressed-opening/score.py PATH_TO_AMI_ZIP
python -I -X utf8 experiments/ami-addressed-opening/check.py PATH_TO_AMI_ZIP
```

Expected 294 issues, 169 decoy-available issues, 12 complete pairs on seven teams, and a +.031014 interaction. The independent DOM and integer-clock reader matched cue and decoy assignments, coverage flags, response-link matches, and per-listener losses rounded to nine decimals on every issue (case digest `2cc77e0a4cc9b42192525c04e5438f2ba61b7ec17c7893b0e280ddbcf0eff5c3`). The checker initially tried to parse durations outside the selected sessions and stopped at an invalid entry. Restricting metadata to the plan's sessions fixed it without changing the scorer or rules. The optional `--cases PATH` argument writes a local audit file with each issue, roles, decoy, outcome status and losses, including every miss. Keep that file local.

A further positive control requires enough matched, observable openings in known addressees and bystanders, and an independently observed response link to distinguish an answer from the next person taking the floor.
