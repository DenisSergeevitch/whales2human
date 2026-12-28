# Addressing, interruption and return in AMI

The registered exploratory human control passed. Adding the marked addressee lowered equal-team Brier loss from **0.234908 to 0.223730** across 297 interrupted cues and eight held-out scenario teams. The interrupted speaker returned in 94/207 addressed cues and 23/90 cues addressed to someone else. The broader control also improved, from **0.141748 to 0.137608** across 3,205 cues. The meetings were reused and no whale track changed.

## Interrupted speaker

In the [first-commit plan](plan.md), B starts an individually addressed act while A is speaking. When B finishes, A has already paused for at least 200 ms. A return is a word onset on A's channel in the next two seconds, including returns after someone else spoke first. Both models know cue duration and type, meeting time, recent speech and A's pause and run history. The added model also knows whether B addressed A.

[#3221](https://github.com/DenisSergeevitch/whales2human/pull/3221) compared the first speaker with the most recent speaker and found 42 versus 7 among 73 resolved cases. [#2486](https://github.com/DenisSergeevitch/whales2human/pull/2486) forecast opening pace. This control follows the same incumbent's return. [#1419](https://github.com/DenisSergeevitch/whales2human/pull/1419) already used AMI for timing.

The 297 interrupted cues span 8 teams with at least three cues of each address status per team. The mixed strata contain 59 cues across 8 teams and admit 716,636,159 non-observed assignments. Gain was +0.011177, above the registered +0.005 gate. Omitting and fully refitting without each team yielded gains of +0.008050 to +0.013664. Omitting IS1006, the largest group, gave +0.010085. 37/999 reassignments matched or exceeded the observed mixed-stratum gain of +0.019703 (p = 0.038). Counting word onsets within 50 ms of either horizon edge first as excluded and then as included gives 92–96 addressed returns and 23 bypassed returns.

## Broader calibration

Among all eligible individually addressed acts, predict whether each listener enters after a 200 ms pause. All 9,615 candidate rows stay with their cues, and folds hold out entire teams. Omitting and fully refitting without each team yielded gains of +0.003347 to +0.004575. Omitting IS1006, the largest group, gave +0.004162. 0/999 reassignments matched or exceeded the observed mixed-stratum gain of +0.003679 (p = 0.001). This comparison spans 2,914 cues in mixed strata. Gains by predecision speech history follow.

- Incumbent, 1,754 rows and 328 entries, gain +0.001086.
- Recent, 4,138 rows and 1,077 entries, gain +0.006317.
- Quiet, 3,723 rows and 412 entries, gain +0.002770.

| Team | Interrupted cues (addressed) | Interrupted Brier before → after | Broad cues | Broad Brier before → after |
| --- | ---: | ---: | ---: | ---: |
| ES2008 | 17 (9) | 0.207652 → 0.184697 | 235 | 0.129370 → 0.126046 |
| ES2009 | 38 (29) | 0.218471 → 0.205386 | 538 | 0.137653 → 0.136497 |
| IS1000 | 16 (7) | 0.240295 → 0.221168 | 212 | 0.157140 → 0.155435 |
| IS1001 | 30 (22) | 0.245638 → 0.241841 | 266 | 0.125172 → 0.115939 |
| IS1003 | 51 (31) | 0.246029 → 0.244275 | 419 | 0.153758 → 0.147601 |
| IS1006 | 59 (44) | 0.263623 → 0.250517 | 614 | 0.167726 → 0.163988 |
| IS1008 | 33 (27) | 0.220806 → 0.216190 | 460 | 0.109482 → 0.105855 |
| TS3005 | 53 (38) | 0.236746 → 0.225769 | 461 | 0.153681 → 0.149505 |

## Coverage and limits

Of 14,167 dialogue acts, 5,296 lacked an addressee, 5,248 lacked an eligible single addressee and 418 failed the channel-edge screen. Among the remaining cues, 1,639 had no incumbent, 197 had ambiguous incumbents and 335 had an incumbent too near the onset boundary. Another 665 failed the pause screen and 72 had returns already underway by the decision. This left 297 incumbent cases. Coverage was established by timed lexical marks from separate participant channels. The covered intervals for 19 interrupted and 163 broad cues overlap a transcriber gap, and bracketed annotations cannot verify continuous audio.

Act ends and address labels were annotated retrospectively. Annotators may have inferred the addressee from the ensuing exchange, so the permutation comparison cannot establish when the information became available to participants. The cue also had to leave the incumbent paused at the decision. This is a conditional association in reused human meetings. With independent data, establish who was addressed from evidence bounded by the decision time and record continuous channel coverage through follow-up.

## Source and replay

[SAMI](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#sami-human-meetings) credits Jean Carletta and colleagues, the AMI annotators, and the source release. AMI data and annotations are CC BY 4.0. The pinned file is distributed as 1.6.2 and its internal README says 1.7. Both programs verify the complete archive SHA-256. They use word timing, dialogue acts, and the roster XML. Source rows, transcript words and names stay private. This analysis was conducted locally before a public Draft.

Tested on Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. From the repository root:

```sh
python -I -X utf8 experiments/recheck-ami-addressed-incumbent-resumption/score.py path/to/ami_public_manual_1.6.2.zip
python -I -X utf8 experiments/recheck-ami-addressed-incumbent-resumption/check.py path/to/ami_public_manual_1.6.2.zip
```

The independent checker uses a second XML parser, rederives all cue and candidate outcomes, and refits with Newton's method. Both replay the sampled assignments. Use the scorer's optional `--cases path/to/private-cases.json` to save every opportunity, exclusion and probability miss. A probability of at least 0.5 is an entry prediction. Supplying that private file to the checker compares case IDs, features, outcomes, misses and fitted probabilities.

On 2026-12-26 two runs stopped during broad permutations because the optimizer reported line-search failure or precision loss close to the optimum. The same ridge objective was evaluated after checking the gradient and refining with exact local curvature. The frozen eligibility, model, splits and assignments were preserved.
