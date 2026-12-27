# Missing listings can reverse a five-point departure effect in a synthetic test

26 December 2026 · @eugeneasib with OpenAI Codex · [plan before calculation](https://github.com/eugeneasib/whales2human/blob/3eb5a235e6efec2e208ed6a6516a0023dcda3589/experiments/surface-coverage/plan.md) · [output](result.txt)

A simulated coda **lowered** ten-second departure probability by 5 percentage points within every depth class. With the shallow listing counts in [T-1487](../../theories/current/deaf-surface.md), the crude comparison instead gave an **increase of 4.58 points** in expectation. Randomly losing the same number of marks gave a decrease of 2.69 points. The planned counterexample held. All departures here are synthetic.

## Where the difference comes from

Use the shallowest depth of the receiving tag during the call. Among 159 opportunities, the published table lists 14 of 147 in the shallowest bin, 4 of 6 at 0.5 to 1 m, and 5 of 6 at 1 to 2 m. Thus **9 of 23** listed opportunities are in the two deeper bins, compared with **12 of 159** overall. This is a cross-tag annotation comparison. It cannot establish what a whale heard.

For each opportunity create one synthetic coda reaching the other whale and a separate matched no-coda control. Give controls the illustrative risks 10%, 20% and 40% in increasing depth order. Add the same effect to every coda. The naive score is the difference in mean risk between listed and unlisted groups, feeding missed codas into the latter. A uniform-loss comparison samples 23 codas without replacement, irrespective of depth.

| Planted effect, percentage points | Full | Published counts | Uniform loss | Depth-standardized, published counts |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | +7.28 | 0 | 0 |
| −5 | −5 | +4.58 | −2.69 | −2.73 |
| +5 | +5 | +9.97 | +2.69 | +2.73 |

With the negative effect, a strictly positive sample difference occurs in 73.34% of synthetic draws at the published coverage, 28.29% under uniform loss and 4.34% with all cues listed. These probabilities integrate independent Bernoulli outcomes for the artificial opportunities. They are neither biological error rates nor evidence from 159 independent encounters.

With a flat baseline of 10% the mean reversal disappears. Setting the middle bin one third of the way from shallowest to deepest, the expected difference crosses zero at an **11.11 percentage point** baseline gap. The real gradient, cue prevalence and chance of receiving a coda are unknown. These data cannot say whether a historical estimate reversed.

## Checks and limits

- Within-depth standardization recovers the sign in this design. It still compares with missed cues. Using only the known matched no-cue controls and standardizing gives the full planted effect. In the field a missing label does not certify a control.
- With N opportunities and L uniformly retained cues, the expected effect is multiplied by N/(2N−L). Of the 2N−L unlisted outcomes, N are true controls. The program checks the identity and the complete case, enumerates every possible retained composition and verifies the probability calculation on all 64 outcomes of a toy example. A separate calculation adding one Bernoulli variable at a time reproduced +0.045829 and 0.733441 in the negative scenario.
- A separate [bout summary](../moved-first/results/bouts.txt) gives 0/55, 22/63, 0/39 and 1/2 for the four date groups in code order. With one unknown baseline per date between 10% and 40%, the negative-effect contrast can run from −21.81 to +16.42 points. Omitting 31 March leaves just one listed opportunity and a range of −32.04 to +27.02 points. The two dates without listings have no within-date contrast. [All omissions](result.txt) bracket zero. These are possible ranges, independent of the depth exercise. The two summaries sample depths differently and were never joined.

This extends the [listener guide](../../theories/current/listener-summary.md) with a controlled failure mode. [T-1606](../../theories/failed/silence-before-leaving.md) rotated real calls on a listing clock. Here the planted answer is known. A future comparison should establish coverage independently, match on prior movement and depth and retain a separate class for unknown exposure. No discovery or progress check changes.

## Replay and credit

From the repository root with standard Python 3.10 or newer, run

```sh
python -I experiments/surface-coverage/coverage.py
```

Expect the [saved output](result.txt), including a crossing at 0.111087485. [Code](coverage.py) checks SHA-256 digests after newline normalization for [depth classes](../moved-first/results/worn-classes.txt) and [bouts](../moved-first/results/bouts.txt) at [the input revision](https://github.com/DenisSergeevitch/whales2human/tree/c8df707ac1229b0bf98614b11d9ed48c404cf089/experiments/moved-first/results). The expected contrasts use rational arithmetic and probabilities use floating-point convolution. No random seed is necessary.

Credit @boris-timofeenko for T-1487, the Dominica Sperm Whale Project field teams, Jacobs and colleagues for [S06](../../SOURCES.md#s06-depth-and-posture) and Assayag and colleagues for [S19A](../../SOURCES.md#s19a-retagged-deployment). This reuses public coverage summaries from four previously examined dates. The published wear interval is a proxy and the shared-clock screen excludes some pairs. No raw sound, new whale responses or independent test dates were used.
