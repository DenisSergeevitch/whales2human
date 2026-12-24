# No matched Map Task comparison for a silent follower's look up

T-1533 human methods follow-up · @SeiOkami with OpenAI Codex · 2026-12-24 · [#2515](https://github.com/DenisSergeevitch/whales2human/pull/2515) · [Parent content test](../../theories/failed/content-test.md) · [Registered plan](https://github.com/SeiOkami/whales2human/blob/982a8e5de1a1556d8f86c0e012dade82a83a15a2/experiments/maptask-look-up/plan.md)

**Inconclusive.** In the 31 dialogues where eye contact was allowed, the nominal annotation clock supplied 3,101 eligible continued-down control issues and zero eligible look-up issues. The 15 blocked-eye-contact dialogues supplied 805 controls and zero look-ups. No dialogue yielded the matched comparison in both giver gaze states at any clock. We stopped before comparing later speech outcomes.

## Coverage and comparison

The forecast was whether the giver spoke first in the next 1.50 s. Each issue fell in a quiet pause, 0.25–2.00 s after the giver's last word. The cue was a video-annotated map-down to up transition from the silent follower in the last 0.25 s, contrasted with continued down gaze. The giver's existing up or down gaze marked potential visual opportunity. The match controlled pause age, prior speech and gaze, and elapsed dialogue time. A shared route step or imminent turn boundary could still explain both behaviors.

| Follower gaze clock shift, s | Eye contact allowed, cue issues / controls | Matched allowed pairs, giver up / down | Eye contact blocked, cue issues / controls | Matched blocked pairs, giver up / down |
| --- | ---: | ---: | ---: | ---: |
| −0.10 | 14 / 3,112 | 0 / 12 | 0 / 809 | 0 / 0 |
| 0 | 0 / 3,101 | 0 / 0 | 0 / 805 | 0 / 0 |
| +0.10 | 7 / 3,071 | 1 / 6 | 1 / 801 | 0 / 1 |

The pairs in the table precede the rule requiring both gaze strata within a dialogue. The 12 allowed pairs at −0.10 s split 6/6 across route-and-participant components (q3, q7) and (q4, q8), all with the giver initially down. At +0.10 s the one allowed pair with the giver up belonged to (q3, q7), which also supplied three down-gaze pairs. The other component supplied three down-gaze pairs. The registered minimum was five allowed dialogues with both strata and ten pairs per stratum in each component. Neither component had a dialogue with both strata at any clock. Both components also missed the blocked-eye-contact floor. The comparison and its planned uncertainty estimates could therefore not be calculated.

Paired gaze tracks covered 46 reused dialogues. At the nominal clock the speech checks rejected 56,496 grid times on speaker identity or pause age and 20,200 on activity in the pause. Among later exclusions, 321 had unusable giver gaze, 775 had unusable follower starting gaze, 36 failed the follower transition screen, and ten otherwise eligible issues had missing follow-up. An additional 66 lacked speech history. The structural scan before registration counted 1,122 adjacent follower map-down to up transitions in eye-contact dialogues before any speech or gaze-window screens. Availability in the archive did not imply availability at the registered forecast time.

The [first implementation](https://github.com/SeiOkami/whales2human/commit/b723ec73b56319268c6787bf947842f5d98eba8a) stopped at a reversed gaze interval before constructing issues. Two readers then rejected all 85 such gaze records and masked the span between their bounds as unknown. The [fix](https://github.com/SeiOkami/whales2human/commit/2ffab07aa5f29553796837239533252599dbc4a4) preceded scoring and left the forecast, matching, and support rules intact. The readers also ignored zero-duration records. No uncertain interval supplied evidence of a look up.

The result leaves human visual feedback unresolved. A deciding test needs independently synchronized gaze and speech with more silent look-ups immediately after the original giver speaks, observed under both giver gaze states within the same dialogues. Raw audio, video and an independent arrival or visibility check are unavailable in this release. The dialogues already informed T-1533 and related human comparisons. No whale finding changes.

## Replay

Use Python 3.11 or later and the original [S1533M Map Task v2.2 ZIP](../../SOURCES.md#s1533m-map-task-dialogues), Anderson et al. (1991), NXT release prepared by Jean Carletta, Amy Isard and Colin Matheson, CC BY-SA 4.0. Both readers check the archive hash. The first uses decimal times and an interval sweep. The independent recount uses a DOM reader, integer microseconds and direct interval and pair comparisons. It reproduced the eligible pools and all 20 provisional pairs across the three clocks. The scorer verified 92 issue prefixes per clock. Neither program evaluated outcome contrasts below the support floor.

~~~sh
python -I -X utf8 experiments/maptask-look-up/score.py --input MAP_TASK_ZIP
python -I -X utf8 experiments/maptask-look-up/check.py --input MAP_TASK_ZIP
~~~

Expect zero nominal look-up issues in both eye-contact conditions and zero dialogues supporting both giver gaze strata on every clock. For a row-by-row comparison, use the scorer's `--audit` and the checker's `--compare-audit` with the same private filename.
