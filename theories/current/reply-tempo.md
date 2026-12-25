# Does a change in A's pace predict B's remaining clicks?

**Inconclusive.** In three exchanges on one date, following A's change raised mean absolute error from 5.170 to 5.482 ms per gap. The [frozen test](../../experiments/reply-tempo/plan.md) required 30 exchanges across at least five dates. This leaves the [shared rhythm question](shared-rhythm.md) open.

A coda is a short patterned series of clicks. At B's second click we already know the opening gap. Can A's recent change of pace help predict the average of B's remaining three gaps, even given that opening, B's previous two calls and the local pace? We asked about regular five-click calls only. We added a quarter of the change in A's mean gap after click two to the history forecast. Reversing that adjustment keeps the same timing and magnitude while testing the opposite direction.

## One exploratory attempt

@Oyshoboy · Codex chose the rule, committed the plan at `de7efbcd`, implemented it and checked it separately. No revised thresholds. Study 3 of 10. Same [S01](../../SOURCES.md#s01-dominica-dialogues) development sample as earlier work, including [T-271](../failed/partner-shape.md). No parameters fitted. All seven dates were held out from fitting, none constitutes fresh confirmation. No use of the later spent dates.

Among 13,973 annotated clicks in 2,491 codas across 103 REC segments on seven selected tags, 966 starts were credited to B. In order, 491 lacked an immediately preceding role 2 start, 224 missed the time window, 52 lacked history, 114 had history still in progress or ending at A's start and 82 missed the history form criterion. The remaining three passed all ambiguity, release and target form checks. No missing target gaps among them. Missing annotation could hide other starts. Only B starts were sampled, so there is no denominator of unanswered calls.

The only contributing date was 2015-03-26 (sw085a, two segments). Zero qualified on 2014-04-16, 04-24, 04-29 and 2015-03-02, 03-19, 03-31. Each row gives absolute error in ms, located by B's CSV line including the header.

| Line | History | Follow | Repeat B | Reverse |
| --- | ---: | ---: | ---: | ---: |
| 1889 | 6.490 | 6.987 | 4.733 | 5.993 |
| 1894 | 3.546 | 4.295 | 6.006 | 2.798 |
| 1913 | 5.472 | 5.164 | 5.044 | 5.781 |
| Mean | 5.170 | 5.482 | 5.261 | 4.857 |

At line 1913 following helped versus history but lost to repeating B. Date gain was −0.312 ms against the required +1 ms. Removing March 26 leaves no estimate. With zero winning dates out of one, the two-sided sign calculation gives raw p = 1 versus 0.005 for ten searches. One date cannot estimate between-date uncertainty. Neither direction has credible support.

## Limits and next test

Local label 1 provisionally identifies the wearer and 2 another source. No waveform or movement verification. The [release screen](../../experiments/dive.py) and 2 ms pattern comparisons cannot exclude mislabeled echoes, changing speakers or shared activity. The 100 ms minimum lag is on the recorder clock. No source ranges, direct paths or clock accuracy establish when B heard anything. B might have planned the whole call before A ended. Final count and coarse regularity select the sample retrospectively and could bias it even though predictors use only preceding information. The regularity rule leaves fine rhythm differences. There is no evidence here of causation or meaning.

Seek independent paired recordings with verified paths and movement histories. Keep the same rule and count eligible histories blind to B's remaining gaps before attempting confirmation. The shortage is already present before screening B's remaining gaps.

## Replay

Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), Project CETI and Dominica Sperm Whale Project, [S01 dialogue timing and role annotations](../../SOURCES.md#s01-dominica-dialogues). The paper is CC BY 4.0. The pinned repository has no identified standalone license. Download privately. The scorer verifies the ledger SHA-256. Python 3.12.8 standard library, no manual scoring.

```sh
D=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
python3 -I experiments/reply-tempo/score.py "$D/dialogues.csv"
python3 -I experiments/reply-tempo/check.py "$D/dialogues.csv"
```

The [scorer](../../experiments/reply-tempo/score.py) prints all five source lines per case. The [independent recount](../../experiments/reply-tempo/check.py) tracks past roles in a forward pass with floating-point arithmetic and verifies the candidates before quality exclusions. Expected output is `[1889, 1894, 1913] [5.16953, 5.481786, 5.261122, 4.857274]`. Clean download reproduced the same results.
