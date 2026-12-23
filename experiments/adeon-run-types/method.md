# Method for the coda types, fixed 22 December 2026 before any run was compared with any coda type
Post hoc for #1524 (its held-out score is known). Seen before writing: #1524's page, plan, code, about six rows of its run tables; names and counts of coda types. Not seen: any distance.

**Data.** Our list of dates reserved by our own plans stops 78 of 170 Blake Escarpment dates, held out by #1545 (April 2019 among them), and for all VAC and 7 SAV dates. So: click tables are opened only on dates the check clears ([files](files.txt)). For all other dates only the run rows already published in #1524 ([development](../adeon-codas-dev.csv), [held out](../adeon-codas-held.csv): file, second, gaps) are used. Reversed-time finds of blocked dates have no published rhythm and stay missing.
**Runs.** Copies (echo_s filled) left out. Encounter: dates at most 2 days apart at one site.
**Reference types.** S01 DominicaCodas, CodaType, 6 to 10 clicks, NOISE left out, at least 10 codas; type = mean of gaps/duration. S01 stops at 10 clicks. No open table for the western North Atlantic itself.
**Distance.** RMS over gaps of (run − type), both as gaps/duration × number of gaps, so 0.1 = gaps off by 10% of the mean gap. Nearest type of the same click count.
**Position.** Share of planted rhythms with the same click count whose distance is as small or smaller (ties half). 0.5 = as near as a planted rhythm. Reported against two nulls, each 300 accepted rhythms per click count:
- *free*: first gap 80–200 ms, gaps 2–3 within ±12% of it, then each gap = last × a factor drawn log-uniformly from [0.93, R], R uniform 1–1.9 per rhythm;
- *smooth*: constant pace with 3% jitter, from a random gap (4th to last) growing by a constant factor 1.02–1.9. This is what a whale slowing smoothly would make, and is the harder control.
Rhythms go into real click tables of cleared Blake Escarpment development files (random time and direction, 1 dB jitter) and count only when #1524's unchanged codas() returns them; the returned gaps are used. Clicks, not sound, are planted: click detection does not depend on rhythm above 25 ms.
**Can it tell?** Before the runs: real Caribbean codas (S28V 2019–20 and 1981–95, dates not in S01) through the same finder, by date, get the same position. If their mean is not clearly below 0.5, the comparison cannot support anything.
**Groups.** BLE held out scored; the same without April 2019; BLE shared; BLE development; reversed-time finds on cleared dates; forward runs at the other sites (no excess there, so mostly false).
**Unit and test.** Mean position per encounter, mean over encounters, exact one-sided sign flip of (0.5 − position). Forward against false finds: permutation of whole encounters (site × encounter × direction).
**Reading.** Adds support only if BLE held out is below 0.5 with p < .05 against *both* nulls, nearer than the false finds, and points the same way without April 2019. If only *free* is passed: the runs slow smoothly, which hunting clicks could do. Otherwise adds nothing. No outcome proves codas, and none refutes them.
**Secondary, described only.** Nearest individual coda distance (5th nearest, S28V, 6–11 clicks); distance on unnormalised gaps (log); same against Pacific types (S02); clicks; duration, and whether it lies in the 5–95% range of the nearest type; runs with another direction (≥20° azimuth) within 60 s, count only.

*File names and the wording of the date check were adapted for this repository. The rules are unchanged.*

*Name corrected on 22 December 2026: this file first called station BLE by the wrong name, "Blake Spur". ADEON calls it Blake Escarpment. Nothing else changed.*
