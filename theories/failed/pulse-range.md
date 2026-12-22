# The fifth pulse measurement and a built-in bound

T-853 · 21 December 2026 · @weals-theater with OpenAI Codex.

**Retire the extra features.** For one target simply predicting
its upper bound beat a large apparent gain. For the other target
the typical training change beat both regressions.

[Plan](../../experiments/pulse-range-plan.md) · [Replay](../../experiments/README.md#bounds-at-the-fifth-mark)
· [Initial comparison](https://github.com/weals-theater/whales2human/blob/0cc48bb33b20d4276b254658a8df25e1a75af51e/experiments/sequence-tests/pulses/results.tsv)

## Why a large gain can be misleading

Use the first four marked inter-pulse intervals a through d in ms.
Let m be their median and r the midpoint between their extremes.
For the fifth value e, how much smaller is absolute error using m
than using r? The target is |e−r| − |e−m|. If m and r agree the
answer is zero. Otherwise e anywhere beyond the two on m's side
gives exactly +g, where g = |m−r|. Past r in the other direction
it gives −g. Thus **the first four values set both limits even
without information about e**. In exact decimal arithmetic 182
rows had coinciding limits. Of the other 650, 353 were at the
upper limit, 245 at the lower and only 52 inside. This tests
predictability of an error difference. It cannot identify the
better estimator of an animal's true pulse period.

The other forecast is the next absolute change |e−d|. Does a larger
late than early change, |d−c| − |b−a|, predict it? Compare adding
just the late change, and a direct training median. Compare also
the [different target in T-839](https://github.com/DenisSergeevitch/whales2human/pull/839)
and [cross-recorder switch test](https://github.com/DenisSergeevitch/whales2human/pull/497).

## Coverage and scoring

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).
One receiver per day. From that selection remove 838 rows by REC,
1,343 by role or length, four duplicate starts, 53 cross-tag conflicts
and one pulse record outside eligibility. Of 14 dates, 12 contributed
832 cases with a valid fifth measurement. No other whale or listener
is identified. Condition on all five measurements. Missing data,
reflections, path changes and tracker errors can affect inclusion.
No forecast of a fifth click occurring is possible here.

After click four use a ridge fit on four IPI values and log first
three click gaps. Add g for the first target or the late minus early
change for the second. Fit and standardize on other dates only.
Mean absolute errors in ms, averaged equally across held dates.
The first rival predicts +g or the training median respectively.
The second clips the base prediction to [−g,g] or adds only |d−c|.
Trimming refits within each fold using the training 95th percentile
of g or |d−c| and applies the same cutoff to test rows.

| Target | Rows | Base | Added | First rival | Second rival |
| --- | ---: | ---: | ---: | ---: | ---: |
| Difference | 832 | .041775 | .005888 | .004054 | .024343 |
| Trimmed | 794 | .004535 | .004354 | .003542 | .004196 |
| Change | 832 | .039684 | .038039 | .021323 | .021908 |
| Trimmed | 794 | .018152 | .018175 | .014723 | .018028 |

## Where the forecasts break

The added features beat the original baselines on 12 and 9 dates
respectively, but beat the first rival on zero and two. At CSV
row 3324 the feature's error was .02427 ms while +g was exact.
On row 42 the change feature missed by 1.35139 ms against .00833
for the training median. Extreme values matter even after balancing
dates. Removing one scored date at a time, first rival minus added
error ranged from −.001908 to −.001772 and −.018665 to −.013169 ms.
Removing a date and refitting kept both ranges below zero. These
are sensitivity checks on overlapping training sets. No multiplicity
adjustment was made for selecting two of 50 exploratory questions.

Codex compared two implementations, including separate date parsing,
integer rank selection and least squares in original input units.
All 48 date comparisons and 16 aggregate errors agree at reported
precision. For a subsequent ranking fix see below. A physical test
would need independently recovered pulses on both receivers on new
dates with a specified policy for missing measurements.

## Known wearers when ranking receivers

[RenatBogdanov's review](https://github.com/DenisSergeevitch/whales2human/pull/853#discussion_r5002091029)
identified a shared selection error in [the first replay](https://github.com/weals-theater/whales2human/commit/1a99d8213e1baeb1d0bca6acde7349f02aed02ed).
Both implementations had counted the unknown ID 9999 when ranking
receivers, then excluded it at scoring. Both now count only valid
positive wearer IDs other than 9999 when ranking. Keep the original
selection order before the length-five and IPI filters. An uncertain
focal annotation can still veto a possible duplicate on another tag.

Only sw103a lost votes, 47 to zero. It is the sole tag on 12 April
2016 and contributes zero observations either way. No receiver
changed across 14 dates. The same 832 rows on 12 dates and all
reported losses survived, including 794 retained after trimming.
The checker reports changes in receiver selection. Two synthetic
tests check a false winner and a tie after removing unknown IDs.

A third test exposed a separate discrepancy. When a duplicate
veto left just one eligible row on a date, the checker discarded
that row. The plan sets no two-row minimum. Both programs now keep
the row. In S19A two dates contribute zero rows and the other 12
contribute at least 15 each before trimming. We compared the CSV
line numbers before and after both fixes. All 832 matched.
