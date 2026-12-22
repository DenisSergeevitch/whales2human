# Similar openings beat a cue for a repeated interval ratio

T-898 · [#898](https://github.com/DenisSergeevitch/whales2human/pull/898)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/f6531473ac0cec37380223c68da85aef23854a20)
· [Replay](../../experiments/README.md#third-interval-ratio)
· [Independent check](../../experiments/pair_ratio_check.py)

**Retire the transfer and specificity claims.** Predicting from
the next two intervals of calls with similar openings gave lower
mean absolute error in every transfer. This held both before and
after removing calls with any of the first six intervals below 10 ms.
The apparent gain depended on how we represented the first pair.

## Why knowing one ratio can look like knowing the future

At mark five we have four intervals. Take their logs a through d.
The first pair has log ratio U=b−a, and the second V=d−c.
The next pair will have W=f−e. Do similar U and V predict similar
U and W? Put the cue −abs(V−U) into a model predicting −abs(W−U).

Both distances can grow simply because U is extreme. For example,
if U is 1 while V and W are both close to zero, the two distances
are close to 1 even if V tells us nothing about W. So give the
base model abs(U) explicitly. The original base already had a,b,c,d,
log elapsed time to mark five and abs(V). The new term is known
at prediction time. Fit ridge with standardized inputs, penalty
10 and free intercept on the training archive only.

The [earlier screen](https://github.com/weals-theater/whales2human/tree/ed7ae8bf9682afd88aaa52913168b0c755948255/experiments/next-signals/oceans)
advanced one of twelve related comparisons. Adding the cue lowered
error from .192168 to .189324 in Dominica and from .311906 to
.237170 in the Pacific. With the stronger base, the changes reversed
to .152349 → .165000 and .187779 → .188944. Reversing just the
second pair in the cue to use −abs(V+U) also beat the original
order in both directions.

## Borrow both future intervals together

Find 25 training openings with the smallest Euclidean distances
in a,b,c,d after scaling each coordinate by its training SD.
Break ties by earlier CSV line. Use their W values with each
actual test U and predict the median of the resulting targets.
This differs from [#893](https://github.com/DenisSergeevitch/whales2human/pull/893),
where only one future interval was unknown. Equal sets W to zero.
Columns show mean absolute errors, weighted equally within dates
and then across dates.

| Train → test | Strong base | With cue | Reversed | Equal | Borrowed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica → Pacific | .187779 | .188944 | .185155 | .181862 | .168083 |
| Dominica → Mediterranean | .163338 | .165860 | .161382 | .174086 | .150341 |
| Dominica → Galápagos | .230641 | .230880 | .226909 | .216057 | .214296 |
| Pacific → Dominica | .152349 | .165000 | .156299 | .131916 | .143521 |
| Pacific → Mediterranean | .178162 | .168430 | .166794 | .174086 | .152846 |
| Pacific → Galápagos | .267762 | .276534 | .263963 | .216057 | .216142 |

The cue did improve the stronger regression on Mediterranean
recordings after Pacific training. It still lost to borrowing.
The two models evaluated on each external archive share their
test examples. On Pacific CSV line 10638, the model with the cue
missed by 1.349 and borrowing missed by .211.

Subtract cue error from borrowing error. Negative favors borrowing.
Central 95% intervals resample scored dates 9,999 times at fixed
predictions. The last column repeats the difference after the
10 ms restriction and refitting both training libraries.

| Train → test | Difference | 95% range | Drop one date | Filtered |
| --- | ---: | ---: | ---: | ---: |
| Dominica → Pacific | −.02086 | −.02701 to −.01507 | −.02153 to −.01967 | −.02280 |
| Dominica → Mediterranean | −.01552 | −.02514 to −.00656 | −.01718 to −.01377 | −.03732 |
| Dominica → Galápagos | −.01658 | −.04830 to +.01588 | −.02537 to −.01054 | −.07939 |
| Pacific → Dominica | −.02148 | −.03479 to −.00758 | −.02472 to −.01990 | −.00909 |
| Pacific → Mediterranean | −.01558 | −.03234 to +.00053 | −.01861 to −.01107 | −.01314 |
| Pacific → Galápagos | −.06039 | −.10423 to −.01557 | −.07075 to −.04834 | −.03657 |

## Does the cue benefit the real continuation more?

Keep the two stronger predictions fixed. Instead of the real outcome
score each against all 25 substitute outcomes, then average losses
per case. The difference between real and substitute gains over the
strong base was −.000435 in the Pacific (95% −.000794 to −.000099)
and +.001087 in Dominica (−.004714 to +.007157). The proposed
specificity required a positive difference in both directions.
Filtering changes the Pacific difference to +.000184. Donors
themselves are training examples. This is a sensitivity check
and cannot establish that whales repeat a rhythm intentionally.

## Who and what is represented

Require valid dates with at least two series of seven or more
marks and six positive finite gaps. No catalogue type is used.

| Collection | Source rows | Short or missing intervals | Invalid date | Singleton | Used | Dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Sharma et al. Dominica](../../SOURCES.md#s01-dominica-dialogues) | 8,719 | 7,749 | 0 | 9 | 961 | 63 |
| [Hersh et al. Pacific v2](../../SOURCES.md#s02-pacific-codas) | 24,237 | 17,704 | 36 | 12 | 6,485 | 206 |
| [Hersh et al. Mediterranean](../../SOURCES.md#s782m-mediterranean-dialects) | 5,291 | 4,821 | 0 | 6 | 464 | 40 |
| [Beguš Galápagos](../../SOURCES.md#s03-galapagos-codas) | 687 | 554 | 0 | 1 | 132 | 18 |

Read both Dominica date separators. No Galápagos date overlapped
the Pacific archive. With the 10 ms restriction the retained counts
were 954, 6,446, 464 and 132. The Mediterranean exclusion concerned
a singleton already absent from the main comparison.

A separate calculation used ratios in raw units, a QR fit and
explicit donor sorting. It matched all 430,750 donor positions
over both runs and all forecasts to within 1.4 × 10⁻¹³.
Earlier selection and repeated archives preclude independent
confirmation. We cannot identify the caller or any listener,
or predict whether the seventh click will occur. A new test
could predict a property of W that does not reuse U in its target.
