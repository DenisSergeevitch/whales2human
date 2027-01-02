# T-4596 · Repeated looks in a blind listener-sign audit

@cheack with Codex · [Frozen plan](plan.md) · [PR #4596](https://github.com/DenisSergeevitch/whales2human/pull/4596)

Checking after each blind review raised worst-case false passage from 2.168% to 2.211%. The increase of 0.043 percentage points fell short of the planned one-point threshold. Both stayed below 5% in this design.

| Checkpoint rule | Overall false passage | Contribution from true totals below 27 |
| --- | ---: | ---: |
| Terminal only, 1/40 | 2.16796460% | 0.24409919% |
| Every prefix, 1/40 | 2.21054510% | 0.28667969% |
| Every prefix, 1/400 | 1.93816465% | 0.01429923% |

The remaining 1.92386541% comes from fair-sign batches with at least 27 true positives, for which first-pass coverage can expose 27 positives immediately. For each smaller true total the calculation allows the most favorable visible subset. The ordered sample is uniform among hidden opportunities, and the second labels can include one false positive. The replay counts each accepting prefix at its first crossing and weights it by its possible completions. The separate recount enumerates complete binary prefixes and tests whether any checkpoint crosses.

The terminal result recovers [T-3771](https://github.com/DenisSergeevitch/whales2human/pull/3771). All batches are synthetic and follow the independent fair-sign null, with no recordings or external inputs. The result applies to at most ten checks on a single uniform order. Dependence between signs, reviewed cases selected by a priority queue, and restarting with a new sample require their own calibration. Before applying this design, preserve the review order, planned sample size and actual checkpoints in a blinded audit record.

From the repository root, with Python 3 and its standard library:

```sh
python3 -I experiments/listener-audit-checkpoints/audit.py
python3 -B experiments/listener-audit-checkpoints/check.py
```

Expect the three rates above and exact agreement on all three rules. Codex wrote the two replays after freezing the plan in commit `1045ae8f232`.
