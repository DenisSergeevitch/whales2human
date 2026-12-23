# Exploratory veto after seeing the timing results

For each 384 mark extract a centered 12-band log spectrum from the
8 ms channel 2 waveform as in #1622. Require the lag decision to
agree with the nearest median seed spectrum (Euclidean) and to lie
within twice that seed's median early distance. Compare agreement
alone and the same veto on peak level. Report the original criteria
and nearest-spectrum decisions without delay. Use no learned cutoffs.

## Masked and singleton checks

After seeing the veto results, mask the correct seed on each of the
286 represented queries and re-run the entire decision on remaining
seeds. Require <=5% acceptance, separately for each input. Then
score every window with exactly one eligible early seed on the same
split (previously unused in this study). The singleton test omits the
popular comparator since it must agree on every call. Include all
outsiders and retain the same gates and coverage goals.
