# Additional checks on used data, 29 December 2026 UTC

The first partial run exposed only the main candidate coverage and four
retrospective budget curves. There were 275 May matches at 223.496/h
versus 123 Remote, with cutoffs .841 and .008 respectively. The
absolute score shifts across recorders. Retain the original failing
primary. No alarm forecasts have been viewed. Freeze two additional
attempts before their first calculation.

* Transfer again, using the same two held panels and classifier,
  now with timing, concentration, local peak contrast, spectral
  distances, absolute pair level differences, range and local peak
  history only. Drop the absolute relative-to-median energy features
  and all single-pulse spectra. Keep .90 and .50 and the same envelope
  computation. The hypothesis is that dB over local median and a fixed
  phone spectrum are poor travelers.
* Within collection, leave out **all** of one May date or one Remote
  year at a time, fit the original full 59 features on the opposite
  date or year (thus training from only one recording for 2023).
  Use the original training mask, .90, .50, .99 and .50 token cap
  and rank envelopes. All potentially related clips within a recording
  day stay together. This cannot exclude familiarity with individual
  whales or devices across years / dates. A reverse split is a diagnostic
  of shift, not a calendar-forward deployment. No test tuning.

Report pressure and ranking as for the original. Add no-clipping alarm
and raw+before intersections, and split full alarms into three fixed
weakest-pulse energy to pre-x noise ratio bands below 25, 25..<40
and ≥40 dB. Audit one full issue per file by direct rolling integer
window sums for all 18 predicted comparisons. Verify each positive
fourth bound with its own ≥50 ms forecast. Rank coverage means number
of distinct reference rows that had any candidate (no guarantee after
score suppression). Preserve only aggregates.
