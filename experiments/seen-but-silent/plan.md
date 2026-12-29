# Seen but silent: plan

**27 December 2026, written after a pilot of 40 days and before any clip of the other days was looked at.** Owner @crimeacs. Claude Code wrote the plan and the programs.

**Question.** Many tests, ours too, take a silent hydrophone for "no whale here". When people see a humpback beside a running recorder and the published table says "not heard", was the whale quiet, or did the table miss its calls?

**Why here.** The project is about sperm whales and this is about humpbacks, because thousands of people report humpbacks next to open recorders, and nobody does that for sperm whales. The step we test is the same one: from "no detection" to "no animal" or "no call".

**Closest result.** [Ryan et al. 2025](https://doi.org/10.1371/journal.pone.0318624) show that humpbacks off Monterey sing in autumn and winter while people see most of them in summer. We ask about the same day and the same place, and go back to the sound. No encounters are shared with the sperm whale tests here.

## Already seen (exploratory)

- Recorders: the SanctSound stations MB01 and MB02 off Monterey, 2018 to 2021 (NOAA and U.S. Navy). Table of heard and not heard: their product "humpbackwhale, 1 day". Their method: an analyst scans long-term pictures of the sound (5 s by 1 Hz) hour by hour for song and other calls, and confirms by ear.
- Sightings: GBIF and OBIS, humpback, within 20 km of the recorder on the same date. Records with basis "machine observation" are left out: they contain the recorders' own detections.
- A humpback was seen on 542 station-days from May to August and heard on 26% of them (95% range 17 to 37), against 91% of 423 from October to January. This count came after a planned test on the same table had failed (days with a sighting were not heard more often than neighbouring days without one).
- 399 station-days of May to August at MB01 and MB02 are "seen, not heard".
- Pilot: 20 of the 399, and 20 days "seen and heard" (drawn with seed 0). Clear humpback calls by eye, labels hidden, on 5 and on 13 of them. The pilot days are not in the score.

## Test

**Days.** The other 379 silent days, 121 "seen and heard" days of the same months, and as control 60 station-days of July and August at Gray's Reef (GR01 to 03) and the Florida Keys (FK01 to 03), ten each, seed 0. Same programme and same kind of recorder; humpbacks are away in summer.

**Sound.** 48 pieces of about 30 s a day, centred on (k + ½)/48 of the UTC day, 1.7% of the sound. Read from inside the FLAC files by byte range, so 16 GB instead of about 650. Nothing is kept but clips that score high.

**Detector.** The humpback part of [Ear of Poseidon](https://github.com/crimeacs/phasehunter-coda-live), release of 21 December 2026, own cutoffs, nothing tuned (*added 28 December 2026: [the files](https://github.com/crimeacs/phasehunter-coda-live/tree/8f608da6e1b2b954d57594f57a730931d95c633c/detector), hashes in [detector.sha256](detector.sha256)*). It also fires on boat tones, so it only chooses what to look at.

**Reading.** The two best clips of each day by the detector's score, if at least 0.90 or if its live rule flags them. All three groups are shuffled into the same sheets of spectrograms (0 to 1,500 Hz) without name, date or group. Two readers, fresh language model agents that do not know the design, vote yes, unsure or no. **"Call found" means that both say yes to the same clip.** No person listens; that is a limit.

**Marks.** 95% ranges by drawing whole calendar weeks (control: station-days).

1. The lower end of the share of silent days with a call found is at least 10%.
2. The lower end of (that share − share in the control) is above 5 points.
3. The lower end of the share, only on silent days whose day before and day after are also "not heard" in the table, is at least 10%. This guards against a call that belongs to the next date in another time zone.

All three: **the table misses calls that are in the sound.** Upper end of 1 below 5%: **the table is right and the whales were quiet.** Anything else: undecided. One run, no second cutoff.

**Estimate without a mark.** Share of silent days with calls in truth ≈ share found on silent days ÷ share found on heard days. It assumes calls are as frequent on both kinds of day, which flatters the silent days if they are rarer there: then the truth is higher.

**Can it fail?** Simulated: with 5% or 10% of silent days calling it never passes, with 20% it passes 89 times in 100, with 25% 98 times. With a poor reader (15% yes in the control) it passes 16 times in 100.

**What it cannot show.** Not that the seen animal is the caller. Not how many whales are present. A humpback seen within 20 km can be out of earshot, so "not found" is not "quiet whale".

## Second reading: the sea lion hole

*Written on our computer on 27 December 2026 after the score of the first reading and before the second one; put here with the result.* All three marks above had passed. Then we saw a hole: no California sea lions live at the control stations, and their barks under water are trains of short repeated notes in the same band, most in the breeding season, June and July. That is when our finds peak.

Every clip with two yes votes goes, shuffled again, to two more fresh readers, 0 to 2,000 Hz, one class each. **H**: holds something a barking sea lion does not make, notes of 0.7 s or longer with a smooth pitch course, or a phrase of at least two clearly different kinds of note. **T**: only trains of short like notes (under 0.6 s), bark or whale, cannot tell. **N**: neither. A day counts when both say H on the same clip. The same three marks apply. If mark 1 fails, the verdict is undecided whatever the first reading says. This can only lower the count.

One rule came after the votes: both readers named two clips where H rested only on a sweep below 100 Hz, a blue whale. They count as T.

## Third part: known sea lions

*Written on 28 December 2026 before any sound of CI02 was read; put here with the result.* SanctSound publishes "pinnipeds" for station CI02 (Channel Islands): stretches with start and end, logged by analysts of Scripps, sea lions and seals together.

- **Pinniped:** 240 pieces of 30 s inside stretches of 5 min or longer, on days without humpback in the table, at most 6 a day. **Quiet:** 240 pieces of CI02, same months, no humpback, 6 h or more from any stretch. **Humpback:** 240 pieces of November to February days the table calls heard, half CI02, half MB01 and MB02. Seed 0.
- **Detector mark:** the live rule fires at least 3 times as often on pinniped as on quiet, and the difference has a lower end above 0 (days drawn).
- **Reader mark:** clips with score 0.90 or more. Half the days serve as labelled examples. The other half is mixed blind with all clips of silent days that had two yes votes and 40 clear humpback clips of heard days. Two fresh readers say S (sea lion or seal), W (humpback) or "?". Valid only if both get 85% of the held-out pinniped and 85% of the held-out humpback clips right, "?" counting as wrong. "The trains are sea lions" passes if both say S on at least 80% of the 71 train days, lower end at least 65%.
- **Numbers mark:** a tree classifier on the detector's own spectral numbers, days left out, counts only from 85% balanced accuracy.
