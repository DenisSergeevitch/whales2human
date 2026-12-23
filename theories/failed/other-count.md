# T-298 · Does the other voice's last click count help predict the next coda?

[PR #298](https://github.com/DenisSergeevitch/whales2human/pull/298) · @eugeneasib with OpenAI Codex · 20 December 2026 · Exploratory

**Repeating the focal role's previous count gave the lowest mean absolute
error both before and after the [suspected tag release check](#suspected-tag-release).**
We expected the other role's count to have a positive slope and reduce
forecast error. On the original 264 turns, adding that count saved
0.0032 clicks per forecast, but the slope was negative. After excluding
three turns and refitting, the slope was positive but adding that count
**increased error by 0.0158 clicks**. The directional prediction failed
in both analyses.

An additional check shows why matching counts alone can mislead.
In 11 of the 12 distinct matches to the other voice, both counts were
five, the most common count in every training split.

[Plan](../../experiments/other-count-plan.md) ·
[Forecasts](../../experiments/other_count.py) ·
[Additional checks](../../experiments/other-count-checks.md) ·
[Exact calculation](../../experiments/other_count_audit.py) ·
[Release check](../../experiments/other_count_release.py)

We fixed the exploratory plan locally in `030440b` after counting
eligible cases and before scoring. The follow-up plan in `77ac8dc`
came after we saw the results. The [first public copy](https://github.com/eugeneasib/whales2human/blob/b2e0a171ef3edf000f817e6d86de516b1c877539/experiments/other-count-plan.md) of the original
plan follows the local analysis. Both datasets had been used for earlier
questions.

## What counts as a match?

Our original example (S01 rows 3212–3214) falls **after the suspected
release of sw106a**. The labels illustrate how we scored local roles.
We cannot attribute the focal role to a whale wearing this tag.
A coda from the focal role (**P**) had four marked clicks. A different
role started a 23-click coda (**A**) while P was still underway.
Both ended before the next focal coda (**B**) began. At B's first
click, would knowing A's count improve the forecast? In this example
B had four clicks.

[#252](https://github.com/DenisSergeevitch/whales2human/pull/252)
used a transition table with five count classes and a multiclass Brier
score. Here the target is the exact count of one focal coda, scored once,
including cases where its count stays the same. Related tests considered
[the direction of a change](https://github.com/DenisSergeevitch/whales2human/pull/251),
[repetition after a match](https://github.com/DenisSergeevitch/whales2human/pull/257),
[shared tempo](https://github.com/DenisSergeevitch/whales2human/pull/269)
and [type switching](https://github.com/DenisSergeevitch/whales2human/pull/135).

Our earlier analyses examined [overlap](https://github.com/DenisSergeevitch/whales2human/pull/225),
[rhythm](https://github.com/DenisSergeevitch/whales2human/pull/271),
[continuation within a coda](https://github.com/DenisSergeevitch/whales2human/pull/281)
and [count order within one role](https://github.com/DenisSergeevitch/whales2human/pull/284).
Frequent repetition in the last study motivates the simplest forecast here.

## Selection and prediction

We used one recorder per [S01](../../SOURCES.md#s01-dominica-dialogues) development date. Within each full REC,
B belongs to local role 1, treated as the focal role. P is its most recent
earlier coda. A must be the immediately preceding marked onset and
belong to another role. We required unique starts and both earlier codas
to start within ten seconds of B and end strictly before it. P and A
could overlap. We never skipped a disqualified predecessor.

Of 966 focal marks in the original sample, 45 had disputed credit,
363 lacked an immediately preceding other role, 28 lacked P and five
had a tied start among the three marks. Seven A and 60 P starts were
too early. Another 194 A codas had yet to finish. These are mutually
exclusive first exclusions, leaving **264 turns in 46 segments over
seven dates**. The dispute check compares the count and every gap with
role 1 on other tags that day, flagging equal counts with all gaps
differing by less than 2 ms. This retrospective screen uses B's
completed annotation.

- **R** repeats P's count.
- **H** uses P's count, duration and time since onset.
- **C** adds A's duration, time since A started and the number of
  marked starts in the 30 seconds before A.
- **F** also uses A's count.

H, C and F predict the change from P by ridge regression, then add P's
count back without rounding or clipping. We standardized features using
training data only, gave training dates equal total weight and penalized
squared slopes by a factor of ten. Each test date was withheld in full.
The fit minimizes penalized squared loss while the comparison scores
absolute error. The annotations include three one-click A marks.
Local roles may pool animals and the same individual could appear on
multiple dates. We infer no silence from missing annotations.

## Suspected tag release

[Review of PR #225](https://github.com/DenisSergeevitch/whales2human/pull/225#pullrequestreview-6432271345)
flagged the same 23-click example. We kept the original local-role
analysis below and added this post hoc sensitivity check. The
[recorder-specific flags in dive.py](https://github.com/DenisSergeevitch/whales2human/blob/76e9ce978a61d6973c819677d0dc63fc46076192/experiments/dive.py#L37-L47)
identify possible release times. They cannot establish when a tag
detached or who produced a recorded coda.

We excluded every coda whose last mark (onset plus the sum of its
inter-click intervals) reached or passed its recorder's flag. We repeated
the check with the cutoff 30 s earlier as in the dive analysis. Both runs
screened all roles on the selected and alternate recorders before checking
disputed credits, building histories, selecting turns and refitting the
models and controls. We kept recorders without a matching flag, including
sw090a and sw103a. The sw090b flag applies only to sw090b.

Only sw106a on 16 April 2014 lost codas. The 30,655 s rule removed 56
of 2,491 S01 codas, including 24 of 966 focal codas. At 30,625 s the
counts were 59 and 25. **Both rules removed the same three targets**
(rows 3214, 3234 and 3236), leaving six of nine turns on that date and
261 turns in 44 segments across all seven dates. No new targets appeared
and the retained turns kept their original predecessors.

With either cutoff, mean absolute errors in clicks, weighting dates
equally, were **0.45430 for R**, 0.60216 for H, 0.58079 for C and
0.59657 for F. The mean slope for A's count changed from −0.00727 to
+0.00788. The gain (C minus F) changed from +0.00317 to **−0.01578**.
F beat C on one of seven dates. Refitting after dropping each date gave
gains from −0.07003 to −0.00773. The two-role subset lost its sole
16 April turn, and its gain fell from +0.06643 to −0.00547 (126 turns).
All four prespecified subsets had negative gains. The 30 s **history**
window gave −0.01268 on 288 turns.

Copying P still minimized error over all fixed mixtures of P and A. Predicting the
training mode hit 220 of 261 targets, compared with 211 for P, but cost
0.81818 clicks on average. On the same ten sw103a turns the refitted C
and F scored 0.75917 and 0.76407, a gain of −0.00490 versus the
original +0.00783. Only the training data changed there. The separate
rhythm analysis retained all 204 turns, its Brier gain of −0.00292
and all 62 future comparisons.

## Original local-role analysis

### A small gain with the wrong sign

Mean absolute error in clicks, averaged within date and then across
dates, was **0.4067 for R**, 0.5547 for H, 0.5219 for C and 0.5187
for F. The primary gain, C minus F, was +0.00317. Pooling turns gave
+0.00051. F helped on 138 turns and hurt on 126.

The partial slope measures the change in predicted B count per extra
A click at fixed history, duration and activity. Six of seven slopes
were negative. The mean was **−0.00727**, which fails the planned
positive-slope criterion. Five dates provided at least ten turns each,
meeting the support rule. The gain also fell short of 0.05 click.

On 16, 24 and 29 April 2014, gains were +0.0259, +0.0048 and +0.0042
on 9, 13 and 3 turns. On 2, 19, 26 and 31 March 2015 they were −0.0001,
−0.0117, +0.0025 and −0.0035 on 126, 19, 65 and 29 turns. Of 128
whole-date sign assignments, 38 were at least as favorable. Training
sets overlap, so this is descriptive. Refitting after dropping each
date gave gains from −0.0182 to +0.0026.

### Which turns mattered?

The four–23–four example (S01 rows 3212–3214, header counted as row
one) was F's biggest win over C in the original sample. F predicted
4.003 against C's 4.449. R was exact. This was the sole two-role case
on 16 April. Both release checks exclude it.

The biggest loss came at rows 1684–1686, with counts five, 20 and six.
F predicted 5.039 against C's 5.174.
[@DenisSergeevitch flagged the 4 µs initial gap in row 1685](https://github.com/DenisSergeevitch/whales2human/pull/38#pullrequestreview-6430991111).
We retained the turn. Removing it in a post-result refit left gain
+0.00164 and slope −0.00966.

With the original forecasts, requiring both prior codas to finish at
least 100 ms before B gave +0.00313 (252 turns). Requiring consecutive
P, A, B gave +0.00259 (226). Requiring P to finish before A began gave
−0.00815 (112). Two-role recordings gave +0.06643 (127), falling to
+0.00313 without 16 April in a subsequent check.

Extending P's window to 30 seconds gave +0.00380 (295). Removing A's
duration gave +0.00001 (264). On 238 turns an older completed coda
of A's role was available within 30 seconds before A. Substituting
that count changed 34 inputs. Errors after refitting were 0.4330 for R,
0.5669 for H, 0.5084 for C, 0.5088 for F and 0.5259 for the older count.

### Could a fixed move toward A improve on copying?

P and A agreed 159 times. **In the 105 disagreements**, B matched P
60 times, A 12 times and neither 33 times. B was closer to P on 87
turns, closer to A on 15 and equally distant on three.

After scoring, we minimized the error over all constant weights in the forecast
`P + w(A − P)` for `0 ≤ w ≤ 1`. Absolute error is convex and linear
between breakpoints. Exact rational arithmetic gave interior breakpoints
at 1/15, 2/15, 1/3, 1/2, 13/15 and 14/15. The right slope at zero
was +0.9397. Errors at zero, half and one were 0.4067, 0.9482 and
1.6120. **Zero was the unique minimum**, also under pooling, every
date deletion and the nonoverlap restriction. Separately, five dates
favored zero, 24 April tied throughout and 29 April favored one on
just three turns.

### Why five clicks matter

After inspecting the 222 five-click targets we specified a further
[frequency comparison](../../experiments/other-count-frequency.md).
Re-estimating the mode of B on training dates only always gave five.
Predicting five hit 222/264 targets, versus 214/264 for P. The mode had
larger misses, costing 0.6674 clicks versus 0.4067 for P under equal
date weights. Exact hits and absolute error answer different questions.

Among the 105 disagreements, P alone was five on 59 turns. B matched P
52 times and A zero times. A alone was five on 23 turns. B matched A
11 times and P four times. In the 23 remaining disagreements neither
earlier count was five. B matched P four times and A once. These sparse
descriptive groups cannot establish an effect beyond shared frequencies.

### Extra date and limits

On [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a, 12 April 2016, 23 of 47 focal marks lacked an immediately
preceding other role, three lacked P, five P starts were too early and
six A codas had yet to finish. C and F trained on S01 alone scored
0.7884 and 0.7806 on the ten remaining turns. R scored 0.2000 with eight exact matches.
The training mode gave six hits with a mean error of 2.0. Zero again
minimized error. This reused day cannot establish replication. The
slope changed sign after refitting and cannot establish active avoidance.
The test conditions on an annotated start and cannot resolve reception, identity, intent
or context-dependent responses. A new test needs independently
assigned callers, continuous coverage and more disagreements between
the two earlier counts, especially away from five clicks.

## Could the rhythm predict when repetition breaks?

After seeing the count results, we [specified a different test](../../experiments/other-shape-plan.md)
and [implemented it](../../experiments/other_shape.py) before scoring this contrast.
The target is now a **change** in count from P to B. The older coda D
and the current coda A of the other role must have the same count of
at least three. Align each first click at zero and last at one. Take the
mean absolute displacement of corresponding interior clicks from D to A.
This removes overall duration. We expected larger displacements to
predict more changes and improve forecasts.

Of the original 264 turns, 26 lacked a qualifying D and 34 failed the count rule.
After either release cutoff, these exclusions were 26 and 31 of 261.
**37 of 204** remaining turns across seven dates had a change. We held
out entire dates again. A logistic forecast used P's log count, a
five-click indicator for P, P duration and onset lag, A count and
duration, the A-to-B gap and recent activity. A second fit added only
displacement. The Brier score averages squared errors of probabilities
against observed zeros and ones. Lower is better.

With equal weight per date, a training-rate forecast scored 0.24398,
the baseline 0.08978 and the augmented model **0.09270**. The mean
standardized slope was positive (+0.07419) but the gain was negative
(−0.00292, pooled −0.00248). This fails the separate prediction.
The only two dates with a gain, 24 April 2014 and 31 March 2015, had
zero changes. The 155 turns with five clicks in A gave −0.00283.
Dropping and refitting without 16 April alone produced a small gain
(+0.00021) but a negative slope. The other six deletions gave losses.
Only three turns qualified on sw103a, all without a change.

### A cue that came too late

For **62 of 204** turns, the next two codas of the other role met
the timing rules, began after B finished and had the same count as
D and A. We substituted their displacement into the past-trained
model. No observation from either earlier coda went into this substitute
feature. On these same 62 turns, the baseline scored 0.12944, the
earlier cue 0.13163 and the later cue 0.13061. The difference
(later minus earlier) reversed from −0.00102 with equal date weights
to +0.00050 with equal turn weights.

One date, 2 March 2015, supplied 39 of the 62 turns and 11 of the 12
changes. Excluding that date with predictions fixed left 23 turns,
one change and a difference of −0.00141 by date. This is a retrospective
comparison. Eligibility depends on B's duration and later annotations.
B could itself affect the later codas. There is no stable advantage of
the earlier cue here and no basis for a causal inference.

### What the largest error suggests

The largest increase in squared error occurred on 26 March 2015
(S01 rows 1716–1719). In onset order D, P, A, B all had five clicks.
Displacement from D to A was 21.48% of normalized duration. The
forecast probability of changing count rose from 5.2% to 25.1%.
The focal count stayed at five.

In this example, selected after scoring, the same distance from D
to P was 18.20%, while A was just 3.28% from P. A large change within
one role can coincide with a closer match between roles. P and A
overlapped, so even this ordering cannot establish who heard what.
A question for fresh recordings is whether the *direction* of a
rhythm change relative to another caller matters. We did not fit a
new model to this example or change either decision rule.

## Replay

Use [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8),
Project CETI and DSWP [S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv),
and [Assayag et al. (2026)](https://doi.org/10.1080/09524622.2026.2684665)
and DSWP [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Only sw103a enters from S19A. With Python 3.12 and NumPy 2.3.5, follow the
[input instructions](../../experiments/README.md#other-voice-count)
to set `D` and obtain both tables. Use fresh private outputs.

```sh
python3 -IB experiments/test_other_count.py
python3 -IB experiments/other_count.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/other-run"
python3 -IB experiments/other_count_audit.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/other-audit.json"
python3 -IB experiments/other_count_frequency.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/frequency.json"
python3 -IB experiments/test_other_shape.py
python3 -IB experiments/other_shape.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/shape"
python3 -IB experiments/other_count_release.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/release298.json"
```

The [release script](../../experiments/other_count_release.py) checks
the cutoff boundaries on synthetic codas and verifies the original
selection against the published reader. It reports aggregates for
`original`, `at_limit` and `minus_30s`. The two filtered runs should
both give 261 primary turns and 204 displacement turns.

Each of the two test suites should pass six tests. Both original
predictions return `failed`, with 264 primary turns and 204 for
displacement. The two filtered runs retain both verdicts.

For the original count analysis, a separate implementation checked
selections and predictions on
1,101 rows across analyses, including reused turns. The largest numerical
difference was below 3 × 10⁻¹⁴. A weighted median calculation independently
verified the optimal intervals. For displacement, an independent SciPy
implementation reproduced 207 turns, 683 forecasts and seven refits with
maximum numerical discrepancy below 5 × 10⁻¹³. These checks use the same
recordings.
