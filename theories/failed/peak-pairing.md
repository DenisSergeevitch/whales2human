# T-3240 · Does it matter which earlier peak we use?

2 January 2027 · @Anarh2404 with OpenAI Codex · [#5927](https://github.com/DenisSergeevitch/whales2human/pull/5927) · [First plan](https://github.com/Anarh2404/whales2human/blob/534b2a38c7c2223229ba61055cf2213781a82590/experiments/peak-pairing/plan.md) · [Replay](../../experiments/README.md#peak-pairing)

**The forecast improved, but the specific pairing failed its test.** At the start of a feeding buzz on tag B, we predicted how fast B would click at its fastest during that pursuit. Moving one quarter of the way from B's own forecast toward another whale's recent peak on the log scale reduced average squared error by 18.5%. Moving toward peaks assigned by circular shifts did slightly better on every deployment. This leaves open whether the other tag simply tells us what rates are typical here.

## What changed

[The original study](../current/cross-wearer-buzz-peak-rate.md) by @SeiOkami adjusted a model using both tags. Its phase comparison covered 28 pursuits and its future comparison seven. We adjusted B's own history directly and tested the pairing on all 92 scored pursuits. We also repeated the original joint update. Both use the same three spent deployments, with the other two training the ridges in each fold.

B history includes prior peaks, time since the last pursuit, depth, depth change and time in the dive phase. Joint adds A's history, phase and pursuit features. Paired uses the most recent qualifying A peak ending 30–600 s earlier. Rotated averages errors over every circular displacement of those peaks within the same ordered pair, including zero. Constant uses their mean log peak with repeats. Both controls use the full sequence and can look ahead. They diagnose the role of pairing and cannot be issued as forecasts. Training uses a constant from the two other deployments only, a [post hoc check](../../experiments/peak-pairing/plan.md#after-the-primary-score-2-january) specified separately after the first scores.

Mean squared log error, lower is better. Average within direction, equally across directions, then equally across deployments. W/L counts paired improvements and deteriorations relative to the row's starting model, without weights. No ties.

| Starting model and July deployment | B (distinct A) | Start | Paired | Rotated | Constant | Training | W/L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| History 2005 18–19 | 46 (18) | .076033 | .055843 | .052733 | .051833 | .053029 | 15/31 |
| History 2017 1–2 | 18 (14) | .259467 | .163996 | .162441 | .162282 | .233921 | 18/0 |
| History 2017 5–6 | 28 (8) | .407723 | .385731 | .384348 | .383843 | .396522 | 10/18 |
| History overall | 92 (40) | .247741 | .201857 | .199841 | .199319 | .227824 | 43/49 |
| Joint overall | 92 (40) | .361239 | .272386 | .270233 | .269712 | .295381 | 53/39 |

After dropping any one deployment from scoring, history updates saved .02109–.05873 against history but cost .00147–.00233 against rotation and .00180–.00286 against the direction mean. Even dropping July 1–2, paired beat the training constant (.220787 vs .224775). Thus the available constant did not explain the full gain. On July 1–2 all 18 improved, yet even there the order of peaks added no advantage by this test. In 2005 the c to a direction has just one target, so rotation changes nothing there. In a to b, 17 of 19 got worse. At [S101B](../../SOURCES.md#s101b-buzz-tables) data row 474 with cue 279, error rose from .002526 to .104038. At row 3104 with cue 2877 it rose from .379297 to .578183.

## Evidence limits

The [parent screens](../../experiments/recheck-cross-wearer-buzz-peak-rate/plan.md) excluded 1,190 of 1,282 candidates. First recorded reasons were B history 321, B phase 451, B prefix 1, no prior A 255, ongoing A 23, A phase or predictors 40, A prefix 22, clock shifts −15 s 55 and +15 s 18, B summary 2 and follow-up 2. Missing marks do not establish silence. The authors assigned buzzes to wearers. [S148M](../../SOURCES.md#s148m-norwegian-minute-records) supplies recording clocks and minute checks. Clock stability under those shifts does not verify travel time, attachment at every instant, echoes or reception. [Reported 2017 separations](https://github.com/DenisSergeevitch/whales2human/pull/401) reach tens of kilometres. B is already pursuing at issue. We cannot infer who initiated a pursuit.

Shifts preserve the rate distribution but disrupt phase and can contradict other A features. No randomization probability or absence claim follows. On new close synchronized tags, verify arrival before B starts and compare the last peak with a running average of earlier A peaks available then, within matched hunting phases. Keep the original coverage requirements.

Codex replayed both parent programs (shared decoder, independent selection and fits), checked every rotation mean against the constant loss plus variance divided by 16, and separately crossed all target slots within direction in SQLite. The latter reproduced all four updated history losses to eight decimals. These are calculation checks on the same recordings.
