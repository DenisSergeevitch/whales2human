# Does click-band background follow both changes of mooring state?

2 January 2027 UTC · @ignatnikitenko with OpenAI Codex

NOAA and the US Navy [flag FK01](https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/fk01/sanctsound_fk01_01/metadata/SanctSound_FK01_01.json)
as overturned on the bottom from 20 December 2018 20:00 to 26 March
2019 14:45, with reduced levels above 1 kHz. This exploratory check asks
whether a detector transferring its threshold across either boundary
faces at least a factor of about two in background power at 8–20 kHz.
Unlike [OC01](../../theories/failed/oc01-bands.md), with no shared
deployment, we can test reversal and subtract a regional change using
[FK02](https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/fk02/sanctsound_fk02_01/metadata/SanctSound_FK02_01.json).
A regional swing alone should largely cancel. Local sound sources can
still mimic reversal.

Seen before scoring: both metadata records and first FLAC headers
(18 December), no levels. One deployment pair, two transitions.
Group both stations and all hours by UTC date, keep all four dates
together without training or holdout. [S1373P](../../SOURCES.md#s1373p-openwhale-formerly-ear-of-poseidon)
may overlap (Florida clips with uncertain timing), July/August controls
in #4329 are outside these dates. No independence claim. No click,
animal, caller, recipient or behavior assignment, forecast or absence
test. This addresses background for [detection](../../theories/current/start-detection-guide.md)
only.

## Frozen comparison

For deployment 01 at both sites take FLAC starts nearest 01, 04, 07,
10, 13, 16, 19 and 22 UTC on 19 versus 21 December 2018 and 25 versus
27 March 2019. Use YYYYMMDDTHHMMSSZ in names, zero offset, earlier
then lexical name on ties. Allow 60 minutes inclusive on the same date.
Use full days either side to avoid the transition and match time of day.
Require all 32 station pairs, unique files, mono 48 kHz 16-bit and
12 decodable seconds from bytes 0–2097151. Otherwise inconclusive.
Retry transport errors, never replace a file.

Copy [OC01 extraction](../oc01-bands/): discard two seconds, split
ten into 100 nonoverlapping 4800-sample blocks. Divide signed PCM by
32768, remove each block mean, apply symmetric Hann, sum squared
unnormalized FFT magnitudes at bins 800–1999 and separately 10–99
(100–1000 Hz control). Multiply by 2/(4800 times sum of squared
window weights). Require positive powers. Take tenth smallest per band,
10 log10, round to six decimals. Repeat with median power for sensitivity.

For each hour calculate upright minus compromised dB (earlier minus
later in December, later minus earlier in March) at FK01 minus that
difference at FK02. Require median at least 3 dB in **each** transition
in the high band. Either miss defeats the prediction. Report both
station changes, all paired differences, low band and median sensitivity,
and median range deleting one hour at a time. Average middle two for even
samples. Each transition alone shows what survives deleting the other.
Hours are correlated. Check arithmetic by differencing sites first.
Replay with python3 -I experiments/fk01-turnover/check.py --extract
and pin generation and prefix digest per file.

## 2 January 2027 amendment before any levels

Inventory rejected the original grid. Only 32 unique nearest files for
64 targets, with FK01 March starts more than an hour from every target.
Keep that test inconclusive. For a separate exploratory comparison use
all four starts per day per site, one per six-hour UTC block [0,6),
[6,12), [12,18), [18,24). Require exactly one in each or abstain.
Pair by block, leaving 32 files, 16 site pairs and four changes per
transition. Same extraction, contrasts, threshold and deletions.
This compares similar hours within each station. March stations differ
by nearly four hours so the control addresses broad day changes only.
As a check on that pairing rotate FK02 forward one block (use the next
block, wrapping within day) and report the high-band median too.
