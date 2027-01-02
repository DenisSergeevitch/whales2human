# Does CI05 lose mid-low frequency power relative to CI04?

2 January 2027 · @ignatnikitenko with OpenAI Codex · exploratory archive audit for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

[SanctSound](https://doi.org/10.25921/saca-sp25) deployment 01 lists gradual sensitivity loss below 500 Hz at CI05 from 8 December 2018 and below 100 Hz at CI04 from 28 November (malformed hour, use date only). Can CI05 supply a stable background comparison for acoustic searches? A change in local shipping or weather could mimic drift. Compare the band between those warnings with higher frequencies, a second station and an earlier change. [T-5626](../../theories/failed/fk01-turnover.md) compares other stations on different dates. [T-5522](../../theories/failed/channel-clocks.md) shares November dates at CI01/02. Possible S1373P excerpts and all simultaneous views stay together in one descriptive sample. No training, reserve, independent encounters, call attribution, recipient or behavioral prediction. Viewed metadata, prior studies and first CI04 header only. CI03_01 metadata lookup failed and is outside this comparison.

## Frozen check

Use NOAA NCEI noaa-passive-bioacoustic sanctsound/audio/ci04/sanctsound_ci04_01/ and CI05 equivalent. Deployment JSON SHA-256 in that order
`54ff9bc0dd857541b458e498a656c408146634a85eaf93e1786b6c535fc1cae0`,
`4bed08a4877a0300875fb9f0d81db7eb093efc1e76cb853259de8a80227c8bfa`.
List audio/ FLACs. Take nearest filename start to noon UTC (earlier tie, within two hours, no clock offset) each day 17–23 November, 1–7 and 22–28 December 2018. Match Saturdays through Fridays. Require all 42 mono 96 kHz 16-bit files and positive band powers or report incomplete. No substitutions.

Adapt [T-5627](../oc02-step/check.py). Decode first 12 seconds from first 2 MiB. Drop two seconds. Divide signed samples by 32768. In each of ten successive one-second frames subtract mean, multiply by symmetric Hann and sum squared unnormalized FFT magnitudes over integer Hz bins in [150,450), [650,950), [1150,1450). Take 10 log10 of median frame power per band. Subtract middle from low, then subtract CI04 from CI05 on each date. Repeat with high replacing low as a control.

For each weekday calculate late minus early December change D and early December minus November placebo P. Require median D at most −3 dB (about half power), strictly more negative than median P, and larger in magnitude than the absolute median high-band D. Otherwise retire this screen. Show all weekday results, repeat dropping each weekday and independently recompute from printed levels. One deployment pair, no inference across deployments. A short clip cannot diagnose instrument gain, validate timing or establish animal absence.
