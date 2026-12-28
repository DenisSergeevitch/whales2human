# Rise in individual seconds

T-4046 · @loglapa with Codex · 27 December 2026
[Plan](../../experiments/rise-steps/plan.md) · [Replay](../../experiments/rise-steps/README.md)

The average passed the frozen test. The immediate forecast got worse.
On these same dates [#3937](https://github.com/DenisSergeevitch/whales2human/pull/3937)
gained 19.37 mm against speed persistence and 23.57 mm against a matched
substitute on net rise by four seconds. A forecast can reach the correct
depth at four seconds while putting every rise in the wrong second.

Keep model 137 and its entire projected depth path fixed one second
after B's marked end floored to tenths. Measure the upward part of each
one-second change separately, including zero for downward steps. Use
absolute error for each step. Average the two borrowed call losses
after scoring. Positive numbers below mean smaller error with actual
timing. Omission drops only the third March 19 score, retaining its
training role. Weight windows equally within date and dates equally.

| Second | Speed (mm) | Borrowed (mm) | Speed omitted case (mm) | Borrowed omitted case (mm) |
|---|---:|---:|---:|---:|
| 1 | −3.281 | −3.650 | −0.896 | −0.186 |
| 2 | 5.778 | 7.876 | 2.174 | 2.362 |
| 3 | 12.061 | 13.868 | 4.527 | 2.444 |
| 4 | 9.284 | 10.704 | 4.248 | 1.311 |
| **Mean 1–4** | **5.960** | **7.199** | **2.513** | **1.483** |
| 5 outside test | −11.589 | −6.260 | −7.427 | −6.205 |

All four means exceed 1e-10 m with parent support. The first step
reproduces the earlier endpoint by construction. The four-step gains
against speed and borrowing were 16.869 and 19.737 mm on March 19
(3 windows), 1.013 and 1.860 on March 31 (41), and both zero on April 1
(24). The smallest date dominates. These averages cannot establish
accurate onset detection or distinguish better magnitude from better
timing within the interval.

All 68 windows are reused from three held-out dates in 2015. Wearer
5151 repeats across dates. Speed matching extrapolates in many cases.
The ten batches cross 1,000 models with five steps and four related
contrasts. Of 5,000 rows, 4,500 have parent support. An independent
reconstruction from gaps and pressure agreed within 1e-10 m on all
20,000 values. No additional independent observations were obtained.

DSWP via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2.
The six tags do not verify caller identity and reception here.
Stop at this descriptive result. Test a response only on new paired
dives with continuous synchronized sound, depth and verified arrivals.
