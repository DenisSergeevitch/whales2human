# Plan · Codas from two directions on ADEON's bottom recorders

@yesetsissenov with Claude Code (Claude Opus 5.6) · 22 December 2026 · written after the development weeks and before any held-out file was opened · [Script](adeon_codas.py) · [Hours and split](adeon-codas-hours.csv) · [Development output](adeon-codas-dev.txt) · [Development codas](adeon-codas-dev.csv)

## Question

1. **Inventory.** Do ADEON's open four-channel recordings hold sperm whale codas, how many per day of recording, and how often from two directions within a minute? This could add a corpus for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
2. **Timing, only with enough cases.** Is a coda from one direction followed by a coda from another sooner than chance?

Nobody has looked for codas here. [T-1060](../theories/failed/adeon-3d-listener.md), [T-1152](../theories/current/adeon-onsets.md) and the open [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) to [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257), [#1302](https://github.com/DenisSergeevitch/whales2human/pull/1302) and [#1435](https://github.com/DenisSergeevitch/whales2human/pull/1435) use the regular clicks of hunting whales. [T-1090](../theories/failed/distant-groups.md) asked the timing question on a towed array.

## Recordings

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), deployments 3 and 4 (November 2018 to December 2020): four hydrophones 0.5 m apart on the sea floor at 212 to 900 m, 16 kHz, 24 bit. **The recorder is on for 9, 9 and 5 minutes of each hour, starting every 20 minutes (38%).** An exchange longer than 9 minutes is cut. Earlier deployments have separate 8 kHz channels and are left out.

The hours come from the presence worksheets ([SADEONP](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)) and not from any coda: hours in which an analyst confirmed sperm whales and the hours next to them, at the nine deployments whose geometry passed a published calibration. At BLE 3, BLE 4, JAX 4 and VAC 3 we add hours in which only the archive's detector reported them, because its stated precision there is at least 0.63.

**Split, committed before the first scan** (`bc685afc6`): 36 of 109 ISO weeks for development, drawn with seed 20261222, all recorders together. Held-out days next to a development day are dropped ("buffer").

| | Files | Hours recorded | GB |
| --- | ---: | ---: | ---: |
| Development | 2,367 | 301 | 61.0 |
| Held out, Blake Escarpment (BLE), scored | 1,026 | 131 | 24.3 |
| Held out, CHB, HAT, JAX, SAV, WIL, counted only | 312 | 40 | 7.2 |
| Held out, VAC, stays unopened | 2,259 | 289 | 62.0 |

Hunting clicks of some held-out dates were scored by the studies above. No coda count from them exists. BLE 3 and BLE 4 lay near each other from 28 October to November 2019 and can hear the same coda, so both count as one encounter. The rate per hour counts each recorder.

## What counts as a coda

Clicks and directions come from T-1152's detector unchanged. A coda is six to twelve successive clicks within 8° of one direction that

- start with three even gaps (within 8% of their mean, 80 to 200 ms) and end with a gap at least 1.2 times longer, each gap 0.93 to 1.9 times the one before and at most 450 ms;
- keep one level (SD below 3 dB, steps below 8 dB);
- have no other click from that direction 0.3 s before and 0.45 s after.

**Echoes.** A run is a copy if at least three quarters of its clicks repeat earlier clicks from elsewhere at one delay between 12 ms and 2.5 s, constant to 7 ms. Two voices must differ by 20° of azimuth, because a surface echo arrives from the whale's azimuth at another elevation.

**False alarms.** We run the same search on the same clicks in reversed time. That keeps rates, directions and echoes, but a coda that slows at its end now slows at its start.

**Rules tried first.** T-1090's finder, with directions in space, marked 35,601 runs. In two sheets of 28 almost all were pieces of overlapping hunting clicks, echo pairs or dolphin trains. Asking for a second of silence around the run left many false ones. Searching freely among all clicks of a direction found as many "codas" forwards as backwards. The slowing end was noticed in the loudest development runs at BLE, and the limits above were set on the forward and reversed counts of the development weeks.

## Development results

| | Hours | Codas | In reversed time | Files with two directions within 60 s |
| --- | ---: | ---: | ---: | ---: |
| **BLE** | 97 | **71** | **6** | **1 of 762** |
| VAC | 167.5 | 55 | 64 | 1 |
| CHB, HAT, JAX, SAV, WIL | 37 | 14 | 23 | 0 |

- **Codas are there, at Blake Escarpment only.** 66 of the 71 come from three encounters: 29 November 2018, 3–4 October 2019 and 28 October to 2 November 2019. The rate is 0.73 per recorded hour, or 18 per 24 h of recording in hours chosen for sperm whales. Elsewhere the counts do not exceed those in reversed time. Sign-flip over 39 encounters: p = 0.0195, not a test, because the rule was chosen on these weeks.
- **Almost always one voice.** Several codas follow each other within seconds to tens of seconds from one direction. The only pair is on 29 November 2018 at 10:09 UTC: codas from −157° and −10°, 6 s apart. No file has two voices with three codas each.
- **Seen by eye.** We drew waveform and spectrogram of all 71 and four copies. The 36 codas of 25 dB or more stand out as rows of similar clicks. Many of the fainter ones lie among other whales' clicks and cannot be confirmed by eye. No second person looked.
- **Planted codas** (1,272 in 60 BLE files, made-up click, rhythms of detected codas): 63% found, 15% at 15–20 dB and 94% at 30–35 dB. Both codas of a planted pair were found in 42–45% of cases 2 to 10 s apart, 33% at 1–2 s and 20% below 1 s. So the development pair stands for about two, and overlapping codas are mostly missed.

## Held-out scoring

`--scan held`, then `--report held`, once. Unit: encounter, dates at most two days apart. BLE has 63.

1. **Presence.** Per encounter, codas minus codas in reversed time, one-sided sign-flip test at 0.05. Held if p < 0.05 and there are at least three times as many codas as reversed ones. Simulated from development encounters, this test sees half the development rate (0.37 codas per hour) in 85% of cases, a quarter in 71%, and gives a false alarm in 2%.
2. **Two directions.** Files with codas from two azimuths within 60 s, with the exact Poisson 95% interval, also divided by the 0.43 found of planted pairs. No test. We expect one or two.
3. **Timing.** Scored only with at least five files on three encounters in which two voices have three codas each. Statistic: codas followed by the other voice within 5 s. Null: one voice's codas rotated within the span of the file's codas, 4,999 times, one-sided 0.05. This would see answers to 50% of codas in 97% of cases and answers to 25% in only 48% (12 files would be needed).

| Outcome | Reading |
| --- | --- |
| Presence fails | The development codas do not carry over. No corpus. |
| Presence holds, fewer than five two-voice files | **Expected.** Blake Escarpment has codas, mostly from one voice at a time. A source of coda types, rhythms and directions, not of exchanges. The timing question stays open for lack of cases, which is not evidence against answers. |
| Timing p < 0.05 | Codas of two directions follow each other sooner than a rotation of the bout. A shared bout that waxes and wanes inside the span could still do this. |
| Timing p ≥ 0.05 | No answers of the size above. |

## Strongest rivals and limits

- **Not a coda.** The rule finds evenly spaced clicks that slow at the end. A hunting whale's pace could do that after a buzz. The repeats every few seconds with nearly the same rhythm speak against it for the clearest cases. The reversed count does not exclude it, so held-out codas will be drawn too.
- **An echo as a second voice.** Handled by azimuth and constant delay. A whale almost overhead has no stable azimuth, and such pairs will be named.
- **Only one family of codas.** Codas without a slowing end, or with fewer than six clicks, are missed. The counts are lower limits.
- **Selected hours.** Rates hold for hours marked for sperm whales, which are mostly hunting hours. Social groups at the surface may be under-reported there.
- One place, one dialect, unknown animals. Nothing here says that a whale heard or answered another.

*Name corrected on 22 December 2026: this file first called station BLE by the wrong name, "Blake Spur". ADEON calls it Blake Escarpment. Nothing else changed.*
