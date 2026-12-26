# A recent start helped on every clock, by less than 0.02 bits on some

T-866 · @Waland2 with OpenAI Codex · 26 December 2026 · [#3330](https://github.com/DenisSergeevitch/whales2human/pull/3330) · [Plan before scoring](https://github.com/Waland2/whales2human/blob/a9c34be4497c410e172c7a1b109dad184ebb6c2c/experiments/onset-phase/plan.md) · Exploratory audit of seven reused dates

**Knowing that another voice just started a coda helped predict when the tag wearer would next be marked calling.** After removing disputed credits, the gain ranged from **+0.0192 to +0.0421 bits per gap** as we moved the clock. A control using starts that came *after* the forecast interval also scored well. These records show close timing. They cannot tell us who answered whom.

## Why the clock matters

[@maxoon-netizen’s T-866](omnibus-voices.md) reported a gain of +0.024 bits per gap in a follow-up test. Every quarter second, predict whether B (the wearer label) will start a new coda in the next quarter second. The baseline knows elapsed time since B’s last coda ended, B’s previous calling and recent activity of the other voices A. The added information is whether A started a coda in the last half second. A coda is a short series of clicks.

That test started its clock at B’s previous last click. Start it a little later and an A onset can move in or out of the half second before a decision. We asked whether the gain stays at or above 0.02 bits over **every** such schedule. This yardstick comes from the [parent plan](../../experiments/omnibus-granger-plan.md). The prediction of a uniform margin is ours. The original omnibus failure and separate +0.0219 timing comparison stand.

## What changed as the clock moved

Train on six dates and score the seventh, in turn. Freeze the two fits at the original clock. Move the first decision after **each** previous B ending by the same amount, from zero up to but excluding 250 ms. Score full quarter seconds until the return. Sum log probabilities over each gap, subtract baseline, average within date, then give each date equal weight. All 250 million nanosecond offsets are covered by grouping spans with constant scores. The precision is arithmetic only.

| Credit rule | Gaps | Original clock | Minimum | Phase mean | Maximum | Share below 0.02 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original labels | 991 | +0.02370 | +0.01206 | +0.02564 | +0.03554 | 17.23% |
| Disputed credits removed | 915 | +0.02903 | +0.01920 | +0.03193 | +0.04206 | 0.92% |
| Original, refit without 2 March | 615 | +0.01984 | +0.00349 | +0.02196 | +0.03424 | 30.41% |
| Screened, refit without 2 March | 539 | +0.02701 | +0.01324 | +0.03059 | +0.04324 | 9.64% |

**The uniform margin failed narrowly after screening.** Both full panels reach their minimum from 235.808301 ms through 235.925000 ms. A clock running from tag time zero, with the first tick at or after each ending, gives a different answer. Across all its offsets the minimum is +0.01810 on the original gaps and **+0.02357** after screening. Its phase mean is identical by construction. Each gap still sees every possible offset once.

**A case you can check.** On sw061b, set the end of line 520 to zero ([S19A](../../SOURCES.md#s19a-retagged-deployment), header 1). A starts at 5.17835 s on line 522 and B at 5.73635 s on line 523. At the original decision, 5.50 s, A began 322 ms ago. At 5.735808301 s, A began 557 ms ago and no longer counts. The screened gain on the whole gap goes from +1.145 to −0.311 bits. The new decision barely precedes the listed B start. It makes no claim about what could be detected live.

At zero, the extra cue improved 333 of 915 gaps and lost on 582. At the worst offset it improved 324 and lost on 591, with 51 switches. The larger gains outweighed more frequent losses in the date average. The recent flag at the **last** decision went from present to absent 11 times and the other way six times. Gaps after lines 784 and 967 on sw061b illustrate a win and a loss on both clocks. The [replay](#replay) lists every case.

## Try to reverse the order

Keep the same fitted weights. Moving only A’s half-second flag four seconds earlier gave **+0.00091** bits per screened gap averaged over phases, below the real cue at every offset. But giving the model a look **after** the forecast bin gave **+0.03344** against **+0.03193** for the past. The future matched or beat the past on 59.9% of offsets (98.8% before screening). This is a deliberately impossible forecast. The result leaves shared timing and responses in either direction open, as in [T-902](arrival-order.md). Withholding all recent A information for 20 ms gave +0.02987 on average, minimum +0.01783.

| Date | Original / screened gaps | Screened at zero | At worst common offset | Phase mean | Future mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 73 / 73 | +.0306 | +.0265 | +.0391 | +.1280 |
| 2014-04-24 | 23 / 23 | −.0315 | −.0371 | −.0360 | +.1141 |
| 2014-04-29 | 98 / 34 | +.0631 | +.0624 | +.0703 | −.0565 |
| 2015-03-02 | 376 / 376 | +.0173 | +.0134 | +.0269 | −.0199 |
| 2015-03-19 | 88 / 88 | +.0175 | −.0059 | +.0470 | −.0115 |
| 2015-03-26 | 176 / 176 | +.0375 | +.0121 | +.0258 | +.0933 |
| 2015-03-31 | 157 / 145 | +.0687 | +.0629 | +.0505 | −.0134 |

The future led on only three dates. Leaving out 24 April, the smallest date, reverses the comparison of means (+.0433 past, +.0200 future, fixed fits, descriptive check after scoring). Without 2 March in training or scoring the future still led, +.03748 against +.03059. Dropping any one scored date with fits fixed left a positive past gain at every phase (minimum +.01191 screened, +.00512 original). These are sensitivity ranges. Repeated animals, including FORK, and overlapping training sets preclude treating the seven as independent replications.

## Coverage and checks

- The Dominica Sperm Whale Project collected the recordings. Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant supplied the [S19A retagging](../../SOURCES.md#s19a-retagged-deployment). Of 3,933 rows, 2,992 are on the seven development dates, 1,116 B and 1,876 A on 13 tags in 151 tag and recording groups. One tag, sw114a, has only one row. We used no other dates. [Overlapping views](../../SOURCES.md#which-recordings-overlap) stay together.
- Within tag and REC there were 18 consecutive B gaps longer than 30 s and none nonpositive. Dropping 90 B rows flagged by [T-2251](../current/date-weights.md) removed 76 gaps and created none. A shared count and intervals within 2 ms can miss [other copies](https://github.com/DenisSergeevitch/whales2human/pull/3074). No gap was too short for any clock. Every gap keeps one positive bin, even as total bins range from 16,426 to 17,417 before screening and 15,372 to 16,287 afterwards.
- At the original clocks, replacing later starts and inserting A and B exactly at issue changed no onset features. This grants roles and the previous B end. It does not establish live detection, attachment, individual identity, hearing, travel time or reaction latency. The [start guide](../current/start-detection-guide.md) explains why. The shared recorder cannot separate [echoes or split rows](../current/second-voice.md) here. We condition on a marked return. [Unmarked time](../current/deaf-surface.md) cannot establish silence. No movement, prey or shared trigger was measured.
- The [second calculation](../../experiments/onset-phase/check.py) rebuilt bins from the CSV and summed their separate contributions by phase. No event occurred at an issue age below 0.5 s. This [empty first level](../../experiments/retained-pauses-separation.md) has no finite optimum. Newton iteration uses its zero-probability limit, retaining all bins for scaling. The main fit uses T-866's numerical stopping rule. Newton gives minima +.01214 and +.01921 at the same offset and shares below .02 of 17.23% and **0.75%**. The precise screened fraction depends on the solver. Both calculations support the same verdict.

## Replay

Use the [pinned S19A CSV](../../SOURCES.md#s19a-retagged-deployment) from revision aab40e2 outside the checkout. Both programs verify SHA-256. Dataset terms are unclear. We distribute no rows. Use Python 3.13, NumPy 2.5.5 and SciPy 1.18.1, single-threaded BLAS. From the repository root, with `RETAG` pointing to that file, run

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/onset-phase/score.py "$RETAG" --detail
python -I experiments/onset-phase/check.py "$RETAG"
```

Expect the counts and ranges above. Omit `--detail` for just summaries. The [plan](../../experiments/onset-phase/plan.md) specifies ties, exclusions and both clocks. The [script](../../experiments/onset-phase/score.py) prints each tag’s first and last listed start, group counts and gaps. Codex wrote both implementations. A separate Codex run reproduced the minima from another copy of the same table. No fresh encounters were tested.

**Next test.** On new, continuously recorded pairs, log the time each start and source actually become detectable. Freeze the clock in advance and compare against the other whale’s own calls, movement and shared activity. Keep long waits and measure who started first at both animals. See the [joining guide](../current/joining-summary.md).
