# Third version: the page's click rules as well

Written 2026-12-25 03:11 UTC, after the result of the second version (58 of 97 listed rows) and after a critic had tried these rules on 7 recordings of the sample (12 of 12 rows). So this run is **exploratory**: the rules were chosen after I had seen a result on the same recordings.

**Why.** The second version used the page's rules for a row on my own clicks. My click detector differs: energy over 1 ms (page: 0.5 ms), noise from a running half second (page: the median of each second), the mean likeness of the six pairs of microphones (page: the lowest), another filter. The critic showed that this difference, and not the rules for a row, loses the rows. "Even with the same rules" was therefore wrong.

**What I do now** (`click3.py`, written by me from the text of `lander.detect`, `usable` and `directions`; none of the page's code is run):
- band 2 to 7.6 kHz, 4th order, forward only; energy summed over four channels, mean of 8 samples (0.5 ms); noise is the median of that energy in each whole second (every 8th sample);
- a click is a local maximum above 15 times the noise; of two less than 8 ms apart the louder stays;
- 96 samples (24 before, 72 after) under a Hann window; delays of the six pairs within 9 samples; misclosure below 0.5 sample; speed between 0.4 and 1.6 of the nominal; lowest likeness of the six pairs above 0.35, then above 0.4; loudness above 11.8 dB; within 12% of the calibrated array;
- share of the energy of 2 to 7.6 kHz below 4 kHz from the same 96 samples.
- Rows and whales: `rule2.py`, unchanged.
- Array: once the page's (`array.json`), once my own from the second run.
- Left out: the page's check that skips a recording with almost no clicks. All recordings of the sample hold whales in the table.

**Order:** first the 12 recordings of 2022, then a freeze, then all 205 recordings of the sample, read again from the archive.

**Rules, unchanged from the first plan:** 85% of listed rows found; at most 10% of comparison recordings with a row that the table lacks, after chance; misses and extra rows with 0 or 1 and with 3 or more other whales differ by less than 15 points; whales: middle difference 0, r 0.7; odds: the interval of the difference includes 0. With the page's own rules I expect nearly all rows. If they come out, the list can be repeated, and the 58 of 97 of the second version is the measure of how much it hangs on the click detector. If they do not, one of us has an error, and I look for it before I say anything.

**Also repaired:** `sim.py`. For numbers of whales seen fewer than 15 times it drew from neighbouring numbers without moving them (4 others became 3.5 on average, 6 or 7 became 1.5). `sim2.py`: the difference between the two counts, taken from recordings with the same or the nearest numbers, is added to the number. Two designs: the truth is the table and what is seen carries the error (the usual case), and the other way round. The limit of the first plan stays: a true x1.25 may be called "no audience effect" in at most 10% of trials.

**Note, 2026-12-25 03:12 UTC, before the sample is read again.** On the 12 recordings of 2022 the first version of `click3.py` gave 7 of the 8 listed rows. I had searched the delay on the fine grid at once; the page takes the best whole sample first and refines around it. With that copied: 8 of 8 rows, no further row, the same number of whales in all 12 recordings (page's array). With my own array 6 of 8.
