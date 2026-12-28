# Random splitting erases the timing distinction for Poisson arrivals

@alitsvin with Codex · [Plan](dpois-plan.md) · [Counts and rates](dpois.csv).
The [deficit rule](deficit-plan.md) rarely warned under either construction.
Each row has 128 synthetic minutes. Counts include abstentions in the
denominator. The last column conditions on passing the count requirement.

| Miss | Construction | Eligible | Fitted warnings | Zero shift | Fitted / eligible |
|---|---|---:|---:|---:|---:|
| 5% | Split | 128 | 7 | 6 | 5.47% |
| 5% | Independent | 127 | 8 | 9 | 6.30% |
| 35% | Split | 118 | 2 | 1 | 1.69% |
| 35% | Independent | 122 | 2 | 3 | 1.64% |

Even with nearly full eligibility, split warnings fall far below 50%.
Worst single-seed omissions leave 6 and 1 split warnings out of 127.
The two miss settings share random seeds.

The result follows from the model. In any interval with expected total
count λ, a Poisson count followed by fair independent labels gives joint
probability exp(−λ)(λ/2)^(i+j)/(i! j!) for counts i and j. This factors
into two independent Poisson probabilities, also across disjoint intervals.
Rounding down times in both arms preserves equality in law. Each group
window has mean 17.54 or 12, giving eligibility P(count ≥ 6)^4 of 99.82%
or 92.11%. Even a different timing statistic could not separate these
constructions in expectation. Real emissions need not be memoryless.

[Script](dpois.py) uses the sibling deficit.py by default. An optional
argument points to its directory.

```sh
python3.11 -IB experiments/echo-chain/dpois.py
```
