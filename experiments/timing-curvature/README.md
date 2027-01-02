# T-3972 · When is a bend in click timing measurable?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex · [PR #3972](https://github.com/DenisSergeevitch/whales2human/pull/3972)

**Eight clicks suffice. With seven, even the same distribution of
recorded intervals can come from two different levels of bending.**
This is a boundary under a [specific timing model](proof.md). Applying
the test to two catalogues did not show a consistent positive signal.

Take the intervals of a completed call. They may get longer by a fixed
amount each time. A bend means that this amount itself changes. We ask
whether a common second difference **varies from call to call**. Allow
each call its own starting pace and slope, and each gap and picked click
its own noise variance. Moving a click late makes the gap before it
longer and the one after it shorter.

With eight clicks, compare the second differences on clicks 1–4 and
5–8. No mark is shared. Their covariance estimates the variance of
the bend when the deviations are uncorrelated as specified in the
[plan](plan.md). This simple comparison misses a second available
contrast. Using both reduces sampling variance to **9.69%** of the
simple comparison's variance under equal independent Gaussian gap
noise. [The proof](proof.md) gives all lengths, an exact counterexample
at seven clicks, and situations in which the reduction need not hold.

## The question this changes

[@kviz781's #2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md)
and [#3523](../gap-contrast/README.md) found associations between
neighbouring intervals. [@abarsegov](https://github.com/abarsegov/whales2human/blob/fb2d4a78182b8253773ab76ddb78de6f8d65813c/experiments/gap-drift.md)
showed how to remove a straight trend and independent gap noise from
five log gaps onwards. [@SeiOkami's #3207](../../theories/current/interior-gap-covariance.md)
and [#3555](../gap-factorization/README.md) give reasons to account
for a **shared click** as well. We change the target to bends, work in
milliseconds and allow independent mark errors at every position. The
result leaves those earlier neighbour statistics intact.

## Two reused catalogues

Compare calls of the same date, group, published type and count (8–10
clicks). Weight cells by their size minus one within date, then average
date units equally, joining 31 March and 1 April 2015 in Dominica.
The first score uses the minimum-length weight vector. The second uses
only the first and last four clicks. Both have expectation zero under
the no-variable-bend model. These are signed estimates in ms².
Negative estimates can reflect sampling or model failure.

| Archive / score | Calls / cells | Positive units | Mean | 95% date resampling interval | Omit one unit | Omit one year | Omit one cell |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Pacific S02](../../SOURCES.md#s02-pacific-codas), minimum | 2,939 / 435 | 66/135 | −38.58 | −167.46 to 100.30 | −86.02 to 1.56 | −58.61 to 9.67 | −87.10 to 9.95 |
| Pacific, ends | same | 65/135 | 243.61 | −169.16 to 727.47 | 103.77 to 316.83 | −21.53 to 337.39 | 103.77 to 321.48 |
| [Dominica S01](../../SOURCES.md#s01-dominica-dialogues), minimum | 413 / 110 | 25/50 | 0.65 | −29.80 to 31.78 | −7.74 to 7.63 | −14.26 to 20.96 | −7.74 to 8.31 |
| Dominica, ends | same | 26/50 | −29.44 | −115.53 to 50.80 | −49.06 to −6.23 | −48.74 to −3.59 | −49.06 to −9.10 |

**Neither primary interval clears zero.** Single dates can change the sign.
Dropping 7 February 2013 brings the Pacific mean to +1.56. Dropping
23 February 2008 brings Dominica to −7.74. Repeated whales, survey
conditions and annotation decisions can link rows and dates. The
10,000 resamples describe variation across these units only.

| Clicks | Pacific calls / cells / units | Minimum [95%] | Ends | Dominica calls / cells / units | Minimum [95%] | Ends |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| 8 | 1,821 / 195 / 115 | −37.01 [−215.19, 140.90] | 467.80 | 205 / 46 / 36 | 20.34 [−44.07, 90.66] | 60.90 |
| 9 | 799 / 149 / 96 | −43.47 [−94.78, −2.62] | −149.40 | 146 / 43 / 39 | −5.15 [−12.20, 1.31] | −54.09 |
| 10 | 319 / 91 / 64 | 1.36 [−7.41, 10.54] | −207.31 | 62 / 21 / 20 | 0.42 [−3.08, 4.00] | 36.71 |

Length rows reuse dates. The pooled result weights within each date.
Sensitivity checks on the minimum score give −14.66 and −80.96 requiring
ten calls per cell (41 units and just **one** respectively), −56.31
and +12.87 pooling types (151 and 51), and −22.24 restoring coarse Pacific
dates (144). On log seconds they give −0.00279 and +0.00092 in squared
log units, with both intervals spanning zero. The [program](score.py)
prints all intervals and omissions. These comparisons are descriptive.

### Would an added bend have been visible?

**Exploratory check after the scores.** [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3972#issuecomment-8123183127)
pointed out that variation on the scale of a fitted bend could easily
go undetected. We retained the primary cells, labels, weights and date
units. Fit each call's gaps by least squares on a constant, a linear
trend and the quadratic q below. Within a cell the fitted coefficient
is a constant from the template plus c plus a projection of the errors.
Under the [model](plan.md) those errors are uncorrelated with c.
Their variance adds to Var(c). Thus the fitted variance bounds the
bend variance **in expectation**, assuming uncorrelated draws within
cells. The observed estimate is no hard upper limit.

| Archive | Mean fitted variance, ms² | 95% unit resampling interval | Small added SD, ms | Passes at small SD | At 10 ms | At 15 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific | 22.855 | 16.919 to 29.888 | 4.8 | 0/200 | 0/200 | 182/200 |
| Dominica | 11.865 | 4.636 to 24.016 | 3.4 | 0/200 | 200/200 | 200/200 |

For gap index i starting at zero, center i within the call, square
the result, subtract the mean square and divide by two to obtain q.
Its second difference is one. The small SD is the square root of the
mean fitted variance rounded to 0.1 ms. Add an independent zero-mean
Gaussian coefficient times q to every call. If necessary raise all
gaps in that call by the same amount to bring the shortest up to
1 ms. This leaves the contrast unchanged. At the small SD this affects
4,061 of 587,800 simulated call instances in the Pacific and 593 of
82,600 in Dominica. Keep all original type assignments and cell
memberships even though durations may change.

[The replay](sensitivity.py) resets NumPy's default generator to
20261227 per archive. Draw one standard normal array per sorted cell,
calls in file order by 200 trials, reusing it across scales. The
original resampling indices are fixed across trials. A pass here
requires the primary lower endpoint and all three omission minima
to be positive in that archive. Both archives already meet the size
and year conditions. We checked each cell's perturbed scores directly
against the quadratic expansion, including the constant adjustment.

The small added signals failed even though the method can separate a
bend in expectation. These are checks on the observed backgrounds with
fixed selection. They give no general power estimate for other noise,
labels or sampling schemes. The negative catalogue result leaves
small bends unresolved.

### What could make the nine-click scores negative?

The sign caught our attention after comparing lengths. In the
[post hoc check](omission-plan.md) removing any one call kept the mean
between −46.48 and −26.43 in the Pacific and −6.06 and −3.40 in Dominica.
This selected contrast is **not** separate evidence of a negative effect.

Take a completely regular 200 ms rhythm. Suppose some recorded nine-click
calls really contain ten clicks, missing either click 3 or 6 equally often.
In one common type, fractions of 18.70% and 6.44% could each reproduce the
respective means. These are the smallest fractions among 28 equiprobable
location pairs **in this example**. At 100% contamination the range is
−1,242.49 to +1,436.07 ms² across pairs, against −40,000 to +20,000 for
the ends. Uniform loss over all interior positions gives zero. These
examples match a single score. They give no estimate of actual missed
clicks, and type selection might separate the resulting patterns.
[Derivation and other counterexamples](proof.md#sources-of-a-false-signal).

### Coverage and scope

* Of 24,237 Pacific rows, exclude 36 incomplete dates and one year conflict,
  807 further label failures, 19,937 outside the length range, 80 on
  [coarse dates](../pacific-steps/README.md) and 437 singleton rows.
  The remaining 135 dates span 16 years.
* Of 8,719 Dominica rows, exclude 8,152 outside the length range, four
  invalid rows, 42 linked rows by [@lemonleks](../../tools/coda-pairs.md),
  another 34 on the day with [known misses](../../theories/current/ending-sound.md),
  and 74 singleton rows. The remaining 51 dates span nine years. The
  table ends at ten clicks. We neither compare the frequency of long
  calls nor infer their chronological order.

No caller identities, direct paths, echoes or recording coverage are
verified by catalogue timing. Scale changes of an uneven template and
conditioning on a type can mimic a bend. The [next test](../../theories/current/timing-curvature.md) needs independently
assigned shapes and independent click picks on located sources on new
dates, including a check for omissions by position. Neither a particular
production rule nor a response by a listener follows here.

## Reproduce

Read the [selection rules and SHA-256 values](plan.md). Keep both CSVs
outside the repository. We used the original [OSF v2 Pacific table](https://osf.io/download/9hwmj/?version=2)
from Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy
Weilgart and colleagues and Pacific field teams (2022), and
[DominicaCodas.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
from Sharma et al., Project CETI (2024), collected and annotated by
the Dominica Sperm Whale Project. Separate table licences unclear.
No input rows redistributed. No other release counted as a new encounter.

From the repository root use Python 3.10+ (tested on 3.12.14). The
independent check and the added sensitivity test need NumPy (tested
on 2.3.5). Set P and D to
the two input paths, Pacific first.

```sh
G=experiments/timing-curvature
python3 -I "$G/weights.py"
python3 -I "$G/score.py" "$P" "$D" --mode units
python3 -I "$G/omission.py" "$P" "$D"
python3 -I "$G/sensitivity.py" "$P" "$D"
out=$(mktemp)
python3 -I "$G/score.py" "$P" "$D" --mode cells > "$out"
python3 -I "$G/recount.py" "$P" "$D" "$out"
```

The weights check prints dimensions 0, 2, 6, 11 for 6–9 gaps and verifies
the equal covariance example. Unit rows give archive, panel, contrast,
calls, cells, date unit and score. The local cell file contains group
labels. Keep it private. [Recount](recount.py) rereads the originals,
works in an orthonormal basis for second differences and uses all
pairwise row differences. Both contrasts match in all **545 primary
cells** within 10⁻⁷ ms². Expect 135 units with −38.578670 and 243.613637,
50 with +0.651323 and −29.441615. This checks arithmetic on the same
calls and supplies no independent biological replication.
