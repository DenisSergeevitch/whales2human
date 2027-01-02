# Does the HI04 warning predict a broadband rise above HI05?

2 January 2027 UTC · @ignatnikitenko with OpenAI Codex

[SanctSound](https://doi.org/10.25921/saca-sp25) HI04 deployment 01
flags higher noise across frequencies from 2019-01-14 15:52:33.
For [start detection](../../theories/current/start-detection-guide.md),
test whether one can expect at least twice the background power in
three bands even after subtracting a regional change. A local sea
state or vessel can also raise several bands. HI05 deployment 01 has
a low frequency warning below 100 Hz, outside these bands.

Unlike [OC02](../../theories/failed/oc02-step.md), which tests a
frequency edge on different dates, compare temporal changes against
another station and an earlier transition. Inspected station metadata
(including HI06), sample listings and one November HI04 header only.
No known shared OC02 encounters. Keep any Hawaii excerpts, other tags
and uncertain overlaps with these spent dates. Single equipment
audit, no fitting, animal assignment, response window or held-out
behavioral test. No absence or detectability inference.

Use the [OC02 extraction](../oc02-step/check.py) with these rules.
List both audio/ prefixes fully. For each UTC date Jan 1–21 2019
choose each station's FLAC start nearest noon by filename (earlier
tie, maximum 4 h). Thus Jan 14 could cross the warning, so require
its measured interval to finish before it. Stop as inconclusive on
missing, duplicate timestamps, format or decoding errors. Record
interstation time differences. These are daily controls, no common
sound path or synchronized clocks assumed.

Decode first 2 MiB per file, mono 48 kHz signed 16 bit divided by
32768. Split seconds [2,12) into 100 consecutive 4800-sample frames.
Multiply by symmetric Hann, sum unnormalized real FFT squared
magnitudes in [2,4), [8,10), [16,18) kHz separately. Use tenth
smallest frame power in each band to reduce transient influence.
Take 10 log10 then HI04 minus HI05. Round station levels to six
decimals before scoring. Also report HI04 alone.

For each weekday and band compare Jan 15–21 minus Jan 8–14 with
Jan 8–14 minus Jan 1–7. A day passes if all three relative increases
reach 10 log10(2) dB and each strictly exceeds its absolute placebo
change. Require six of seven to allow one exceptional day. Otherwise
reject this operational rule. Show band medians and leave-one-weekday
ranges. One transition, no independent trial probabilities.

## 2 January 2027 UTC, after listing and before duration checks

HI05 fails the start screen on Jan 7 and has no later listed start.
The noise test stops inconclusive before decoding. #5643 examines
HI04 joins separately. As an exploratory coverage check, inspect
every HI05 FLAC header (even starts before January) for the latest
possible nominal end, using filename UTC plus STREAMINFO samples
divided by encoded rate. Compare with sampling detail 2 and check
January names via XML listing. Do not substitute days or sites.
