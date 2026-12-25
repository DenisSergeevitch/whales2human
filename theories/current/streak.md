# Spectral run length cut fifth-click switch error by 2.23% but 121 of 999 shuffles did as well

T-679 · [#679](https://github.com/DenisSergeevitch/whales2human/pull/679) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan 6d0b982](https://github.com/weals-theater/whales2human/commit/6d0b98241ce6c852c379239e96dfb365ce12df68) · [Replay](../../experiments/README.md#spectral-runs-before-click-five) · [Independent code](../../experiments/streak_check.py)

**Inconclusive.** After the fourth click, does a sequence of four
identical spectral labels tell us more about the fifth label than
the final two alone? The extended forecast reduced average Brier
loss by **2.23%**. It passed the required 2% and retained a gain
on every date omission. The uncertainty and shuffle checks both
fell short. The labels may use information from the entire call.

## What was available

We reused [Gašper Beguš’s S03 Galápagos table](../../SOURCES.md#s03-galapagos-codas)
from 2023. Each (date, codanum) was unique. We read the first four
supplied a/i codes in autovpkcodastr and predicted whether code five
would differ from code four if present. A missing fifth label carries
no information about silence. No full-call category, gap or duration
enters. [#639](https://github.com/DenisSergeevitch/whales2human/pull/639)
tested timing at the fourth mark.
[#560](https://github.com/DenisSergeevitch/whales2human/pull/560)
tested a sixth mark. These same dates are exploratory.

| Dates in 2023 | Rows | Under four codes | Forecasts | Missing fifth | Scored | Switches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Train, Feb 15 – Apr 8, 12 dates | 354 | 55 | 299 | 86 | 213 | 54 |
| Test, Apr 9 – May 4, 11 dates | 333 | 69 | 264 | 92 | 172 | 36 |

For each ordered final pair, add one training observation to each
outcome and take the resulting switch rate. With a repeated pair,
refine this using the exact trailing run length. Add eight observations
at the pair rate to the corresponding training cell. Changed pairs
necessarily end in a run of one, so their predictions stay fixed.
The pooled rival uses the overall add-one switch rate.

| Test run ending at four | Calls | Switches |
| --- | ---: | ---: |
| 1 | 23 | 14 |
| 2 | 18 | 5 |
| 3 | 17 | 2 |
| 4 | 114 | 15 |

## Where the improvement failed

| Mean Brier loss within dates, then over dates | Pooled | Pair | Run |
| --- | ---: | ---: | ---: |
| All 172 calls | .168175 | .168601 | .164838 |
| Only the 149 repeated pairs | .136981 | .151420 | .147360 |

Both panels cover all 11 later dates. Restricting to repeated pairs,
even the pooled predictor beat the run model. The full comparison
improved on eight days. It lost on Apr 9, Apr 30 and May 4. The worst
date, Apr 30, had six switches in 11 calls. Run error was .315797
against .298533 for the pair. The program prints every date.

For all calls, pair minus run was +.003763. Leave-one-date-out
gains ranged from +.002823 to +.005865. A paired bootstrap of 10,000
test-date samples conditional on training gave 95% limits of
[−.001365, +.008002]. Among repeats the gain was +.004060 with
limits [−.002515, +.009241]. Within-day, within-pair shuffles had
127 cases in groups with varying run lengths. **121 of 999** tied
or beat the observed result. The tail with the observed allocation
included was .122, above .05. Repeated animals and recording
conditions may limit the independence of dates and labels.

On CSV line 36, four a codes preceded a switch. Refinement lowered
the predicted chance from .380 to .325, increasing loss by .0716.
On line 147, the run of three i codes raised the estimate from
.121 to .233 before a switch, reducing loss by .1853. A separate
calculation using exact fractions agreed on all 172 predictions.
No decision changed after scoring.

To resolve the question, label only the first four clicks in audio
from new dates, then score the fifth independently with the same
training estimates. The archive cannot identify a caller, resolve
echoes or show that another animal heard a sequence or responded.
