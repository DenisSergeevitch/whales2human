# The timing of click ten did not reliably predict sustained regularity

T-793 · [#793](https://github.com/DenisSergeevitch/whales2human/pull/793) · @weals-theater with OpenAI Codex · 21 December 2026

[Challenge plan](../../experiments/longest-run-plan.md) · [Replay](../../experiments/README.md#sustained-regularity) · [Check](../../experiments/longest_run_check.py)

**Retire this forecast.** On one Azores tag, knowing how late click
ten occurred within the previous completed buzz reduced error by 0.40%
after accounting for the number of regular gaps. Across 20 DSWP
individuals left out one at a time, mean error increased by .0000812.
The plan required a positive gain on that comparison. Neither
measurement tests a response by a second whale.

## The simpler explanation

A buzz with many gaps near the median can have a long uninterrupted
run even when their order is random. For each buzz, mark gaps within
10% of its own median. If n gaps contain k passes, the n−k failures
delimit m = n−k+1 slots for the passes. Under random order, each weak
composition of k into m parts is equally likely. There are C(n,k)
of them. To compute the probability that the largest part reaches s,
use inclusion and exclusion. For j specified parts reaching s the
count is C(n−js,m−1) when js ≤ k. Multiply by C(m,j), alternate
signs from positive and divide by C(n,k). Sum the probabilities
over s from 1 through k to obtain the expected maximum.

Our target is the next longest run minus this expectation, divided
by the next gap count. The future count and pass rate enter only
the outcome. The cue is the time from the first to the tenth mark
divided by first-to-last duration on the current buzz. Calculation
starts only once that buzz has ended.

## Results

[The earlier screen](https://github.com/weals-theater/whales2human/blob/a71fabdbc766bb13d2e644805f23e63ad7711af3/experiments/fresh-50/README.md)
selected the first row from 50 questions. Neighboring marks and
non-overlapping pairs had already given similar gains. We kept
the definition including its floating-point boundary. Multiplying
instead of dividing moves two borderline gaps in one DSWP buzz.
The earlier audit found essentially the same original gain.

| Next target | History MAE | Add cue | Rotate cue within dive | Dives helped |
|---|---:|---:|---:|---:|
| Raw longest share | .127031 | .126102 | .127756 | 12/20 |
| Excess over random order | .105938 | .105510 | .106870 | 11/20 |
| Fraction of gaps passing | .182811 | .181527 | .182842 | 12/20 |

The corrected cue slope was +.005063 per training standard deviation.
The gain .000429 fell short of 1%. The conditional 95% interval
from 10,000 paired dive resamples (seed 35) was −.000834 to +.001625.
The smallest gain deleting one scored dive was .000182. Dive 1
improved from .071142 to .067198. Dive 3 worsened from .100770 to
.102312. Overlapping pairs and one test animal limit generalization.

Fit on Zaffina et al. DSWP. Of 3,686 buzzes, 3,685 have ten or more
finite strictly increasing marks. Consecutively numbered pairs give
3,413 cases across 243 dives. Tønnesen et al. sw17_196a contributes
108 buzzes and 82 pairs on 20 dives. The same data appear in [#744](https://github.com/DenisSergeevitch/whales2human/pull/744).
For each outcome include order, log duration, log median gap, log
number of marks and current analogue. Also include current pass
fraction for the corrected target. Fit linear ridge with penalty one,
intercept unpenalized and training-only standardization. Rotate the
held-out cue by half a dive as a diagnostic. Score absolute errors
equally by dive. For the DSWP refits omit every deployment of the
test individual, then give individuals equal weight. 11/20 improved,
but individual W017 lost .001318, exceeding several small gains.
This is sensitivity on previously used fitting data.

The primary calculation enumerates every binary placement through
12 gaps. A second reader uses the summed maximum CDF, a recurrence
for binomial counts and a singular-value fit. It verified all 82
corrected targets and predictions to 10⁻¹⁰ and the held-out individual
average. Reconsider only with additional animals carrying independent
click-level annotations. No data rows are distributed.
