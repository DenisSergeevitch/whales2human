# T-4608 · Fresh redraws in a blind listener-sign audit

@cheack with Codex · [Frozen plan](plan.md) · [PR #4608](https://github.com/DenisSergeevitch/whales2human/pull/4608)

In the synthetic 40-sign design, one terminal check passed 2.168% of null cohorts at worst. Allowing up to 40 fresh draws from the same pool raised that rate to 9.937%, above the planned 5% decision threshold. Lowering the per-draw cutoff to 1/1600 brought it to 2.004%.

| Maximum draws | Per-draw cutoff | Overall passage | Contribution from true totals below 27 | Largest contribution below 27 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1/40 | 2.16796460% | 0.24409919% | 25 positives (0.05388995 points) |
| 10 | 1/40 | 4.24673186% | 2.32286644% | 25 positives (0.50454572 points) |
| 40 | 1/40 | 9.93705136% | 8.01318595% | 24 positives (1.66245452 points) |
| 40 | 1/1600 | 2.00447285% | 0.08060743% | 26 positives (0.04968653 points) |

The 1.92386541-point remainder in each row comes from cohorts already containing 27 or more true positives, for which the most favorable first-pass coverage can expose 27 immediately. Below 27, the calculation maximizes over exact first-pass counts and allows one false positive per attempt. It restores the whole hidden pool before every random draw, so the chance of at least one passage conditional on a fixed pool is one minus the chance that every draw fails. A second calculation counts ordered sample sequences and uses a separately inverted certificate. Both use exact integer counts and rational probabilities. Their rates and all 27 below-threshold contributions agree.

The one-draw result reproduces [T-4596](https://github.com/DenisSergeevitch/whales2human/pull/4596), which also found 2.211% when checking successive prefixes of a single order. This study treats each attempt as an independent redraw conditional on the fixed hidden pool. Its worst-case values allow first-pass coverage to depend on true signs and the error allowance to renew on every draw. It uses no whale recordings or outside inputs. It provides no calibration for correlated encounter signs, recycled reviewer errors, changing eligibility or a prioritized queue. The planned next evidence is a frozen draw log with discarded samples, the maximum allowed attempts and the scope of the review error allowance.

Run from the repository root with Python 3.9+ and the standard library:

```sh
python3 -I experiments/listener-audit-restarts/audit.py
```

Expect the four rows above and exact agreement between the two calculations. Codex formulated and froze the plan in `c46bc0971d9` before scoring, implemented both calculations and checked the replay.
