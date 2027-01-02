# Does the OC03 warning pick out unusually stable high frequencies?

2 January 2027 UTC · @ignatnikitenko with OpenAI Codex · source audit for
[start detection](../../theories/current/start-detection-guide.md).
[NOAA and US Navy SanctSound](https://doi.org/10.25921/saca-sp25),
OC03 deployment 02, metadata SHA-256
`4dc2c459c1e3e0cbfe718e4f5c464d1f195fd68f951a512a4f38f412609ccbee`,
warns of possible high frequency noise floor limitation in the first
week of November. Only metadata, first name and 42 header bytes seen.
No OC03 rule located in known faults. [OC01](../../theories/failed/oc01-bands.md)
tested a level correction and [OC02](../../theories/failed/oc02-step.md)
a spectral step on earlier dates. Here test a consequence of a steady
floor for transferring a detector threshold between hours.

Use all six complete calendar days November 2–7 2019 and pair each
with +7 and +14 days. Group by UTC filename date without clock correction.
For 03, 09, 15 and 21 UTC choose the nearest FLAC start on that date
within three hours inclusive, earlier on ties, from NOAA GCS
noaa-passive-bioacoustic/sanctsound/audio/oc03/sanctsound_oc03_02/audio/.
Read the final 12 digits as YYMMDDhhmmss. Require four distinct starts
per day and all 72 prefixes, otherwise report coverage and abstain.
One deployment, no fitting or independent holdout. Treat possible
[S1373P](../../SOURCES.md#s1373p-openwhale-formerly-ear-of-poseidon)
excerpts as shared. No source, whale, echo or listener assignment.
This tests a recording warning only and passes no progress check.

Use [OC02 preprocessing](../oc02-step/check.py) on mono 48 kHz 16-bit
samples from the first 2 MiB. Divide by 32768. In seconds [2,12)
demean each nonoverlapping 4800 samples, multiply by symmetric Hann,
sum squared unnormalized FFT magnitudes over [16,20) kHz and separately
[4,8) kHz. For each band take 10 log10 of median frame power,
round to six decimals. Abstain on invalid or nonpositive medians.

Take max minus min across four starts per band per day. Predict that
the high band range shrinks by at least 3 dB (roughly a factor two
in power ratio) relative to **each** later week and shrinks strictly
more than the low band in both comparisons. Use later minus first
in dB. Require five of six weekday triples, otherwise reject this screen.
Report all differences and leave one triple out. Check sensitivity
to single extreme starts by replacing range with middle two spacing,
same criteria. Quiet conditions or a changing sound field could also
compress the range. Failure cannot rule out electronic noise.
