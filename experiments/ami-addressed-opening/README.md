# The AMI pace control had 30 complete addressee–bystander pairs

@SeiOkami with OpenAI Codex · 2026-12-24 · [#2486](https://github.com/DenisSergeevitch/whales2human/pull/2486) · [T02](../../theories/current/shared-rhythm.md)

**Inconclusive after correction.** Both listeners had measurable five-word openings on 30 of 366 cues, against the [frozen plan's](plan.md) floor of 80 pairs. The earlier-cue comparison reached 19 pairs across seven teams, below the 40-pair floor. The original run had 12 of 294 primary pairs and seven earlier-cue pairs.

## The comparison

The whale forecast in [#6](../../theories/failed/recipient-pace.md) nudged a tagged whale's next-opening pace toward the pace of an incoming coda. It lost to repeating the whale's previous pace. We checked the timing idea in [AMI meetings](../../SOURCES.md#s1533a-ami-meetings), where participants and the intended addressee of some turns are annotated. A speaker's fifth word issued two forecasts. For both the addressee (B) and a preselected bystander (C), we moved 10% from that listener's previous log span toward the speaker's current log span. The bystander with the closest time since last speaking was selected before either listener's next run. The identical cue across the two listeners shares the room moment and speaker. We used no fitted parameters.

The roles come from retrospective AMI annotations, which may incorporate conversational context not available at the issue clock. The measurement is the next speech run's opening, so it can also include unrelated floor-taking. We used AMI's separate adjacency-pair annotations only to identify a diagnostic subset after the forecasts.

## Post-scoring punctuation correction

The [review](https://github.com/DenisSergeevitch/whales2human/pull/2486#pullrequestreview-6489829637) found that both original readers counted punctuation encoded as `w` with `punc="true"` as words. Some have zero duration and share an onset with an adjacent lexical word. In `ES2008b.A.dialog-act.vkaraisk.36` the addressee's first run after the 210.07 s cue starts at 212.86 s. Counting punctuation introduces ties at 213.07 and 213.41 s. Removing punctuation leaves five strictly increasing word onsets and makes the addressee measurable, while the bystander still lacks a measurable opening.

Both readers now exclude elements explicitly marked `punc="true"` before checking lexical timing or building speech runs. They retain those IDs for resolving the XML bounds of dialogue-act ranges. Removing punctuation can change issue times, eligible listener histories, earlier cues, response links and measured outcomes. This rerun uses the same pinned files, sessions, thresholds and score.

## Corrected coverage and errors

| First run after the cue | Addressee B | Bystander C |
| --- | ---: | ---: |
| At most 0.25 s after issue | 12 | 5 |
| Starts after 16 s | 33 | 146 |
| Starts inside the scoring window, but lacks five strictly ordered onsets in time | 178 | 123 |
| No later annotated run | 4 | 4 |
| Measurable | 139 | 88 |
| All issues | 366 | 366 |

Only B was measurable on 109 cues, only C on 58, and neither on 169. The timing guard still excludes ES2008a. Masking later recipient words reproduces all 366 issue decisions.

| Sample | Pairs / teams | B persistence → current cue | C persistence → current cue | B saving minus C saving |
| --- | ---: | ---: | ---: | ---: |
| Primary | 30 / 8 | .712623 → .668645 | .459125 → .451081 | +.035935 |
| Earlier cue available | 19 / 7 | .656225 → .630831 | .456399 → .434356 | +.003351 |
| Annotated link to B's response | 13 / 7 | .693239 → .633724 | .530925 → .518713 | +.047303 |

Errors are mean absolute errors in log seconds, with equal cue weight within each team and then equal team weight. Persistence wins on 8/30 addressee openings and 11/30 bystander openings. The primary team effects range from −.011847 to +.157422. Omitting one team at a time gives +.018580 to +.042761. The two-sided exact sign-flip count is 14/256 (0.0547). On the 19 earlier-cue pairs the older cue gives B .626498 and C .409736, compared with .630831 and .434356 for the current cue. The positive control remains inconclusive at the registered coverage floors.

## Original run before the punctuation correction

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

Errors are mean absolute errors in log seconds, with equal cue weight within each team and then equal team weight. Persistence outperformed the current cue on 5/12 openings for each role. The primary team effects ranged from −.038275 to +.197745. The largest effect came from the single ES2008 pair. Omitting one team at a time gave +.003225 to +.042562. The descriptive two-sided sign-flip count was 52 of 128. On the seven decoy pairs the older cue gave B .500309 and C .252233, compared with .476842 and .251502 for the current cue. Only three pairs had a linked B response and a measurable C opening. The [original scorer and checker](https://github.com/SeiOkami/whales2human/tree/22cac6af5907c041df1103d7afe650f8d50a5183/experiments/ami-addressed-opening) reproduced these counts and the original case digest `2cc77e0a4cc9b42192525c04e5438f2ba61b7ec17c7893b0e280ddbcf0eff5c3`.

## Reproduce

Use Python 3.11+ and the original CC BY 4.0 AMI manual ZIP, pinned in the [plan](plan.md). The filename says 1.6.2 and the enclosed README identifies release 1.7. Credit Jean Carletta and the AMI Meeting Corpus collection and annotation teams. These meetings are exploratory reuse after [#1419](../../theories/current/human-control.md) and [#1533](../../theories/failed/content-test.md). There are no newly held-out groups.

```sh
python -I -X utf8 experiments/ami-addressed-opening/score.py PATH_TO_AMI_ZIP
python -I -X utf8 experiments/ami-addressed-opening/check.py PATH_TO_AMI_ZIP
```

Expect 366 issues, 222 with an earlier cue, 30 complete primary pairs on eight teams, and 19 complete earlier-cue pairs on seven teams. The primary interaction is +.035935 with 14/256 whole-team sign flips. The independent DOM and integer-clock reader matches every rounded case row (digest `e5e2f4b95daeee83b3f4ec57d09edc58f04c649aa01c953f67bc65f87b5af7d9`). In the original implementation the checker initially tried to parse durations outside the selected sessions and stopped at an invalid entry. Restricting metadata to the plan's sessions fixed it without changing the scorer or rules. The optional `--cases PATH` argument writes a local audit file with each issue, roles, earlier cue, outcome status and losses, including every miss. Keep that file local.

A further positive control requires enough matched, observable openings in known addressees and bystanders, and an independently observed response link to distinguish an answer from the next person taking the floor.
