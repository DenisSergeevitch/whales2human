# Confidence tracked label agreement. Filtering lost its advantage at fixed file counts

T-840 · [#840](https://github.com/DenisSergeevitch/whales2human/pull/840)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/292796988f97c19503e57fe5fedfae9716f7bd50)
· [Replay](../../experiments/README.md#two-model-flags-within-recording-files)
· [Independent check](../../experiments/type_flags_check.py)

Two predictions from a [50-question screen](https://github.com/weals-theater/whales2human/tree/a988785afe4110f6d16e88f85cb93c4028e639f5/experiments/interval-atlas/med)
met different fates. **High confidence marked closer agreement within
files. Choosing which training calls to drop by their model flags
did no better than dropping the same number at random within each
file and type.** This is a check on how a model labelled calls.

## What was available?

We reused [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects).
Of 5,291 rows, 3,536 had four clicks and three positive intervals.
After click four we assigned each sequence to the nearest template
in log seconds. Each template is a type's three componentwise medians.
Use Euclidean distance and the lower type number on ties. Each test
area-year uses only the other area's training calls from other years.
Require five clean training rows per type and two eligible types.
This excludes 33 test calls, leaving 3,503 across 326 files, 111 dates,
113 area-date visits and 16 years.

The published type, maximum assignment probability (codamax) and
contamination flag come from the same underlying analysis. Its
training may include these test dates. We measure agreement with
that catalogue. We cannot establish type accuracy in nature, noise
in the recording, individual identity, hearing or a behavioral effect.

## Two controls motivated by [file differences](https://github.com/DenisSergeevitch/whales2human/pull/805)

We averaged calls or matched cells within file, then files within
visit, visits within year, and years equally. Differences below
are percentage points. Ranges resample the years 9,999 times using
fixed predictions. Training pools recur, so the ranges describe
sensitivity to the observed years.

| Comparison | A | B | A minus B | 95% range | Year wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| High vs lower confidence, same file, type and flag | 89.572% | 66.232% | +23.340 | +16.435 to +30.255 | 14/15 |
| Also split by template margin | 87.383% | 69.221% | +18.162 | +10.388 to +25.752 | 13/15 |
| Clean training vs count-matched random training | 75.208% | 75.242% | −0.035 | −0.113 to +0.048 | 3/16 |
| Clean training vs all training rows | 75.208% | 60.143% | +15.065 | +6.012 to +26.612 | 13/16 |

### Keeping confidence as a diagnostic

The earlier comparison was 90.42% versus 66.85% in 195 area-date-type
cells. Now hold recording file and contamination status fixed too.
Compare codamax ≥.90 with lower values inside every resulting cell
with both levels. Use only clean templates. The test label and flag
stratify the comparison after prediction. There are 264 such cells
in 181 files on 83 dates, with 1,232 high and 1,023 lower confidence
calls. Unmatched calls contribute no contrast. The high group wins
by 19.40 points in the Balearics and 29.01 in the Hellenic Trench.
Omitting any one year leaves +21.32 to +25.01 points.

There are 25 cells where the higher group did worse. For example,
codanum 63 matched at lower confidence while 67 missed at high
confidence. Also separate cases where the second-nearest template
is at least twice as far as the nearest. This leaves 274 cells
in 161 files on 80 dates. The gain persists. This coarse margin
cannot fully account for how the original catalogue assigns types.

### Retiring the filter advantage

The earlier comparison gave 74.65% vs 59.18% when training on
clean vs all calls. Under file weighting a similar gap remains.
But excluding calls also changes the balance of training files.

For each training file and type retain as many random examples
as there are clean ones, drawing without replacement. Repeat
199 times, comparing mean correctness with clean training on the
same test calls. The random control reproduces each cell's retained
size exactly, including zero. Only 128 of 770 occupied file-type
cells across the source have both flags. In 46 cells all rows carry
the contamination flag. The two rules have little room to differ.

The filter changes agreement by +0.099 points in the Balearics and
−0.165 in the Hellenic Trench, and −0.063 to −0.012 omitting each
year. On 3,271 clean test rows it gives 77.259% vs 77.344%. On
232 flagged rows it gives 53.240% vs 52.654%. For codanum 6162,
clean templates missed and 174 of 199 random libraries matched.
The primary gain is nonpositive, so this prediction fails. The
interval includes zero and does not establish harm.

As a post hoc numerical check, 3,415 test calls had unchanged
correctness across random libraries. Across the 199 draws the
Monte Carlo standard error of the mean was 0.009 percentage
points. This measures simulation precision only.

## Can we reproduce the difference?

The second program reconstructs test cases from raw columns, draws
training row indices, calculates squared distances and averages
using exact fractions. It checks all 3,503 sets of predictions and
all 199-draw hit counts, including 697,097 simulated assignments in
total. Both programs use the same random seeds and the same source
observations. The next test needs types and confidence calibrated
on training dates alone, with independent labels for held recordings.
