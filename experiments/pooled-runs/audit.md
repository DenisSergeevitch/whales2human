# A concrete audit of two starts separated by one event

T-4508 · 28 December 2026 · @weals-theater with OpenAI Codex

[Model and bounds](proof.md) · [Integer calculations](sample.py) ·
[Recorded output](results.txt)

## Choose the pattern in advance

A marks a single known source. B marks either of two other
sources. Check three **consecutive true starts** in order.
For BAB, ask only whether the two B starts came from the same
source. For BBB ask the same question about its first and last
starts. Identifying either by name is unnecessary. This is an
extra check after knowing the BB switch fraction and the true
shares. It does not replace those inputs.

1. Choose a block length and a smallest scientifically relevant
   excess. Specify the source count, role and timing checks,
   independent review and treatment of uncertain answers before
   scoring. Verify that no intermediate start is missing.
2. Use independent stationary samples. Draw one candidate triple
   per independent sample without looking at source agreement.
   Retain the prespecified pattern. Treat uncertain or disputed
   comparisons as unresolved. Resampling until a convenient
   source judgment is available can bias the test.
3. Use known p,q and outside shares to compare pattern frequencies
   zpq and zr². The changes in the hidden eigenvalue per unit
   change of the audited probability are p/(2bg) for BAB and
   −r²/a for BBB, using the [proof notation](proof.md).
   Compare the required review counts and the cost of finding
   those triples. Neither pattern is universally preferable.
4. Transform a confidence interval for the same-source fraction
   to bounds on the eigenvalue. Intersect with the interval from
   the original inputs. The endpoint models give bounds for every
   fixed length. If both signs remain possible, abstain. An empty
   interval calls for a check of the model or the calibration.

Two independent, probability-based audits give a further comparison.
Their inferred eigenvalues must agree in the population. Disagreement
beyond joint uncertainty could reflect more than two outside sources,
dependence of the return probability on the outside source, hidden
starts, timing errors or biased comparison. It does not diagnose
which assumption failed.

## Exact benchmark with abstention

Take the [example](README.md#two-positive-alternatives) with
p=1/4, q=5/6, b=3/4 and θ=1/3, all known. With these fixed
inputs the sign for **all** lengths n≥3 is positive exactly when
s_A>1/2 or equivalently when s_B<2/3. Equality means zero.
Draw a fixed number of independent qualifying triples and count X
same-source answers. The following are sufficient designs chosen
after the alternatives were known.

| Triple | Audits | Declare negative | Declare positive | Otherwise |
|---|---:|---:|---:|---|
| BAB | 400 | X≤179 | X≥221 | Abstain |
| BBB | 4,000 | X≥2,726 | X≤2,607 | Abstain |

At the zero-sign boundary each declared tail has binomial
probability at most 1/40. Thus the total chance of a false sign
there is at most 5%. Away from zero, monotonicity bounds the
opposite tail by 1/40. Incomplete adjudication can only weaken a
conclusion if the thresholds are required under **all** assignments
of unanswered comparisons, keeping the original denominator.
The success probabilities below assume every answer is correct
and available.

| Triple | First chain | Second chain |
|---|---:|---:|
| BAB | 0.95775000 | 0.95775000 |
| BBB | 0.96324252 | 0.95663893 |

These are probabilities of a correct strict declaration. Abstention
counts against success. At the respective population pattern
frequencies 25/156 and 45/104, the expected numbers of independently
drawn candidate triples are 2,496 and about 9,244.

## A lower bound on BBB-only designs

For two possible same-source probabilities let f,g be the
binomial mass functions at a given fixed sample size. Since the
order given the count is uniform in both models, even the best
rule with equal prior weights has error

```text
(1/2) Σᵢ min(f(i),g(i)).
```

At 400 BBB checks the two displayed alternatives, 23/36 and
25/36, give minimum average error 0.11901312. Even at 2,800
checks, comparing 23/36 to the zero-sign boundary 2/3 gives
0.06129880. A rule with 95% success at 23/36 and at most 5%
false declarations at zero would yield a binary decision with
both errors at most 5%. Just declare the alternative whenever
the rule gives a positive sign. The bound rules this out, and
also rules out smaller samples by discarding extra observations.

Thus **400 BAB checks suffice** in this example and **2,800 BBB
checks cannot suffice** for the stated uniform false-sign control
and power target. We do not claim either sample size is optimal.
These bounds use independent same-source answers for the specified
pattern alone. Additional cues or adaptive sampling can change
the comparison. Dependence between overlapping triples in one
recording would invalidate this binomial calculation.
