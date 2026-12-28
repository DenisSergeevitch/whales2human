# T-3566 · Replaying the call-end comparison

26 December 2026 · Performed by: @weals-theater · OpenAI Codex

**[The end rule failed the transfer test](../../theories/failed/finish-clock.md)**. The end gain beat 21 of 40 clock shifts together and 36 of 40 out. The plan required at least 38 in each. Removing pair 6 reversed all three comparisons when housed together.

The [plan](plan.md) fixes the sample, the four rules, the comparisons and the threshold for failure. This is an exploratory test of timing forecasts on common marmosets. We reused records already studied in [#2627](../../theories/current/known-callers.md) and [#2843](../../theories/failed/marmoset-call-again.md).

## Input and commands

[S2627C](../../SOURCES.md#s2627c-marmosets-in-one-cage) · Rogier Landman, Jitendra Sharma, Julia B. Hyman, Adrian Fanucci-Kiss, Olivia Meisner, Shivangi Parmar, Guoping Feng and Robert Desimone, [Close range vocal interaction through trill calls in the common marmoset](https://doi.org/10.1371/journal.pone.0227392). We use @NikitaZhidkov's [two-mate extract](../marmoset-call-again/cage-kinds.csv.gz) of their [2019 archive](https://doi.org/10.17605/OSF.IO/PSWQD), [MIT notice](../marmoset-call-again/cage-kinds-LICENSE.txt), copyright 2019 Rogier Landman. The program checks the compressed SHA-256 given in the plan. No download is needed.

Use Python 3.12 with NumPy 2.3.5 and SciPy 1.17.0 from repository root. Choose a new directory outside the checkout for private, per-landmark exports.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
P=$(mktemp -d)
python3 -I experiments/finish-clock/coverage.py
python3 -I experiments/finish-clock/fit.py "$P/private"
~~~

Compare with [coverage](coverage.txt) and [the full score report](results.txt). The first lines of each fit show its target setting, test pair, training size and test size. The next four lines give optimizer iterations, maximum absolute gradient component and the added slope, if any. The stopping criterion can be the relative change in loss. Optimization can differ in the last digits across systems.

## What entered the forecast?

Each animal B is the target in turn. Within a pair and setting, count both directions on a grid of tenths of a second. Count a hit when B has at least one annotated start in the next tenth. The grid has fixed coverage limits. There is no selection on whether B eventually calls. Both animals must have finished at least a tenth of a second earlier. The latest start of A must be less than 1.5 seconds old. Such an instant is one eligible landmark. Several landmarks can follow one call. They do not provide independent trials.

| Setting | Calls | Grid ticks for both targets | Recent A | After A guard | After both guards | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Together | 8,669 | 1,432,392 | 102,927 | 57,431 | 53,892 | 598 |
| 1-out | 4,804 | 627,982 | 62,502 | 37,642 | 35,561 | 407 |
| 2-out | 4,115 | 550,802 | 54,250 | 31,758 | 29,132 | 486 |

The authors concatenated recordings. The extract omits join locations and individual dates. Coverage margins use the whole pair-setting timeline. A prediction can cross an unknown join. Calls by other cages, audibility and recording errors remain unresolved. The outcome is an annotated start. An empty interval need not mean silence.

For a time x, the integer ceiling of 10x is the first grid tick that can see x. This keeps closed and open boundaries exact for starts, guards, activity counts and ages in tenths. Elapsed time and duration use the finer printed scale throughout the indicator calculations. The previous A end is the latest end among all rows preceding the selected A call. Rows without a previous end share the oldest age group. A missing kind gets its own level. A level unseen during training contributes zero. The [local check format](interface.md) describes the files.

Shifting B moves its history, guard and outcome together, with the original A grid unchanged. This preserves B's intervals while testing specificity at nearby times. A displacement cannot separate a direct response from a sharp common cue.

The diagnostic labeled oracle treats each fitted end probability as the chance of an independent hit. Let r be the difference between end and baseline logits and p the end probability. The mean log gain per row is p r plus the difference in log probabilities of no hit. Its variance is p(1−p)r². Convert these to bits per 1,000 using weight 1/(10 n) per row of a test pair with n landmarks, squaring the weight for variances. This calculation ignores fitting uncertainty, dependence and feedback. It is not a confidence interval or a minimum effect a real test could detect.

## Checking the displaced rows

After the main calculation, we added a stricter implementation check. This changes no prediction or threshold. Run the following once on the same private folder.

~~~sh
python3 -I experiments/finish-clock/shift_hash.py "$P/private"
~~~

For each pair, setting, target and offset including zero, the script writes one SHA-256 digest in `shift-hashes.csv`. In increasing tick order, encode columns from `tick` through `late` in [the specified order](interface.md). Use integer units of 10⁻¹⁶ s for a and d, literal strings for both kinds, and integers for all remaining fields. Join fields with tabs, add one LF per row, encode UTF-8 and omit the header. The digest tests the full design matrix before fitting or scoring.

## Independent implementation

A second program rebuilt histories from the annotations and used the exported coefficients to score its own rows. Run these commands after the two steps above.

~~~sh
python3 -I experiments/finish-clock/check.py "$P/private"
python3 -I experiments/finish-clock/digest.py "$P/private"
python3 -I experiments/finish-clock/test-check.py
~~~

[Row and score check](check.txt) · [Digest check](digest.txt). All 118,585 real keys, outcomes and feature rows agreed. Across 474,340 predictions the largest logit difference was 2.67 × 10⁻¹⁵ or less. The two-logit contrast error was below 8 × 10⁻¹² bits per 1,000, against the planned tolerance of 10⁻⁶. The 80 training feature sets agreed. The largest absolute component of the penalized gradient at the stored fit was 0.002824 or less.

All 820 pair-by-direction-by-offset gains agreed within 7 × 10⁻¹⁵. All 2,460 feature digests matched across 4,980,069 rows including the real clocks. Those rows reuse the same calls many times. The checks verify data preparation and scoring with shared coefficients. They supply no new animals and no independent fit.

See [what the second implementation checked](verification.md), including the [timing tests](test-check.txt). A separate [post hoc Newton refit](refit.md) checked optimization on the same real rows. All 80 fits converged and none of the 126 signs changed. Row exports stay outside the repository.
