A separate implementation read the original two CSVs and the linked-pair list. It reconstructed each contrast by taking the log of a ratio of two adjacent-gap ratios. All pair records were compared in order, including archive, traversal, unit and both original line numbers. The checker whitens each observed direction by triangular substitution. Divide one by the cube of the whitened radius and by the product of the three Cholesky diagonal entries to get the relative density. The checker averages densities over all nine choices before taking logs and recomputes the five unit scores. This reuses the fitted parameters and tests evaluation, not optimization or biological replication.

The scorer can regenerate private pair diagnostics with the following command.

~~~sh
python3 -I experiments/step-mixture/check.py --pairs PacificCodas.csv DominicaCodas.csv > OUTPUT/check.tsv
cmp OUTPUT/check.tsv OUTPUT/pairs.tsv
python3 -I experiments/step-mixture/test-check.py
~~~

The independent small tests check tempo cancellation, all thirteen component covariances across the five scores, exact matching of the single-step mixture covariance to the distributed model, and densities by forward transformation of known directions. Small artificial folds also check for missing, repeated, incorrect and nonfinite scores.

The secondary check enumerates all 64 presence or absence masks across the two calls. Each absent event doubles a mask's weight. Grouping by the three totals gives 27 components with weights summing to 729 before normalization. The code checks each transfer parameter set against all three marginal count distributions, both covariances and 3 × 2 mixed fourth moments. It also reconstructs each of the two extra scores and compares it on each unit. The check command requires both output ledgers by default. Add --primary-only for the initial fit alone.

For distinct boundaries i and j the Gaussian conditional fourth moment is the product of the two conditional variances plus twice the square of their covariance. Only the diagonal entries change with the chosen mask. Therefore the covariance between the two **squared** contrasts is twice the squared noise covariance plus 2.25 times the product of the two step variances and the covariance of the counts. In two independent categorical trials this count covariance is −2/9. With independent boundaries it vanishes. Hence the exclusive model gives a deficit of half the product of the step variances. Normalizing each direction destroys this simple moment identity.

An additional independent replay of the synthetic checks evaluated all likelihood ratios on unnormalized triples. The same radius factor cancels between densities. Six quadratic monomials suffice to evaluate each inverse quadratic form. The first generated sample in every setting also underwent the original unit normalization as a numerical cross-check. The two simulations use identical seeds and fitted parameters. Agreement measures computational reproducibility.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/step-mixture/planted.py PacificCodas.csv DominicaCodas.csv OUTPUT
~~~
