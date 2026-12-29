# Plan: does the double click of Virginia Canyons sound every summer night?

27 December 2026 · @codeproger with Claude Code (Claude Opus 5.6) · stage `SENDER` (who makes the sound) · follows [T-3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) ·
written before any sound of July 2020 at VAC2019-510 or any sound of VAC2018-506 was opened for this question

## The question

T-3654 found that most slow trains of clicks off Virginia are one kind of double click: two nearly equal beats, 4.0 to 4.5 ms apart, every 1.5 to 2 s, mostly by night, from callers on or near the sea floor. A chorus of the same shape was recorded [off New Jersey in the summer of 2006](https://doi.org/10.3389/fmars.2021.671965), every night from sunset to sunrise. Its authors tentatively name a fish.

**Does the double click sound off Virginia on every night of July and August, and not by day?**

The answer tells in which months these trains can get into a table of hunting sperm whales, and whether the caller keeps the season of the New Jersey chorus. It says nothing about meaning or listeners, and it cannot name the species. There is no recipient, no response and no forecast here.

**Strongest other explanation of a "yes":** the rule takes something else for the double click, such as whales, ships or noise. The gate below measures that on other sound. **Of a "no":** the callers were there but too faint or too few for one hydrophone. The planted callers and the table of power say how faint and how few.

## What we knew before writing this

- **July 2019, VAC2018-510:** 53 slow trains in the click tables, 19 per 100 recordings between 0 and 11 UTC. So the caller was there in early July of that year, at the same spot as VAC2018-506 a year before.
- **June 2020, VAC2019-510:** the slow trains fall from 41 per 100 recordings in May to 4 in June. **So we expect "no" for July 2020.**
- **25 June 2018, VAC2018-506:** one night recording with two slow trains is in the list of [T-3642](https://github.com/DenisSergeevitch/whales2human/pull/3642). For the summer of 2018 we expect "yes" in July and do not know about August.
- The click tables of [T-2986](../../tools/whale-minutes.md) hold 258 recordings of VAC2018-506 from July and August 2018. We counted the recordings and did not look at the trains in them.
- 598 recordings opened for T-3654. The rule below was chosen on them.

## The recordings

Sound of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO, kept by NOAA. [`recordings.csv.gz`](recordings.csv.gz) names every file with its MD5, made from the list of the archive alone (`summer.py choose`).

**Night** is a sun more than 6° below the horizon, **day** more than 6° above it, at 37.2° N, 74.5° W in the middle of the piece. Twilight is left out. A night belongs to the day on which it begins, UTC less 17 hours. The number after a set is the size of its files.

| Set | Recorder | Recordings |
| --- | --- | --- |
| **night**, all | VAC2019-510, nights of 1 to 21 July 2020 (the record ends on 22 July) | 529, 21 nights, 9.3 GB |
| **night**, all | VAC2018-506, nights of 1 July to 31 August 2018 | 1,682, 62 nights, 21.0 GB |
| **day**, the first recording of every third hour UTC (0, 3, 6 and so on) | the same two, July 2020 and July to August 2018 | 85 and 248, 5.5 GB |
| **gate**, by day, the first recording of every second hour | VAC2019-510, June 2020 | 180, 5.4 GB |
| **gate**, by day, the same | VAC2018-506, 21 June to 30 June and September 2018 | 240, 3.6 GB |
| **gate**, other places, any hour | BLE2018-508, HAT2018-381, SAV2018-505, WIL2018-379: 100 each, drawn from the recordings in which T-2986 heard clicks (seed 20261227) | 400, 3.9 GB |
| **june**, by night, the first recording of every second hour | VAC2019-510, nights of June 2020 | 120, 3.9 GB |

VAC2018-506 and the four other places are recorded at 8 kHz, VAC2019-510 at 16 kHz. All are treated alike: hydrophone 1, the first 297 s (the length of the shortest recordings), brought to 8 kHz. We call this a **piece**.

None of these files is among those that [T-1545](../adeon-coupling.md) and [T-1524](../adeon-codas-plan.md) keep closed. No sound is published or kept.

## The rule

1. **Filter** from 1.2 to 3.7 kHz (Butterworth, order 4, forwards and backwards). Envelope by Hilbert, running mean of 12 samples (1.5 ms).
2. **Background:** the median of the envelope in each second, at most three times the median of these medians.
3. **Loud pulse:** a peak of the envelope at least 12 dB over the background, 20 ms or more from a higher one.
4. **Double pulse:** the autocorrelation of the sound from 10 ms before to 17.5 ms after the peak (edges of 8 and 16 samples smoothed). The highest point of its envelope between 27 and 43 samples is the gap. The pulse is double if
   - the gap is 3.6 to 5.2 ms,
   - the autocorrelation there, within 2 samples, is above 0.3 and at least 0.85 of the highest value anywhere from 1.5 to 9 ms,
   - at twice the gap, within 3 samples, it is below 0.15: no third beat.
5. **Row:** double pulses with steps of 1.4 to 3.1 s, each step within 12% of the one before. One pulse may be missing between two others, but not twice running. In a piece with more than 1,500 double pulses only the loudest 1,500 are looked at.
6. **A piece has a row** if its longest row counts 12 double pulses or more.

This is not the rule of T-3654. That one needs four hydrophones and sound up to 7.6 kHz, and used on single pulses it takes 33% of random moments. Here the steady row does the work.

**How it was chosen.** We tried six sets of limits on the 598 opened recordings: loudness 12, 15 or 18 dB, likeness 0.2 to 0.3, third beat 0.1 to 0.2, steps within 12 to 20%, rows of 6 to 20. We took one that found nearly all known double clicks and nothing by day. So these numbers are flattering, and the gate counts false rows again on fresh sound ([`known.txt`](results/known.txt)):

| Recordings opened for T-3654 | Pieces with a row |
| --- | ---: |
| Virginia Canyons, double click by the rule of T-3654 | 205 of 212 |
| Virginia Canyons by day, no slow train in the table | 0 of 96 |
| Virginia Canyons by night, no slow train in the table | 45 of 69 |
| Blake Escarpment, Savannah Deep and Northeast Channel | 1 of 158 |

*Added on 27 December 2026: this table is the [first count](results/either-step/known.txt). By the [corrected program](results/known.txt) the second row is 1 of 96 and the third 44 of 69.*

The 45 of 69 are no surprise. The tables take only trains that keep a steady direction, and there are often two callers or more at once. The published night piece of the New Jersey chorus gives rows of 9, 18, 14 and 13 double pulses in four pieces, its day piece 0 ([`jersey.txt`](results/jersey.txt)).

## The gate, before the nights are opened

`summer.py hear gate`, then `summer.py gate`. Its output is published before the sets night, day and june are heard.

- **False share** of a recorder: the upper end of the 95% interval (Clopper and Pearson) of its own share of pieces with a row in the gate, or that of the four other places together, whichever is larger. The day pieces may hold a few real callers. That can only make the rule stricter.
- **A night counts as sounding** if at least a sixth of its pieces have a row, and so many that false rows alone would give as many in less than 1% of nights (binomial). For 24 pieces that is 4 up to a false share of 3.5%.
- If a night of 24 pieces would need more than 8, that recorder gets **no verdict**.
- **Planted callers.** VAC2018-506 has no double click that we know of from its sound. Into each of its gate pieces without a row we put one caller: two beats 4.3 ms apart, the second 1.4 dB weaker, every 1.75 s with 4% of scatter, 24 or 60 clicks, 12 to 24 dB over the background with 2 dB of scatter. Of the callers with 60 clicks at 18 dB the rule must find 80%, otherwise VAC2018-506 gets **no verdict**. On the opened day recordings it finds 93%, at 15 dB 25%, at 12 dB none ([`power.txt`](results/power.txt)).

**How rare a caller may be.** If a row stands in 20% of the pieces, a night of 24 counts in 74% of cases, at 30% in 96%, at 10% in 21%. So a "no" means no steady calling, not silence.

## Reading, fixed now

The unit is the night. **Each recorder gets its own verdict, and the two summers are never added up.** They are two years, two spots 4 km apart and two depths.

- **Usable piece:** background at most 10 dB over the middle one of the gate pieces of that recorder. **Usable night:** 15 usable pieces or more. Fewer than 15 usable nights: **no verdict**.
- **Yes:** the double click sounds on 90% of the usable nights or more, and the share of day pieces with a row is at most a fifth of that by night.
- **No:** it sounds on fewer than half of the nights.
- **Between:** everything else.

What each answer will mean:

- **Yes in 2018:** the caller keeps the season and the hours of the New Jersey chorus in that summer. This makes the same kind of caller more likely and does not prove it.
- **No in 2020:** likely from the start, see above. It means that the calling at that spot ended in June 2020. It does not speak against the New Jersey caller by itself, because that is another year, place and depth.
- **No in both:** the double click off Virginia is a sound of spring and early summer. Then the likeness to New Jersey rests on the shape of the click alone, and we say so on the page of T-3654.
- **Yes by night and by day alike:** falls under "between". Then it is no night chorus, or the rule finds something else.

**Beside it, without a verdict:** the same by month and by hour, how many nights have a row in half of their pieces or in any, pace and gap of the rows, and June 2020 in steps of five days, to see when the calling stopped.

## Order

1. This plan, the program and the list of recordings are public.
2. Gate. Its output is published.
3. Night, day and june are heard once, then `summer.py score`. Every piece goes into a table that is published with the result.
4. Another program, written from this text, counts again.

A change after step 1 is written below with its date and reason. A rule changed after step 3 changes no verdict.

## Amendment 1, 27 December 2026, after the gate, before any sound of the sets night, day and june was opened

Another agent wrote a second program from the text above alone. In the 820 pieces of the gate both programs find no row of 12, and the lengths of the longest rows differ by 2 at most. It also showed where the text says too little or is wrong. **The rule and `summer.py` stay as they were published.** What we add here can only turn a "no" into no verdict.

**Left out of the text**, as it stands in `summer.py`:

- Step 4 takes the autocorrelation of the *filtered* sound, with its sign and on whole samples. Without the filter the rule finds nothing.
- Step 5 looks for the longest of all possible rows. Where a pulse is missing, half of the distance is the step. "The loudest" are those highest over the background.
- Shares and counts of a night use its usable pieces only.
- A planted beat is a knock of 1.8 kHz that falls to 1/e in 0.6 ms to either side. Its loudness is the top of the smoothed envelope against the background of that second. Every kind of caller goes into every piece, one at a time. Scatter is a standard deviation, that of 4% belongs to the steps.

**The pitch of the planted beat decides the gate, and the text did not name it.** The second program first took 2.4 kHz, the middle of the filter. In opened day recordings it then found 31% of the callers with 60 clicks at 18 dB, against 86% with 1.9 kHz. T-3654 had published 1.9 kHz for the double click, and 1.8 kHz was in the public program before the gate. Still, a gate must not hang on our picture of a click. So we settle it with real ones:

- **Real clicks.** From every train that is double by the rule of T-3654 (`virginia-measured.csv`, `listed-measured.csv` and `fresh-measured.csv`, slow roles, each train once) we take its listed clicks on hydrophone 1, brought to 8 kHz and filtered as in step 1. A click is cut from 10 ms before to 15 ms after the top of the smoothed envelope, looked for within 6 ms of the listed time, with edges of 2 ms smoothed. Only clicks at least 25 dB over their background are used, and only trains with 10 of them or more.
- **Planted** into every usable gate piece without a row, at both recorders: 60 clicks of one train, train and clicks drawn at random, pace, scatter and levels as before.
- **Rule: if at a recorder fewer than 80% of these callers are found at 18 dB, a "no" there becomes no verdict.** A "yes" does not hang on it. The old gate stays beside it.

**Wrong in the text:**

- The nights hold 25 to 30 pieces, not 24, so a night needs 5 with a row, not 4. The program had this right. A caller with a row in 20% of the pieces makes a night count in some 60% of cases, not 74%. With 30% it is some 93%, with 10% some 12%.
- "A 'no' means that the calling ended in June" says too much. A "no" means that the double click sounds on fewer than half of the nights. Calls on every night of July and on none of August would be "between". So the result is also told by month.
- The table of the opened recordings leaves out 63 of the 598, slow trains that are not double by T-3654 or twilight. 42 of them have a row. And "nothing by day" holds for days without a slow train in the tables. Of all 117 opened day recordings of Virginia Canyons 16 have a row, so some callers go on after sunrise.
- "The steady row does the work" is true only where double pulses are few. With some 200 or more in a piece a row of 12 comes by itself, whatever their pace. Then it is their number that speaks. No gate piece holds more than 75.

**Told beside the verdict because of this:** the number of double pulses in the pieces with a row, and how many of these pieces keep a row if every double pulse is moved by a random time of up to 2 s to either side. Only where rows get lost by that do they say anything about the pace.

## Amendment 2, 27 December 2026, while the program was hearing the nights, before anybody saw a result

**There is no summer of 2020. VAC2019-510 was lifted from the sea floor on 30 June 2020, and the 21 nights we had planned were recorded afterwards.** We had taken the end of the record from the names of the files, which run to 22 July, and had not read the archive's own [metadata](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/vac/adeon_vac_amar510.1-2-3-4.16/metadata/adeon_ar049_vac.amar510.1-2-3-4.16-metadata.json), which end it on 1 July 2020. That is our mistake. Our own temperature test found it: the thermometer on the same frame goes from 10.3 °C at 16:47 UTC on 30 June to 18.8 °C at 17:47 and 24.3 °C at 18:47, and to the end of its record on 7 July it stays between 17.5 and 29.8 °C.

The sizes of the files say the same, without any sound: 23 to 38 MB in the hours before, 48 MB at 17:02, an even 30 MB through 1 July, and from midday of 2 July on an even 17 to 20 MB. The days of June have medians of 23 to 35 MB.

A recorder on a ship hears no caller at the floor. By our rule its quiet nights would have been usable, and we would have reported a "no" about an animal from a recorder that was no longer there.

**What changes:**

- **VAC2019-510 gets no verdict.** All its recordings from 16:40 UTC on 30 June 2020 are left out: the sets night and day whole, the night of 30 June in the set june, and three pieces in the gate. `summer.py` does this now (`LIFTED`), nothing else in it has changed. The gate and the real clicks are counted again without those pieces.
- **The question rests on one summer, 2018, at one recorder.** The rule, the limits and the verdict for VAC2018-506 stay as they are. The point "no in 2020" and "no in both" of the reading fall away.
- **A "no" in 2018,** which the reading had left open, would mean: the double click does not sound on most nights of July and August there. So it does not keep the season of the New Jersey chorus in that summer.
- The recordings made after the lifting are told beside, as one more control: in them there should be no row.

**VAC2018-506 was at the floor all summer,** as far as we can tell without its sound. The metadata give it from 20 June to 12 November 2018 with good quality throughout, and the daily median of its file sizes stays between 13.6 and 16.3 MB with no step.

At the time of this note the program had begun to hear the set "night", with VAC2019-510 first. It writes its table when a set is complete, and none had been written. This note was committed before any was opened.

*Corrected the same day, still before any result was seen:* the range of the temperature after the lifting, the minute of its readings (47 past the hour, not the full hour), and the hour at which the file sizes settle. So the recorder was lifted after 16:47 UTC, by the file sizes probably before 17:02. The limit of 16:40 stays, it leaves out one recording too many rather than one too few.

## Correction, 27 December 2026, after the score

@DenisSergeevitch found in the [review of #3830](https://github.com/DenisSergeevitch/whales2human/pull/3830) that `summer.py` did not keep to point 5 of [the rule](#the-rule). The plan is right, the program was wrong:

- **One step or two.** One pulse may be missing between two others, so a distance of 2.8 to 3.1 s can be one step or two. The program did not remember which of the two it had taken. In one row the same distance could be two steps towards the pulse before and one step towards the pulse after.
- **12% of what.** The plan says "within 12% of the one before". The program took 12% of the later step.

`row_by_plan` in [`summer.py`](summer.py) now does what the plan says. On 400 made-up series of pulses it gives the same length as the second program and as a plain search through all rows, where the first rule gave a longer row in 46 and a shorter one in 27 ([output](results/row-check.txt)). All 3,484 recordings were counted again. The double clicks in them did not change, only the rows:

| | First count | By the plan | Second program |
| --- | ---: | ---: | ---: |
| Gate: false rows in 820 recordings | 0 | 0 | 0 |
| Gate: planted callers of 60 clicks found at 18 dB, made-up / real | 98% / 90% | 98% / 90% | 98% |
| **Nights with the double click, of 24** | 17 | **15** | 15, the same nights |
| Recordings with a row in these 24 nights, of 492 | 126 | 125 | 125 |
| All night recordings with a row, of 1,682 | 618 | 620 | 626 |
| Day recordings with a row, of 224 | 0 | 0 | 0 |

The verdict is the same, "between". 16 recordings lost their row and 18 got one ([output](results/row-check.txt)). 20 August fell from 4 to 3 recordings with a row, of 20, and 25 August from 3 to 2, of 16. On the recordings opened for T-3654, where the rule was chosen, one of 96 by day now has a row, before it was none. The first outputs are kept in [`results/either-step`](results/either-step).

The second program had this right from the start. Its two nights fewer were the sign, and we took them for small differences in finding the double clicks.

The forecast in [`forecast-plan.md`](../virginia-warmth/forecast-plan.md) uses the first rule. Its text allows both points, and it stays as it was published.
