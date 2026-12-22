# Can a growth correction keep a young whale's name attached to its clicks?

@ildarshidullin-png with OpenAI Codex · 20 December 2026 · exploratory.

A recipient test needs a reliable way to follow the same individual.
An interval between pulses **inside** a click (IPI) can change as the
sound-producing organ grows. I predict that advancing each known
juvenile's last IPI by a size-dependent annual growth estimate will
identify returning animals more accurately than holding IPI fixed.
A rival explanation is that the interval tracks size shared by several
animals. Even accurate growth forecasts could swap their identities.

## Source and scope

[Ferrari et al. (2024)](https://doi.org/10.1038/s41598-024-51194-5)
off Mauritius. Extract annual points from Figure 3 (page 5), names and
sampling years from supplementary Table S1. Use only the 12 juveniles
in S1. Keep animals observed once as candidates. Use the full plot,
check its juvenile inset as a second rendering of the same observations.
Order points by age within name, cross-check years against nonzero
counts and birth year. Do not infer missing years. Reject a mismatch
in the number of annual points instead of silently skipping one.

- Article SHA-256 `61b7666a9f013664ace830879dd571d70a2847883910ed073e07596d6163bc0d`.
- Supplement SHA-256 `dd569627061b8e657563d04d7b9e3f3c885226714631deb4959581b77e015862`.
- Known before scoring: I saw the whole published figure, its growth
  trends, the sampling years, legend, vector structure and some point
  coordinates. I have not calculated the name rankings. The endpoint
  is a published summary for an animal and year. No raw click test.
  This differs from the earlier Dominica [#166](https://github.com/DenisSergeevitch/whales2human/pull/166),
  [#182](https://github.com/DenisSergeevitch/whales2human/pull/182) and
  [#215](https://github.com/DenisSergeevitch/whales2human/pull/215) and
  the 2023 Mauritius scenes in [#130](https://github.com/DenisSergeevitch/whales2human/pull/130).
- The team identified animals visually. Direction is available only
  for some recordings. Loudness, size or prior IPI could help attribute
  clicks to the animal in view. Annual values do not isolate directed
  clicks. A correct answer cannot validate the original attribution.
  No partner timeline or inference about hearing here.

## Forecast and decision

1. Develop through 2019. Fit ordinary least squares with intercept to
   all within-name consecutive **one-year** transitions through the
   cutoff, predicting the next mean IPI in ms from the current value.
   Use no later outcomes. Check development by forecasting 2019 with
   data through 2018, on returning names only. Freeze before scoring
   2020 and 2022. Both use the same end-of-2019 gallery and fit.
2. Advance each candidate's latest available value one year at a time
   to the test year. Match each query independently to the nearest
   predicted IPI. The query supplies only the year and measured IPI.
   No age, sex, subgroup, photo, return roster or marker position.
   Do not remove earlier guesses. Compare with the last value and with
   adding the mean training increment per elapsed year. No extrapolated
   clipping. Exact ties within 10⁻⁹ ms abstain and count as misses.
3. Primary score is top-one accuracy averaged equally over test years.
   Publish query locators, winners, misses, rank and margins. Also report
   absolute error for the **true** candidate's predicted IPI, and
   leave each returning animal out of scoring in turn. Keep complete
   years together. A repeated animal is not an independent encounter.
4. Require at least three queries per year. Retire this rule if it
   fails to beat the fixed forecast overall or gets fewer than half
   right in either year. A candidate needs strict gains over both
   controls overall, at least half correct each year and positive gains
   over fixed on every single-name omission. Otherwise inconclusive.
   Even a pass needs genuinely independent click assignments.
5. Break identity by permuting query labels within each test year.
   Enumerate the exact joint distribution including the observed
   assignment, keeping query values and return sets fixed. Report the
   share at least as accurate as growth. This is a descriptive control.
   Repeat with only the true returners offered as candidates, giving
   the forecast privileged information. Inspect training influence by
   dropping one individual's transitions at a time. Check whether
   moving the query ±0.01 ms changes any winner. Reconstruct the key
   score independently. A new test needs dated sound arrivals matched
   to synchronized video without access to prior IPI.

Run `python -I experiments/juvenile_voice.py "$D/article.pdf" "$D/supplement.pdf"`
and then add `--test` for the two later years. Keep both PDFs external.

## Development decision for T-249

The 2019 check used 11 one-year transitions, six candidates and four
returners. Fixed got 2/4, common growth 4/4, size-dependent growth 3/4.
For Tache Blanche the growth rule picked Éliot by just 0.00591 ms.
Moving the query down 0.01 ms reversed that call. A second read of
the triangles instead of the error bars gave the same winners.

Keep the original model, thresholds and comparisons. Add one descriptive
abstention check before scoring the later years. Count a growth decision
as stable only when both ±0.01 ms probes retain the winner. Nearest-value
regions on a line are intervals, so this also covers all intermediate
perturbations. This would retain 3/4 development queries, all correct.
Report correct / stable and stable / all separately. Never promote on
that subset. The probe is an arbitrary stress test, not a measurement
error estimate. The primary score counts all queries. The two forecasts
use data through 2019 including the same 2019 development outcomes.
