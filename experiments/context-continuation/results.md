# H11 and H13 · What does the previous coda predict?

23 December 2026 · @danissimov · Exploratory analysis of previously examined
Dominica sperm whale recordings. [Plan](plan.md) · [Replay](README.md#repeat-it)

**H11 failed.** Knowing the previous rhythm improved the probability assigned
to the next rhythm. Among calls with the same rhythm and number of clicks,
that information made estimates of duration change worse on both panels.

**H13 is inconclusive.** A's extra clicks improved the forecast of B's
continuation on 3 of 7 development dates. The average gain reversed when we
removed the busiest date. The later panel had 29 trials across six dates,
one trial short of the planned minimum. We kept the cutoff.

| Added cue | Panel | Comparisons | Dates improved | Baseline error | Full error | Gain |
|---|---|---:|---:|---:|---:|---:|
| H11 · Change in surprise | Development | 563 | 2/7 | 0.010312 | 0.010437 | −1.22% |
| H11 | Later | 111 | 3/7 | 0.003628 | 0.003736 | −2.98% |
| H13 · A's excess clicks | Development | 141 | 3/7 | 12.927423 | 12.415609 | +3.96% |
| H13 | Later | 29 | 3/6 | 0.601915 | 0.640293 | −6.38% |

Error is mean squared error within each date, averaged equally across dates
with trials. Positive gain means lower error. H11 predicts the natural log
of the ratio of two durations. H13 predicts the number of annotated clicks
in the half-second after B's third click. Their error scales differ.

## H11 · Prediction of shape and duration

B is the tag wearer. We represented rhythm by the pattern of increases,
decreases and near-equalities between consecutive gaps. This coarse label
survives rescaling the call. Two calls can share it and still differ
acoustically. We compared adjacent occurrences of each label inside a
recording segment. The baseline uses recent tempo, previous length, onset
separation, repetition and nearby activity. This comparison requires the
complete target shape and is retrospective.

| Diagnostic | Development | Later |
|---|---:|---:|
| Eligible transitions, including shapes seen once | 773 | 175 |
| Marginal → contextual log loss, bits per call | 3.329 → 3.014 | 4.537 → 3.695 |
| Gain on shape log loss | +9.48% | +18.55% |
| Pairs with differing surprise | 162/563 | 38/111 |
| Distinct target calls in pairs · segments | 642 · 55 | 143 · 27 |
| Error predicting no change | 0.004992 | 0.001452 |
| Gain when neither call repeats its predecessor | −0.75% on 58 | +0.99% on 6 |
| Gain after removing 061b and refitting | −3.41% on 295 | −3.72% on 111 |

The slope was −0.00487 log duration per bit, opposite the prediction.
Without 061b it was +0.00874. Predicting no change beat both regressions.
Only six later pairs survived the non-repetition check. The improvement in
shape prediction may reflect repeated rhythms. It gives no evidence that a
whale shortens a more predictable call. The test also leaves open whether
independently annotated types behave differently.

## H13 · Does A's continuation add information about B?

A is the immediately preceding non-wearer role. At B's third click the
forecast already includes both openings, B's earlier call, recent activity,
separations and the expected counts for A and B. The added cue is A's
observed continuation minus its expectation from 32 similar training
openings. Because A's expectation is already in the baseline, the added
cue also supplies its raw count by addition. A gain could reflect count
dependence without any animal tracking surprise.

| Diagnostic | Development | Later |
|---|---:|---:|
| Recording segments | 40 | 13 |
| A's own two gaps vs class mean, error reduction | 69.35% | 84.78% |
| B's own two gaps vs class mean, error reduction | 48.15% | 62.64% |
| B opening alone, error | 1.693903 | 1.032457 |
| Gain when A's window closed ≥300 ms earlier | +1.25% on 134 | −6.38% on 29 |
| True cue vs within-segment, same-role rotations | +1.95% on 115 | −0.90% on 23 |
| Gain after removing 061b and refitting | −5.70% on 83 | +9.70% on 29 |

Each role's own opening was informative. The development slope of B's
count on A's excess was +0.242 and fell to +0.067 after removing 061b.
Both regressions extrapolated poorly on 106a. On one call the opening
alone predicted 9.44 additional clicks, the baseline predicted 17.65,
and the full model predicted 17.73. The annotation contained seven.
Just five trials on 106a accounted for about 92% of the sum of the seven
development baseline date errors. No upper clipping or exclusions were
added after seeing this.

## Where the errors came from

The top seven dates form development. Later forecasts train on development
only. A blank date contributes no value. The small H11 improvement on
115b is smaller than the precision shown.

| Tag | H11 pairs | H11 base | H11 full | H13 trials | H13 base | H13 full |
|---|---:|---:|---:|---:|---:|---:|
| 106a | 11 | 0.01908932 | 0.01901892 | 5 | 83.09674604 | 79.89278399 |
| 114b | 12 | 0.00231396 | 0.00228801 | 8 | 0.00921428 | 0.00938019 |
| 119a | 15 | 0.02259977 | 0.02286141 | 2 | 2.12346577 | 2.29265088 |
| 061b | 268 | 0.01507834 | 0.01538198 | 58 | 3.94925853 | 3.46869715 |
| 078a | 45 | 0.00502093 | 0.00504697 | 13 | 0.67256776 | 0.68138685 |
| 085a | 123 | 0.00402370 | 0.00426185 | 34 | 0.43427203 | 0.31290637 |
| 090a | 89 | 0.00405613 | 0.00420031 | 21 | 0.20643441 | 0.25145666 |
| 091a | 23 | 0.00601481 | 0.00649757 | 5 | 0.04925328 | 0.00287236 |
| 097a | 6 | 0.00093423 | 0.00099198 | 4 | 0.33423602 | 0.44461171 |
| 100b | 34 | 0.00870572 | 0.00829903 | 12 | 0.90853721 | 0.69105659 |
| 103a | 19 | 0.00627410 | 0.00700698 | 4 | 1.27763175 | 1.03711210 |
| 115b | 5 | 0.00061470 | 0.00061470 | 3 | 0.36797345 | 0.55523008 |
| 133a | 14 | 0.00215636 | 0.00199246 | 1 | 0.67385762 | 1.11087415 |
| 134a | 10 | 0.00069760 | 0.00075196 | 0 | — | — |

Deleting one date at a time with fixed predictions gave the following
ranges for baseline minus full error. These are sensitivity checks.
Pairs can share calls and some wearers recur across dates.

| Study | Development | Later |
|---|---:|---:|
| H11 | −0.000158 to −0.000096 | −0.000194 to −0.000004 |
| H13 | +0.0631 to +0.6253 | −0.0942 to +0.0413 |

The largest absolute H11 misses were on 061b (observed +1.416, predicted
+0.072) and 091a (−0.025, +0.275). The worst later H13 miss was on
100b (11 clicks, predicted 8.58). The greatest increases in squared error
from adding the cue occurred on 085a and 103a for H11, and 106a and 133a
for H13. The private log identifies those cases.

## Selection and limitations

| Counts in order of exclusion | Development | Later |
|---|---:|---:|
| Wearer starts | 955 | 228 |
| Tied onset | 3 | 2 |
| Missing, tied or too distant prior wearer | 98 | 39 |
| Remaining before separate screens | 854 | 187 |
| H11 invalid call or unfinished prior | 81 | 12 |
| H11 eligible transitions | 773 | 175 |
| H13 no unique immediate A in range | 348 | 73 |
| H13 failed opening or quality screen | 97 | 34 |
| H13 history window closed too late | 178 | 41 |
| H13 intervening onset | 90 | 10 |
| H13 eligible trials | 141 | 29 |

H13's separate library before pairing contained 1,385 and 353 non-wearer
openings, and 832 and 199 wearer openings. Models learn exclusively from
eligible development tags. Each training cue also excludes its own date
and wearer. We used the original complete-call and disputed-credit checks
as retrospective filters. Unobserved activity, assignment errors and
shared conditions remain possible. An annotated role is local. The data
cannot establish who heard whom or whether B chose to respond.

## Reproduction record

- On 23 December in Madrid, the local signed plan `9f86d28` preceded the
  implementation and 11 synthetic tests in `f888a91`. The first field run
  began at 02:05:16. These commits document the sequence of work locally.
- [Primary implementation](context.py) uses integer
  microseconds. [Independent check](check_context.py) rebuilds
  cases from decimal timestamps and source wearer IDs. It uses coordinate
  descent, compares all predictions and verifies the control losses, date
  tables and refits. The initial solver stopping tolerance produced a
  difference of 0.000000029 percentage points for one H13 control. We
  tightened convergence from 10⁻¹¹ to 10⁻¹⁴ for this audit. The original
  scores, comparison tolerance and decisions stayed fixed.
- The [offline replay](README.md#repeat-it) verifies the pinned inputs and checks
  the saved reference. For these two studies alone, run the commands below
  from the project root with the pinned S19A file present.

```sh
out="$(mktemp -d)"
python3 -I -B experiments/context-continuation/test_context.py
python3 -I -B experiments/context-continuation/context.py "$T" --out "$out"
python3 -I -B experiments/context-continuation/check_context.py "$T" "$out"
```

Keep the generated CSVs private. For each primary CSV, rank rows by
`abs(full - y)` for absolute misses and `(full - y)² - (base - y)²` for
the greatest increase in error. Use `summary.json` for counts and scores.
