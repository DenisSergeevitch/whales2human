### An absolute check that needs no fit

[Post hoc plan](sign-plan.md) · [Replay](sign.py) · [All counts and bounds](sign.txt)

**The discrepancy does not replicate across archives.** The census mean is negative in Dominica with its entire descriptive interval below zero, and positive in the Pacific with an interval crossing zero. The original shuffled Pacific pairs have a slightly negative mean. This leaves the shared test unsuccessful. The Dominica result cautions against treating a relative win as a good description of every feature.

Why zero? The first and third changes in the paired log gaps have no common gap. In each Gaussian component of the noise, distributed, step and independent-activation models, the two coordinates have zero covariance. Their signs are independent and fair within every component. The product of those signs still has mean zero after mixing and normalizing. A ramp instead gives positive covariance, hence a positive sign product on average. For a positive first coordinate, the conditional Gaussian mean of the third is positive, and vice versa for a negative first coordinate.

| Target census | Positive / negative / zero units | Mean | Unit bootstrap 95% | Omitting one year | Assigning all ties either sign |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pacific | 51 / 35 / 1 | +0.0322 | −0.0067 to +0.0704 | +0.0247 to +0.0434 | +0.0196 to +0.0448 |
| Dominica | 25 / 46 / 0 | −0.0738 | −0.1197 to −0.0282 | −0.0816 to −0.0625 | −0.0763 to −0.0713 |

The code compares ratios by integer cross-products of the published decimals. Outer ties contribute zero. They account for 3,081 of 954,081 Pacific edges and 106 of 456,044 Dominica edges. The corresponding fractions after weighting are 1.262% and 0.253%. Shuffled and catalogue-order means are −0.0028 and +0.0380 in the Pacific, −0.0584 and +0.0268 in Dominica. No result here estimates a population effect.

The ratios do share **click three**. Shift just this timestamp by one millisecond in either direction in a row with four 100 ms gaps. Relative to the unchanged row, both ratios move together, giving a positive sign product in either case. The script checks this exact counterexample. Timing errors, type selection and mixtures of animals can affect the comparison.

~~~sh
python3 -I experiments/step-mixture/sign.py PacificCodas.csv DominicaCodas.csv
~~~
